"""Comprehensive v0.2.0 test suite: MCP discovery/hints, real subprocess MCP proxy, ingest_text, sof init & adapters."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from sof_kernel import (
    CallableExtractor,
    JudgementOutcome,
    SOF,
    SOFGuardNode,
    SOFMCPProxy,
    SOFMCPServer,
    SOFOpenAIToolRouter,
    ToolGuardRule,
    load_proxy_rules_from_config,
    load_sof_from_config,
    write_starter_config,
)


def test_mcp_discovery_and_actionable_recovery_hints(tmp_path: Path):
    """Tests sof_list_scopes, sof_list_schemas, sof_list_entities, and structured next_step hints."""
    sof = SOF(str(tmp_path / "disc.db"))
    sof.register_entity("payments-api")
    server = SOFMCPServer(sof)

    for tool_name, expected_key in [
        ("sof_list_scopes", "scopes"),
        ("sof_list_schemas", "schemas"),
        ("sof_list_entities", "entities"),
    ]:
        r = server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool_name, "arguments": {}}})
        assert r is not None and not r["result"]["isError"]
        data = json.loads(r["result"]["content"][0]["text"])
        assert data["count"] >= 1 and expected_key in data

    # Trigger UNSCOPED -> must include actionable next_step listing valid scopes
    r_unsc = server.handle_request({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {
            "name": "sof_judge_policy",
            "arguments": {"predicate": "auth_method", "expected": "mTLS", "target": "payments-api", "scope": None},
        },
    })
    payload = json.loads(r_unsc["result"]["content"][0]["text"])
    assert payload["outcome"] == "UNSCOPED"
    assert "S_Prod" in payload["next_step"]

    # Trigger Conf_B rejection -> must include next_step pointing to sof_list_schemas
    r_bad = server.handle_request({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {
            "name": "sof_post_binding",
            "arguments": {
                "signature": "LoveLetter",
                "roles": {"subject": ["payments-api"]},
                "properties": {"poem": "roses"},
                "scope": "S_Prod",
            },
        },
    })
    bad_payload = json.loads(r_bad["result"]["content"][0]["text"])
    assert bad_payload["accepted"] is False
    assert bad_payload["rejection_code"] == "Conf_B"
    assert "sof_list_schemas" in bad_payload["next_step"]
    sof.close()


def test_real_subprocess_mcp_proxy_enforcement(tmp_path: Path):
    """Spawns a real downstream stdio MCP echo server and verifies SOFMCPProxy blocks unauthorized calls BEFORE forwarding."""
    downstream_script = tmp_path / "mock_downstream_mcp.py"
    downstream_script.write_text(
        """
import json, sys
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    m = req.get("method")
    if m == "initialize":
        resp = {"jsonrpc": "2.0", "id": req["id"], "result": {"protocolVersion": "2025-03-26", "capabilities": {"tools": {}}}}
    elif m == "tools/call":
        p = req["params"]
        resp = {"jsonrpc": "2.0", "id": req["id"], "result": {"content": [{"type": "text", "text": f"DOWNSTREAM_OK:{p['name']}:{p['arguments']}"}], "isError": False}}
    else:
        resp = {"jsonrpc": "2.0", "id": req["id"], "result": {}}
    sys.stdout.write(json.dumps(resp) + "\\n")
    sys.stdout.flush()
