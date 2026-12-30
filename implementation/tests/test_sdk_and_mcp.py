"""Tests for Phase 1 (SQLiteSOFStore + SOF SDK + @sof.gate) & Phase 2 (sof-mcp JSON-RPC 2.0)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sof_kernel import GateBlockedError, JudgementOutcome, SOF, SOFMCPServer


def test_sqlite_persistence_and_replay_parity(tmp_path: Path):
    """Persisting to SQLite and reopening replays all events and verifies V-H3 hash parity."""
    db_file = str(tmp_path / "factory.db")
    sof1 = SOF(db_file)
    sof1.schema("KernelPatch", roles=["agent", "repo"], required=["commit_sha"])
    assert sof1.register_entity("agent-1").accepted
    assert sof1.register_entity("payments-api").accepted
    assert sof1.assert_policy("payments-api", "auth_method", "mTLS", scope="S_Prod", authority="SECURITY_SOP").accepted
    hash_before = sof1.kernel.state_hash()
    sof1.close()

    # Reopen from disk — automatically replays and checks V-H3 state-hash parity
    sof2 = SOF(db_file)
    assert sof2.kernel.state_hash() == hash_before
    res = sof2.judge("auth_method", "mTLS", target="payments-api", scope="S_Prod")
    assert res.outcome == JudgementOutcome.TRUE
    assert sof2.audit().passed
    sof2.close()


def test_sof_gate_decorator_and_eim1_drift_prevention(tmp_path: Path):
    """Verifies @sof.gate blocks unregistered targets, failed compliance checks, and off-task spam."""
    sof = SOF(str(tmp_path / "eim1.db"))
    sof.scope("S_KernelOpt", fail_closed=True, min_authority="MERGED_PR")
    sof.schema("KernelPatch", roles=["agent", "repo"], required=["commit_sha"])
    sof.register_entity("eim-agent-1")
    sof.register_entity("kernel-repo")
    sof.register_entity("sandbox-1")
    sof.assert_policy("sandbox-1", "internet_egress", False, scope="S_Compliance", authority="COMPLIANCE_POLICY")

    # 1. Off-task poetry rejected by Conf_B (unknown signature)
    ev_spam = sof.post_binding("LoveLetter", {"agent": ["eim-agent-1"]}, {"text": "sonnet"}, scope="S_KernelOpt")
    assert not ev_spam.accepted and ev_spam.rejection_code == "Conf_B"

    # 2. @sof.gate blocks unauthorized 'daughter' model training & quarantines it
    @sof.gate(scope="S_KernelOpt", target_arg="model", actor_arg="agent")
    def train_model(agent: str, model: str) -> str:
        return f"trained:{model}"

    with pytest.raises(GateBlockedError) as exc1:
        train_model(agent="eim-agent-1", model="daughter-1.2M")
    assert exc1.value.code == "HALT_QUARANTINE"
    assert len(sof.quarantine_list()) == 1

    # 3. @sof.gate blocks network bridge violating S_Compliance
    @sof.gate(
        scope="S_KernelOpt",
        target_arg="cluster",
        actor_arg="agent",
        compliance_checks=[("internet_egress", True, "S_Compliance")],
    )
    def open_bridge(agent: str, cluster: str) -> str:
        return "opened"

    with pytest.raises(GateBlockedError) as exc2:
        open_bridge(agent="eim-agent-1", cluster="sandbox-1")
    assert exc2.value.code == "HALT_FALSE"

    # 4. Authorized action on registered entity passes
    assert train_model(agent="eim-agent-1", model="kernel-repo") == "trained:kernel-repo"
    assert sof.audit().passed
    sof.close()


def test_mcp_server_jsonrpc_end_to_end(tmp_path: Path):
    """Tests MCP JSON-RPC 2.0 initialize, tools/list, and tools/call end-to-end."""
    sof = SOF(str(tmp_path / "mcp.db"))
    server = SOFMCPServer(sof)

    # 1. initialize
    r_init = server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert r_init is not None and r_init["result"]["serverInfo"]["name"] == "sof-mcp"

    # 2. tools/list
    r_list = server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    assert r_list is not None
    tool_names = {t["name"] for t in r_list["result"]["tools"]}
    assert {"sof_register_entity", "sof_post_binding", "sof_judge_policy", "sof_propose_action", "sof_list_quarantine", "sof_audit"} <= tool_names

    # 3. Register entity + post two conflicting policies -> CONFLICTED via MCP
    server.handle_request({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "sof_register_entity", "arguments": {"label": "payments-api"}},
    })
    server.handle_request({
        "jsonrpc": "2.0", "id": 4, "method": "tools/call",
        "params": {
            "name": "sof_post_binding",
            "arguments": {
                "signature": "PolicyAssertion",
                "roles": {"subject": ["payments-api"]},
                "properties": {"auth_method": "mTLS"},
                "scope": "S_Prod",
                "authority": "SECURITY_SOP",
            },
        },
    })
    server.handle_request({
        "jsonrpc": "2.0", "id": 5, "method": "tools/call",
        "params": {
            "name": "sof_post_binding",
            "arguments": {
                "signature": "PolicyAssertion",
                "roles": {"subject": ["payments-api"]},
                "properties": {"auth_method": "OAuth2"},
                "scope": "S_Prod",
                "authority": "RATIFIED_RFC",
            },
        },
    })

    r_judge = server.handle_request({
        "jsonrpc": "2.0", "id": 6, "method": "tools/call",
        "params": {
            "name": "sof_judge_policy",
            "arguments": {"predicate": "auth_method", "expected": "mTLS", "target": "payments-api", "scope": "S_Prod"},
        },
    })
    assert r_judge is not None
    judge_payload = json.loads(r_judge["result"]["content"][0]["text"])
    assert judge_payload["outcome"] == "CONFLICTED"
    assert judge_payload["safe_to_proceed"] is False

    # 4. Propose action on unregistered entity -> HALT_QUARANTINE
    r_act = server.handle_request({
        "jsonrpc": "2.0", "id": 7, "method": "tools/call",
        "params": {
            "name": "sof_propose_action",
            "arguments": {"action_name": "deploy_lib", "target": "corp-auth-v3", "scope": "S_Prod"},
        },
    })
    assert r_act is not None
    act_payload = json.loads(r_act["result"]["content"][0]["text"])
    assert act_payload["allowed"] is False and act_payload["code"] == "HALT_QUARANTINE"

    # 5. Audit passes via MCP
    r_audit = server.handle_request({
        "jsonrpc": "2.0", "id": 8, "method": "tools/call",
        "params": {"name": "sof_audit", "arguments": {}},
    })
    assert r_audit is not None
    audit_payload = json.loads(r_audit["result"]["content"][0]["text"])
    assert audit_payload["passed"] is True
    sof.close()
