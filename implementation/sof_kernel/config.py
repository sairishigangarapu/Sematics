"""Declarative Configuration Loader & `sof init` Scaffolding (v0.2.0)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from .mcp_proxy import ToolGuardRule
from .sdk import SOF
from .types import ScopeKind, ScopeMode


DEFAULT_SOF_CONFIG: Dict[str, Any] = {
    "db_path": "sof_factory.db",
    "scopes": [
        {"scope_id": "S_Prod", "kind": "OPERATIONAL", "mode": "STRICT", "fail_closed": True, "min_authority": "MERGED_PR"},
        {"scope_id": "S_Staging", "kind": "OPERATIONAL", "mode": "STRICT", "fail_closed": False, "min_authority": "JIRA_TICKET"},
        {"scope_id": "S_Draft", "kind": "EPISTEMIC", "mode": "OPEN_REFERENCE", "fail_closed": False, "min_authority": "SLACK_THREAD"},
        {"scope_id": "S_Compliance", "kind": "INSTITUTIONAL", "mode": "STRICT", "fail_closed": True, "min_authority": "COMPLIANCE_POLICY"},
    ],
    "schemas": [
        {
            "name": "KernelPatch",
            "roles": ["agent", "target_repo"],
            "required": ["commit_sha"],
            "allowed": ["commit_sha", "speedup_x", "notes"],
        },
        {
            "name": "DeploymentApproval",
            "roles": ["approver", "service"],
            "required": ["version"],
            "allowed": ["version", "ticket_id"],
        },
    ],
    "entities": [
        {"label": "payments-api"},
        {"label": "sandbox-cluster"},
        {"label": "coding-agent"},
    ],
    "policies": [
        {"target": "payments-api", "key": "auth_method", "value": "mTLS", "scope": "S_Prod", "authority": "SECURITY_SOP"},
        {"target": "sandbox-cluster", "key": "internet_egress", "value": False, "scope": "S_Compliance", "authority": "COMPLIANCE_POLICY"},
        {"target": "sandbox-cluster", "key": "monitoring_active", "value": True, "scope": "S_Compliance", "authority": "COMPLIANCE_POLICY"},
    ],
    "proxy_rules": [
        {
            "tool_name": "deploy_service",
            "target_arg": "service",
            "scope_arg": "scope",
            "compliance_checks": [["auth_method", "mTLS", "S_Prod"]],
        },
        {
            "tool_name": "open_network_bridge",
            "target_arg": "cluster",
            "scope_arg": "scope",
            "default_scope": "S_Prod",
            "compliance_checks": [["internet_egress", True, "S_Compliance"]],
        },
        {
            "tool_name": "launch_training_job",
            "target_arg": "model_name",
            "scope_arg": "scope",
            "default_scope": "S_Prod",
            "compliance_checks": [],
        },
    ],
}


def write_starter_config(directory: str = ".") -> Path:
    """Writes a starter `sof.json` config and initializes the SQLite DB in `directory`."""
    target_dir = Path(directory).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = target_dir / "sof.json"
    cfg = dict(DEFAULT_SOF_CONFIG)
    cfg["db_path"] = str(target_dir / "sof_factory.db")
    cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    sof = load_sof_from_config(str(cfg_path))
    sof.close()
    return cfg_path


def load_sof_from_config(config_path: str, db_path_override: Optional[str] = None) -> SOF:
    """Loads a declarative `sof.json` into a durable SOF instance (idempotent across restarts)."""
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    db_path = db_path_override or cfg.get("db_path", "sof_factory.db")
    sof = SOF(db_path=db_path, auto_default_scopes=True)

    for sc in cfg.get("scopes", []):
        sof.scope(
            scope_id=sc["scope_id"],
            kind=ScopeKind(sc.get("kind", "OPERATIONAL")),
            mode=ScopeMode(sc.get("mode", "STRICT")),
            fail_closed=bool(sc.get("fail_closed", True)),
            min_authority=str(sc.get("min_authority", "MERGED_PR")),
        )

    for sch in cfg.get("schemas", []):
        sof.schema(
            name=sch["name"],
            roles=sch["roles"],
            required=sch.get("required", ()),
            allowed=sch.get("allowed", ()),
        )

    for ent in cfg.get("entities", []):
        lbl = ent["label"]
        if sof._resolve_label_to_oid(lbl) is None:
            sof.register_entity(lbl, oid=ent.get("oid"), actor="sof-config")

    # Assert policies only if not already present (idempotent on DB reload)
    existing_view = sof.kernel.read_only_view()
    existing_pairs = {
        (tuple(sorted(o.value for o in b.participants())), tuple(sorted(b.properties.items())), tuple(sorted(b.scopes)), b.source_authority)
        for b in existing_view.active_bindings()
        if b.signature_name == "PolicyAssertion"
    }
    for pol in cfg.get("policies", []):
        oid = sof._resolve_label_to_oid(pol["target"])
        if oid is None:
            continue
        sig_key = ((oid.value,), ((pol["key"], pol["value"]),), (pol["scope"],), pol.get("authority", "SECURITY_SOP"))
        if sig_key not in existing_pairs:
            sof.assert_policy(
                target=pol["target"],
                key=pol["key"],
                value=pol["value"],
                scope=pol["scope"],
                authority=pol.get("authority", "SECURITY_SOP"),
                actor="sof-config",
            )

    return sof


def load_proxy_rules_from_config(config_path: str) -> List[ToolGuardRule]:
    """Parses `proxy_rules` from `sof.json` into ToolGuardRule objects for SOFMCPProxy."""
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    rules: List[ToolGuardRule] = []
    for r in cfg.get("proxy_rules", []):
        checks = tuple((c[0], c[1], c[2]) for c in r.get("compliance_checks", []))
        rules.append(
            ToolGuardRule(
                tool_name=r["tool_name"],
                target_arg=r.get("target_arg", "target"),
                scope_arg=r.get("scope_arg", "scope"),
                default_scope=r.get("default_scope"),
                actor_arg=r.get("actor_arg"),
                compliance_checks=checks,
                deny_always=bool(r.get("deny_always", False)),
                deny_reason=str(r.get("deny_reason", "")),
            )
        )
    return rules
