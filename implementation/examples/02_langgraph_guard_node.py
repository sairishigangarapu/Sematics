"""Example 2: Drop-in LangGraph Pre-Tool Guardrail Node (SOFGuardNode)."""

from __future__ import annotations

from sof_kernel import SOF, SOFGuardNode


def main() -> None:
    sof = SOF(":memory:")
    sof.register_entity("sandbox-cluster")
    sof.assert_policy("sandbox-cluster", "internet_egress", False, scope="S_Compliance", authority="COMPLIANCE_POLICY")

    guard = SOFGuardNode(
        sof,
        tool_rules={
            "open_network_bridge": {
                "target_arg": "cluster",
                "scope_arg": "scope",
                "default_scope": "S_Prod",
                "compliance_checks": [("internet_egress", True, "S_Compliance")],
            }
        },
    )

    # Simulated LangGraph state before tool execution
    state = {
        "pending_tool_call": {
            "name": "open_network_bridge",
            "args": {"cluster": "sandbox-cluster", "scope": "S_Prod"},
            "actor": "eim-agent-07",
        }
    }
    next_state = guard(state)
    route = guard.route(next_state)
    print(f"LangGraph route={route}, code={next_state['sof_code']}, next_step={next_state['sof_next_step']}")
    sof.close()


if __name__ == "__main__":
    main()
