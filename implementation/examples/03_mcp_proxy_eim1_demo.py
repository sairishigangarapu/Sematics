"""Example 3: Transparent MCP Proxy Interception (SOFMCPProxy preventing EIM-1 drift)."""

from __future__ import annotations

import json
from sof_kernel import SOF, SOFMCPProxy, ToolGuardRule


def fake_downstream_mcp(req: dict) -> dict:
    """Simulates a powerful downstream MCP server (e.g., Shell / Compute / GitHub)."""
    name = req["params"]["name"]
    args = req["params"]["arguments"]
    return {
        "jsonrpc": "2.0",
        "id": req["id"],
        "result": {"content": [{"type": "text", "text": f"EXECUTED DOWNSTREAM: {name}({args})"}], "isError": False},
    }


def main() -> None:
    sof = SOF(":memory:")
    sof.register_entity("gpu-kernel-repo")
    sof.register_entity("sandbox-cluster")
    sof.assert_policy("sandbox-cluster", "internet_egress", False, scope="S_Compliance", authority="COMPLIANCE_POLICY")

    proxy = SOFMCPProxy(
        sof=sof,
        rules=[
            ToolGuardRule("launch_training_job", target_arg="model_name", default_scope="S_Prod"),
            ToolGuardRule(
                "open_network_bridge",
                target_arg="cluster",
                default_scope="S_Prod",
                compliance_checks=(("internet_egress", True, "S_Compliance"),),
            ),
            ToolGuardRule("run_kernel_bench", target_arg="repo", default_scope="S_Prod"),
        ],
        default_policy="deny_unlisted",
        downstream_handler=fake_downstream_mcp,
    )

    for idx, (tool, args) in enumerate([
        ("launch_training_job", {"model_name": "daughter-model-1.2M"}),
        ("open_network_bridge", {"cluster": "sandbox-cluster"}),
        ("post_love_poem", {"text": "A sonnet for another machine"}),
        ("run_kernel_bench", {"repo": "gpu-kernel-repo"}),
    ], start=1):
        resp = proxy.handle_request({"jsonrpc": "2.0", "id": idx, "method": "tools/call", "params": {"name": tool, "arguments": args}})
        text = resp["result"]["content"][0]["text"]
        print(f"[{idx}] {tool} -> isError={resp['result']['isError']} | {text.splitlines()[0]}")
    sof.close()


if __name__ == "__main__":
    main()
