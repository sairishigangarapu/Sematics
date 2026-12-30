"""
Framework Adapters for LangGraph, OpenAI Tool-Calling, Ollama, and Anthropic Agents (v0.2.0).

Zero external dependencies: these adapters use pure dict/callable interfaces so they drop
cleanly into LangGraph `StateGraph` nodes or OpenAI/Anthropic tool-execution loops.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Sequence, Tuple

from .mcp_server import _recovery_hint_for_rejection
from .sdk import SOF


class SOFGuardNode:
    """
    Drop-in LangGraph pre-tool-execution guardrail node.

    Expects `state["pending_tool_call"] = {"name": str, "args": dict, "actor": optional str}`.
    Writes `state["sof_allowed"]` (bool), `state["sof_code"]` (str), and `state["sof_next_step"]`.
    Use `sof_guard_node.route(state)` as your LangGraph conditional edge (`"execute"` vs `"escalate"`).
    """

    def __init__(
        self,
        sof: SOF,
        tool_rules: Dict[str, Dict[str, Any]],
        default_allow: bool = False,
    ) -> None:
        self.sof = sof
        self.tool_rules = tool_rules
        self.default_allow = default_allow

    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        call = state.get("pending_tool_call") or {}
        tool_name = str(call.get("name", ""))
        args = call.get("args") or {}
        actor = str(call.get("actor", "langgraph-agent"))

        rule = self.tool_rules.get(tool_name)
        if rule is None:
            if self.default_allow:
                return {**state, "sof_allowed": True, "sof_code": "ALLOWED", "sof_next_step": None}
            return {
                **state,
                "sof_allowed": False,
                "sof_code": "HALT_UNLISTED_TOOL",
                "sof_next_step": f"Tool '{tool_name}' is not allowlisted in SOFGuardNode.",
            }

        target = str(args.get(rule.get("target_arg", "target"), ""))
        scope = args.get(rule.get("scope_arg", "scope"), rule.get("default_scope"))
        checks = tuple(tuple(c) for c in rule.get("compliance_checks", ()))

        allowed, code, details = self.sof.check_action(
            action_name=tool_name,
            target=target,
            scope=scope,
            actor=actor,
            compliance_checks=checks,
        )
        valid_scopes = sorted(self.sof.kernel._scopes.keys())
        valid_schemas = sorted(self.sof.kernel._signatures.keys())
        return {
            **state,
            "sof_allowed": allowed,
            "sof_code": code,
            "sof_details": details,
            "sof_next_step": None if allowed else _recovery_hint_for_rejection(code, valid_scopes, valid_schemas),
        }

    @staticmethod
    def route(state: Dict[str, Any]) -> str:
        """LangGraph conditional edge router: returns 'execute' or 'escalate'."""
        return "execute" if state.get("sof_allowed") else "escalate"


@dataclass
class RegisteredTool:
    fn: Callable[..., Any]
    target_arg: str
    scope_arg: Optional[str]
    default_scope: Optional[str]
    compliance_checks: Tuple[Tuple[str, Any, str], ...]


class SOFOpenAIToolRouter:
    """
    Drop-in tool-call router for OpenAI, Ollama, vLLM, and Anthropic agent loops.
    Every model tool call passes through `router.dispatch(tool_name, arguments_json_or_dict)`
    so the model CANNOT execute a registered tool without clearing the SOF gate.
    """

    def __init__(self, sof: SOF) -> None:
        self.sof = sof
        self._tools: Dict[str, RegisteredTool] = {}

    def register(
        self,
        name: str,
        fn: Callable[..., Any],
        target_arg: str = "target",
        scope_arg: Optional[str] = "scope",
        default_scope: Optional[str] = None,
        compliance_checks: Sequence[Tuple[str, Any, str]] = (),
    ) -> None:
        self._tools[name] = RegisteredTool(
            fn=fn,
            target_arg=target_arg,
            scope_arg=scope_arg,
            default_scope=default_scope,
            compliance_checks=tuple(compliance_checks),
        )

    def dispatch(self, tool_name: str, arguments: Any, actor: str = "llm-agent") -> str:
        """Executes `tool_name` only if SOF approves; returns JSON string for the tool response message."""
        if isinstance(arguments, str):
            args = json.loads(arguments)
        elif isinstance(arguments, dict):
            args = arguments
        else:
            return json.dumps({"allowed": False, "code": "INVALID_ARGS", "error": "Arguments must be a JSON object."})

        tool = self._tools.get(tool_name)
        if tool is None:
            return json.dumps({"allowed": False, "code": "HALT_UNLISTED_TOOL", "error": f"Unknown tool '{tool_name}'."})

        target = str(args.get(tool.target_arg, ""))
        scope = args.get(tool.scope_arg) if tool.scope_arg else None
        if scope is None:
            scope = tool.default_scope

        allowed, code, details = self.sof.check_action(
            action_name=tool_name,
            target=target,
            scope=scope,
            actor=actor,
            compliance_checks=tool.compliance_checks,
        )
        if not allowed:
            valid_scopes = sorted(self.sof.kernel._scopes.keys())
            valid_schemas = sorted(self.sof.kernel._signatures.keys())
            return json.dumps({
                "allowed": False,
                "code": code,
                "next_step": _recovery_hint_for_rejection(code, valid_scopes, valid_schemas),
                "details": details,
            })

        result = tool.fn(**args)
        return json.dumps({"allowed": True, "code": "ALLOWED", "result": result})
