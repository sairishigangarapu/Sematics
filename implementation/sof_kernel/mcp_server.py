"""
sof-mcp: Drop-In Model Context Protocol (MCP) Server for SOF (Phase 2).

Zero-dependency JSON-RPC 2.0 over stdio implementing MCP 2025-03-26:
  - initialize / notifications/initialized
  - tools/list
  - tools/call

Exposes 6 guardrail tools so any agent swarm (Claude Code, Cursor, Antigravity, LangGraph,
OpenAI Agents SDK) shares a formally gated semantic kernel backed by SQLite.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional

from .sdk import SOF
from .types import EntityClass, JudgementOutcome


TOOL_DEFINITIONS: List[Dict[str, Any]] = [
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
                "signature": {"type": "string", "description": "Registered binding signature name (e.g., 'PolicyAssertion', 'KernelPatch')."},
                "roles": {
                    "type": "object",
                    "additionalProperties": {"type": "array", "items": {"type": "string"}},
                    "description": "Role-to-entity-labels mapping (e.g., {'subject': ['payments-api']}).",
                },
                "properties": {"type": "object", "description": "Typed property key/value map."},
                "scope": {"type": "string", "description": "Target evaluation scope (e.g., 'S_Prod', 'S_Staging', 'S_Draft', 'S_Compliance')."},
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
            "with complete provenance."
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
            "or failed S_Compliance checks."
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


class SOFMCPServer:
    """Stateless JSON-RPC 2.0 MCP handler wrapping a durable SOF instance."""

    def __init__(self, sof: SOF) -> None:
        self.sof = sof

    def handle_request(self, req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = req.get("method")
        req_id = req.get("id")
        params = req.get("params") or {}

        # Notifications have no id and require no response
        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "sof-mcp", "version": "0.1.0"},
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
            return {
                "accepted": ev.accepted,
                "quarantined": bool(ev.proposal.add_perceived_referents),
                "rejection_code": ev.rejection_code,
                "rejection_reason": ev.rejection_reason,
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
            return {"allowed": allowed, "code": code, "details": details}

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
    args = parser.parse_args()
    sof = SOF(db_path=args.db)
    try:
        SOFMCPServer(sof).serve_stdio()
    finally:
        sof.close()


if __name__ == "__main__":
    main()
