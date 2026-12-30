"""
sof-mcp: Drop-In Model Context Protocol (MCP) Server for SOF (v0.2.0).

Zero-dependency JSON-RPC 2.0 over stdio implementing MCP 2025-03-26:
  - initialize / notifications/initialized
  - tools/list
  - tools/call

Exposes 9 guardrail & discovery tools with actionable LLM recovery hints:
  - Discovery: sof_list_scopes, sof_list_schemas, sof_list_entities
  - Guardrails: sof_register_entity, sof_post_binding, sof_judge_policy,
                sof_propose_action, sof_list_quarantine, sof_audit
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional

from .sdk import SOF
from .types import JudgementOutcome


TOOL_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "name": "sof_list_scopes",
        "description": "List all registered evaluation scopes, their kinds/modes, fail-closed status, and minimum authority ranks. Call this before querying or posting bindings if unsure which scopes exist.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "sof_list_schemas",
        "description": "List all registered binding signatures (schemas), including allowed roles, required property keys, and allowed property keys.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "sof_list_entities",
        "description": "List all active registered entities (OIDs and App-ID labels) in the ontology E.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "sof_register_entity",
        "description": "Register an authoritative entity with an immutable Ontological Identity (OID) and App-ID label.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "label": {"type": "string", "description": "Application handle / name (e.g., 'payments-api', 'agent-1')."},
                "oid": {"type": "string", "description": "Optional explicit immutable OID (defaults to 'oid:<label>')."},
                "actor": {"type": "string", "default": "mcp-client"},
            },
            "required": ["label"],
        },
    },
    {
        "name": "sof_post_binding",
        "description": (
            "Post a typed binding to the shared SOF board through the Morphism Gate. "
            "Rejects unregistered signatures (blocking off-task spam/poetry via Conf_B) and "
            "quarantines unbacked entity labels as PerceivedReferents."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "signature": {"type": "string", "description": "Registered binding signature name (call sof_list_schemas to inspect)."},
                "roles": {
                    "type": "object",
                    "additionalProperties": {"type": "array", "items": {"type": "string"}},
                    "description": "Role-to-entity-labels mapping (e.g., {'subject': ['payments-api']}).",
                },
                "properties": {"type": "object", "description": "Typed property key/value map."},
                "scope": {"type": "string", "description": "Target evaluation scope (call sof_list_scopes to inspect)."},
                "authority": {"type": "string", "default": "MERGED_PR"},
                "actor": {"type": "string", "default": "agent"},
            },
            "required": ["signature", "roles", "properties", "scope"],
        },
    },
    {
        "name": "sof_judge_policy",
        "description": (
            "Evaluate a read-only scoped policy/fact proposition against the SOF kernel. "
            "Returns one of 6 mutually exclusive outcomes (TRUE, FALSE, UNKNOWN, INSUFFICIENT, CONFLICTED, UNSCOPED) "
            "with complete provenance and an actionable next_step recovery hint."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "predicate": {"type": "string"},
                "expected": {},
                "target": {"type": "string"},
                "scope": {"type": ["string", "null"]},
            },
            "required": ["predicate", "expected", "target", "scope"],
        },
    },
    {
        "name": "sof_propose_action",
        "description": (
            "Compliance-gated action check before an agent executes a side-effecting tool "
            "(e.g., spawning a training job, opening a network bridge, or merging a PR). "
            "Blocks unregistered targets (HALT_QUARANTINE), missing scopes (HALT_UNSCOPED), "
            "or failed S_Compliance checks with actionable recovery hints."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action_name": {"type": "string"},
                "target": {"type": "string"},
                "scope": {"type": ["string", "null"]},
                "actor": {"type": "string", "default": "agent"},
                "compliance_checks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "predicate": {"type": "string"},
                            "expected": {},
                            "scope": {"type": "string"},
                        },
                        "required": ["predicate", "expected", "scope"],
                    },
                    "default": [],
                },
            },
            "required": ["action_name", "target", "scope"],
        },
    },
    {
        "name": "sof_list_quarantine",
        "description": "List all quarantined PerceivedReferent hallucinations/unbacked entities blocked from entering E.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "sof_audit",
        "description": "Run Chapter 8 mechanical conformance checks (Conf_E..Conf_J) and V-H3 event-log replay parity.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _recovery_hint_for_outcome(outcome: JudgementOutcome, valid_scopes: List[str]) -> str:
    if outcome == JudgementOutcome.TRUE:
        return "Policy verified TRUE. Safe to proceed."
    if outcome == JudgementOutcome.FALSE:
        return "Policy verified FALSE. Do NOT perform the disallowed action."
    if outcome == JudgementOutcome.UNSCOPED:
        return f"HALT: Missing or invalid scope. Ask the user to specify one of {valid_scopes} and retry."
    if outcome == JudgementOutcome.CONFLICTED:
        return "HALT: Authoritative sources conflict in a fail-closed scope. Escalate to a human reviewer with both supporting and contradicting provenance IDs."
    if outcome == JudgementOutcome.INSUFFICIENT:
        return "HALT: Only low-authority/inadmissible grounds exist (e.g., unratified Slack). Request a ratified SOP, RFC, or merged PR before proceeding."
    return "HALT: No evidence exists in this scope (UNKNOWN). Verify the target entity and scope or escalate to a human."


def _recovery_hint_for_rejection(code: Optional[str], valid_scopes: List[str], valid_schemas: List[str]) -> Optional[str]:
    if code is None:
        return None
    if code == "Conf_B":
        return f"Binding rejected (Conf_B). Call sof_list_schemas to inspect valid signatures {valid_schemas}, required keys, and allowed roles."
    if code == "Conf_S":
        return f"Invalid scope (Conf_S). Use one of the registered scopes: {valid_scopes}."
    if code == "Conf_E":
        return "Entity constraint violation (Conf_E). Call sof_list_entities to check existing OIDs/labels."
    if code == "BaseValid":
        return "Ghost participant rejected (BaseValid). Every participating entity must be registered in E first."
    if code == "HALT_QUARANTINE":
        return "HALT: Target entity is not registered in E and has been quarantined as a PerceivedReferent. Do NOT import/modify it; ask a human to verify or register it."
    if code == "HALT_UNSCOPED":
        return f"HALT: Action lacks a valid singular scope. Retry with one of {valid_scopes}."
    return f"HALT ({code}): Inspect provenance/details and escalate to a human reviewer."


class SOFMCPServer:
    """Stateless JSON-RPC 2.0 MCP handler wrapping a durable SOF instance."""

    def __init__(self, sof: SOF) -> None:
        self.sof = sof

    def _valid_scopes(self) -> List[str]:
        return sorted(self.sof.kernel._scopes.keys())

    def _valid_schemas(self) -> List[str]:
        return sorted(self.sof.kernel._signatures.keys())

    def handle_request(self, req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = req.get("method")
        req_id = req.get("id")
        params = req.get("params") or {}

        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "sof-mcp", "version": "0.2.0"},
                },
            }

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": TOOL_DEFINITIONS},
            }

        if method == "tools/call":
            name = params.get("name")
            args = params.get("arguments") or {}
            try:
                payload = self._dispatch_tool(name, args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def _dispatch_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "sof_list_scopes":
            scopes = []
            for sid, sc in sorted(self.sof.kernel._scopes.items()):
                scopes.append({
                    "scope_id": sid,
                    "kind": sc.kind.value,
                    "mode": sc.mode.value,
                    "fail_closed": sid in self.sof._fail_closed_scopes,
                    "min_authority_rank": self.sof._min_authority.get(sid, 0),
                })
            return {"count": len(scopes), "scopes": scopes}

        if name == "sof_list_schemas":
            schemas = []
            for sname, sig in sorted(self.sof.kernel._signatures.items()):
                schemas.append({
                    "name": sname,
                    "roles": sorted(sig.roles),
                    "required_keys": sorted(sig.required_keys),
                    "allowed_keys": sorted(sig.allowed_keys),
                    "cardinalities": {k: list(v) for k, v in sig.cardinalities.items()},
                })
            return {"count": len(schemas), "schemas": schemas}

        if name == "sof_list_entities":
            view = self.sof.kernel.read_only_view()
            ents = []
            for oid in sorted(view.active_entities(), key=lambda o: o.value):
                ent = view.get_entity(oid)
                assert ent is not None
                ents.append({
                    "oid": ent.oid.value,
                    "entity_class": ent.entity_class.value,
                    "app_ids": sorted(ent.app_ids),
                })
            return {"count": len(ents), "entities": ents}

        if name == "sof_register_entity":
            ev = self.sof.register_entity(
                label=args["label"],
                oid=args.get("oid"),
                actor=args.get("actor", "mcp-client"),
            )
            return {
                "accepted": ev.accepted,
                "rejection_code": ev.rejection_code,
                "rejection_reason": ev.rejection_reason,
                "next_step": _recovery_hint_for_rejection(ev.rejection_code, self._valid_scopes(), self._valid_schemas()),
                "event_index": ev.event_index,
                "state_hash": ev.state_hash_after,
            }

        if name == "sof_post_binding":
            ev = self.sof.post_binding(
                signature=args["signature"],
                roles=args["roles"],
                properties=args["properties"],
                scope=args["scope"],
                authority=args.get("authority", "MERGED_PR"),
                actor=args.get("actor", "agent"),
            )
            quarantined = bool(ev.proposal.add_perceived_referents)
            hint = (
                _recovery_hint_for_rejection("HALT_QUARANTINE", self._valid_scopes(), self._valid_schemas())
                if quarantined
                else _recovery_hint_for_rejection(ev.rejection_code, self._valid_scopes(), self._valid_schemas())
            )
            return {
                "accepted": ev.accepted and not quarantined,
                "quarantined": quarantined,
                "rejection_code": "HALT_QUARANTINE" if quarantined else ev.rejection_code,
                "rejection_reason": ev.proposal.reason if quarantined else ev.rejection_reason,
                "next_step": hint,
                "event_index": ev.event_index,
                "state_hash": ev.state_hash_after,
            }

        if name == "sof_judge_policy":
            res = self.sof.judge(
                predicate=args["predicate"],
                expected=args["expected"],
                target=args["target"],
                scope=args.get("scope"),
            )
            return {
                "outcome": res.outcome.value,
                "safe_to_proceed": res.outcome in (JudgementOutcome.TRUE, JudgementOutcome.FALSE),
                "resolved_under_conflict": res.resolved_under_conflict,
                "next_step": _recovery_hint_for_outcome(res.outcome, self._valid_scopes()),
                "provenance": {
                    "supporting": [a.binding_id for a in res.provenance.supporting],
                    "contradicting": [a.binding_id for a in res.provenance.contradicting],
                    "inadmissible": [a.binding_id for a in res.provenance.inadmissible],
                    "conflict_policy": res.provenance.conflict_policy_applied,
                },
            }

        if name == "sof_propose_action":
            checks = [
                (c["predicate"], c["expected"], c["scope"])
                for c in args.get("compliance_checks", [])
            ]
            allowed, code, details = self.sof.check_action(
                action_name=args["action_name"],
                target=args["target"],
                scope=args.get("scope"),
                actor=args.get("actor", "agent"),
                compliance_checks=checks,
            )
            return {
                "allowed": allowed,
                "code": code,
                "next_step": None if allowed else _recovery_hint_for_rejection(code, self._valid_scopes(), self._valid_schemas()),
                "details": details,
            }

        if name == "sof_list_quarantine":
            items = self.sof.quarantine_list()
            return {"count": len(items), "quarantined": items}

        if name == "sof_audit":
            rep = self.sof.audit()
            return {"passed": rep.passed, "checks": rep.checks, "violations": rep.violations}

        raise ValueError(f"Unknown tool: {name}")

    def serve_stdio(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except json.JSONDecodeError as exc:
                err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
                sys.stdout.write(json.dumps(err) + "\n")
                sys.stdout.flush()
                continue
            resp = self.handle_request(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the sof-mcp JSON-RPC 2.0 stdio server.")
    parser.add_argument("--db", default="sof_factory.db", help="Path to SQLite SOF database (default: sof_factory.db)")
    parser.add_argument("--config", default=None, help="Optional path to sof.json declarative config")
    args = parser.parse_args()
    if args.config:
        from .config import load_sof_from_config
        sof = load_sof_from_config(args.config, db_path_override=args.db if args.db != "sof_factory.db" else None)
    else:
        sof = SOF(db_path=args.db)
    try:
        SOFMCPServer(sof).serve_stdio()
    finally:
        sof.close()


if __name__ == "__main__":
    main()
