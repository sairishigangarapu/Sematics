"""
sof-mcp-proxy: Architectural Enforcement MCP Proxy Gateway (v0.2.0).

Sits transparently BETWEEN any MCP client (Claude Code, Cursor, Antigravity, LangGraph)
and any downstream MCP server (GitHub, Postgres, Shell, Slack).

Every `tools/call` targeting a guarded downstream tool is intercepted BEFORE forwarding:
  1. Verifies target entity exists in E (else quarantines as PerceivedReferent & blocks)
  2. Verifies singular valid scope (else blocks HALT_UNSCOPED)
  3. Verifies declared S_Compliance / scope invariants (else blocks HALT_FALSE / HALT_CONFLICTED)
  4. Only forwards to the downstream MCP server if the SOF gate approves!

Because the LLM only talks to sof-mcp-proxy, it CANNOT bypass the SOF gate.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .mcp_server import _recovery_hint_for_rejection
from .sdk import SOF


@dataclass(frozen=True)
class ToolGuardRule:
    """Declarative guardrail rule applied to a downstream MCP tool."""

    tool_name: str
    target_arg: str = "target"
    scope_arg: Optional[str] = "scope"
    default_scope: Optional[str] = None
    actor_arg: Optional[str] = None
    compliance_checks: Tuple[Tuple[str, Any, str], ...] = ()
    deny_always: bool = False
    deny_reason: str = ""


class SOFMCPProxy:
    """
    Transparent JSON-RPC 2.0 MCP proxy enforcing SOF ToolGuardRules on every downstream `tools/call`.
    Supports both in-process `downstream_handler` (for testing/embedding) and real stdio subprocesses.
    """

    def __init__(
        self,
        sof: SOF,
        rules: Sequence[ToolGuardRule] = (),
        default_policy: str = "allow_unlisted",  # "allow_unlisted" | "deny_unlisted"
        downstream_handler: Optional[Callable[[Dict[str, Any]], Optional[Dict[str, Any]]]] = None,
    ) -> None:
        self.sof = sof
        self.rules: Dict[str, ToolGuardRule] = {r.tool_name: r for r in rules}
        self.default_policy = default_policy
        self._downstream_handler = downstream_handler
        self._proc: Optional[subprocess.Popen[str]] = None

    def start_subprocess(self, command: Sequence[str]) -> None:
        self._proc = subprocess.Popen(
            list(command),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=sys.stderr,
            text=True,
            bufsize=1,
        )

    def stop_subprocess(self) -> None:
        if self._proc is not None:
            try:
                if self._proc.stdin:
                    self._proc.stdin.close()
                self._proc.terminate()
                self._proc.wait(timeout=3)
            except Exception:
                self._proc.kill()
            finally:
                self._proc = None

    def _forward(self, req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if self._downstream_handler is not None:
            return self._downstream_handler(req)
        if self._proc is None or self._proc.stdin is None or self._proc.stdout is None:
            raise RuntimeError("No downstream MCP handler or subprocess attached to SOFMCPProxy.")
        self._proc.stdin.write(json.dumps(req) + "\n")
        self._proc.stdin.flush()
        if "id" not in req or req.get("id") is None:
            return None
        line = self._proc.stdout.readline()
        if not line:
            raise RuntimeError("Downstream MCP server closed stdout unexpectedly.")
        return json.loads(line)

    def handle_request(self, req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = req.get("method")
        req_id = req.get("id")
        if method != "tools/call":
            return self._forward(req)

        params = req.get("params") or {}
        tool_name = str(params.get("name", ""))
        args = params.get("arguments") or {}

        rule = self.rules.get(tool_name)
        if rule is None:
            if self.default_policy == "deny_unlisted":
                return self._blocked_response(
                    req_id,
                    tool_name,
                    "HALT_UNLISTED_TOOL",
                    f"Tool '{tool_name}' is not on the SOF proxy allowlist.",
                )
            return self._forward(req)

        if rule.deny_always:
            return self._blocked_response(
                req_id,
                tool_name,
                "HALT_POLICY_DENY",
                rule.deny_reason or f"Tool '{tool_name}' is unconditionally denied by SOF compliance policy.",
            )

        target = str(args.get(rule.target_arg, "")).strip()
        scope = args.get(rule.scope_arg) if rule.scope_arg else None
        if scope is None:
            scope = rule.default_scope
        actor = str(args.get(rule.actor_arg, "mcp-agent")) if rule.actor_arg else "mcp-agent"

        allowed, code, details = self.sof.check_action(
            action_name=tool_name,
            target=target,
            scope=scope,
            actor=actor,
            compliance_checks=rule.compliance_checks,
        )
        if not allowed:
            return self._blocked_response(req_id, tool_name, code, details)

        # Gate passed -> forward transparently to downstream MCP server
        return self._forward(req)

    def _blocked_response(self, req_id: Any, tool_name: str, code: str, details: Any) -> Dict[str, Any]:
        valid_scopes = sorted(self.sof.kernel._scopes.keys())
        valid_schemas = sorted(self.sof.kernel._signatures.keys())
        payload = {
            "blocked_by": "sof-mcp-proxy",
            "tool": tool_name,
            "allowed": False,
            "code": code,
            "next_step": _recovery_hint_for_rejection(code, valid_scopes, valid_schemas),
            "details": details,
        }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                "isError": True,
            },
        }

    def serve_stdio(self, downstream_cmd: Sequence[str]) -> None:
        self.start_subprocess(downstream_cmd)
        try:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                req = json.loads(line)
                resp = self.handle_request(req)
                if resp is not None:
                    sys.stdout.write(json.dumps(resp) + "\n")
                    sys.stdout.flush()
        finally:
            self.stop_subprocess()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="sof-mcp-proxy",
        description="Transparent SOF guardrail proxy wrapping any downstream stdio MCP server.",
    )
    parser.add_argument("--config", required=True, help="Path to sof.json config declaring scopes, entities, policies, and proxy_rules")
    parser.add_argument("--db", default=None, help="Optional override path for SQLite SOF DB")
    parser.add_argument("--default-policy", choices=["allow_unlisted", "deny_unlisted"], default="allow_unlisted")
    parser.add_argument("downstream", nargs=argparse.REMAINDER, help="Downstream MCP command after '--' (e.g., -- python3 my_mcp.py)")
    args = parser.parse_args()

    cmd = list(args.downstream)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        parser.error("Provide a downstream MCP server command after '--'.")

    from .config import load_proxy_rules_from_config, load_sof_from_config

    sof = load_sof_from_config(args.config, db_path_override=args.db)
    rules = load_proxy_rules_from_config(args.config)
    proxy = SOFMCPProxy(sof=sof, rules=rules, default_policy=args.default_policy)
    try:
        proxy.serve_stdio(cmd)
    finally:
        sof.close()


if __name__ == "__main__":
    main()