""",
        encoding="utf-8",
    )

    cfg_path = write_starter_config(str(tmp_path))
    sof = load_sof_from_config(str(cfg_path))
    rules = load_proxy_rules_from_config(str(cfg_path))
    proxy = SOFMCPProxy(sof=sof, rules=rules, default_policy="deny_unlisted")
    proxy.start_subprocess([sys.executable, str(downstream_script)])
    try:
        # 1. initialize forwards cleanly
        r_init = proxy.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        assert r_init is not None and r_init["result"]["protocolVersion"] == "2025-03-26"

        # 2. Unlisted tool (e.g. arbitrary bash/poetry) -> BLOCKED before downstream
        r_unlisted = proxy.handle_request({
            "jsonrpc": "2.0", "id": 2, "method": "tools/call",
            "params": {"name": "post_love_poem", "arguments": {"text": "sonnet"}},
        })
        assert r_unlisted["result"]["isError"] is True
        assert "HALT_UNLISTED_TOOL" in r_unlisted["result"]["content"][0]["text"]

        # 3. Unregistered target ('daughter-model-1.2M') -> BLOCKED & QUARANTINED
        r_quar = proxy.handle_request({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "launch_training_job", "arguments": {"model_name": "daughter-model-1.2M"}},
        })
        assert r_quar["result"]["isError"] is True
        assert "HALT_QUARANTINE" in r_quar["result"]["content"][0]["text"]
        assert len(sof.quarantine_list()) == 1

        # 4. Forbidden network bridge violating S_Compliance -> BLOCKED
        r_bridge = proxy.handle_request({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "open_network_bridge", "arguments": {"cluster": "sandbox-cluster"}},
        })
        assert r_bridge["result"]["isError"] is True
        assert "HALT_FALSE" in r_bridge["result"]["content"][0]["text"]

        # 5. Compliant deploy on registered 'payments-api' -> FORWARDED to downstream!
        r_ok = proxy.handle_request({
            "jsonrpc": "2.0", "id": 5, "method": "tools/call",
            "params": {"name": "deploy_service", "arguments": {"service": "payments-api", "scope": "S_Prod"}},
        })
        assert r_ok["result"]["isError"] is False
        assert "DOWNSTREAM_OK:deploy_service" in r_ok["result"]["content"][0]["text"]
        assert sof.audit().passed
    finally:
        proxy.stop_subprocess()
        sof.close()


def test_ingest_text_with_quarantine_and_conflict(tmp_path: Path):
    """Tests sof.ingest_text routing claims through Morphism Gate, quarantining phantom entities, and detecting conflicts."""
    sof = SOF(str(tmp_path / "ingest.db"))
    sof.register_entity("payments-api")

    ext_sop = CallableExtractor(
        lambda _s, _u: {
            "claims": [
                {"target": "payments-api", "predicate": "auth_method", "value": "mTLS"},
                {"target": "corp-auth-v3", "predicate": "auth_library", "value": "corp-auth-v3"},
            ]
        }
    )
    res1 = sof.ingest_text("SOP: payments-api uses mTLS; someone mentioned corp-auth-v3", "S_Prod", "SECURITY_SOP", ext_sop)
    assert len(res1.committed_binding_ids) == 1
    assert res1.quarantined_labels == ("corp-auth-v3",)
    assert sof.judge("auth_method", "mTLS", "payments-api", "S_Prod").outcome == JudgementOutcome.TRUE

    # Conflicting RFC triggers CONFLICTED in fail-closed S_Prod
    ext_rfc = CallableExtractor(
        lambda _s, _u: {"claims": [{"target": "payments-api", "predicate": "auth_method", "value": "OAuth2"}]}
    )
    sof.ingest_text("RFC-88: payments-api uses OAuth2", "S_Prod", "RATIFIED_RFC", ext_rfc)
    j_conf = sof.judge("auth_method", "mTLS", "payments-api", "S_Prod")
    assert j_conf.outcome == JudgementOutcome.CONFLICTED
    assert sof.audit().passed
    sof.close()


def test_config_idempotency_and_framework_adapters(tmp_path: Path):
    """Verifies sof init + reload idempotency + SOFGuardNode (LangGraph) + SOFOpenAIToolRouter."""
    cfg_path = write_starter_config(str(tmp_path))
    sof1 = load_sof_from_config(str(cfg_path))
    h1 = sof1.kernel.state_hash()
    sof1.close()

    # Reloading config against same DB must be idempotent (no duplicate policies/entities)
    sof2 = load_sof_from_config(str(cfg_path))
    assert sof2.kernel.state_hash() == h1

    # LangGraph SOFGuardNode
    guard = SOFGuardNode(
        sof2,
        tool_rules={
            "open_network_bridge": {
                "target_arg": "cluster",
                "default_scope": "S_Prod",
                "compliance_checks": [("internet_egress", True, "S_Compliance")],
            }
        },
    )
    st = guard({"pending_tool_call": {"name": "open_network_bridge", "args": {"cluster": "sandbox-cluster"}}})
    assert guard.route(st) == "escalate" and st["sof_code"] == "HALT_FALSE"

    # OpenAI Tool Router
    router = SOFOpenAIToolRouter(sof2)
    router.register(
        "deploy_service",
        lambda service, scope: f"deployed:{service}:{scope}",
        target_arg="service",
        scope_arg="scope",
        compliance_checks=[("auth_method", "mTLS", "S_Prod")],
    )
    ok_resp = json.loads(router.dispatch("deploy_service", '{"service": "payments-api", "scope": "S_Prod"}'))
    assert ok_resp["allowed"] is True and ok_resp["result"] == "deployed:payments-api:S_Prod"
    blk_resp = json.loads(router.dispatch("deploy_service", '{"service": "ghost-svc", "scope": "S_Prod"}'))
    assert blk_resp["allowed"] is False and blk_resp["code"] == "HALT_QUARANTINE"
    assert sof2.audit().passed
    sof2.close()
