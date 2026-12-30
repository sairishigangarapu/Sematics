# `sof-kernel` — Developer SDK, SQLite Store & MCP Guardrail Server

Lightweight, zero-dependency Python 3.10+ implementation of the **SOF v1 Minimal Semantic Kernel** ([alphaXiv paper](https://www.alphaxiv.org/abs/2612.formal-semantic-kernel-ai-factories)), with durable SQLite event-sourced persistence, the `@sof.gate` decorator, a developer CLI (`sof`), and a drop-in **MCP JSON-RPC 2.0 server (`sof-mcp`)**.

## Install (Editable)
```bash
pip install -e ./implementation
```

## Quickstart: Developer SDK & `@sof.gate`
```python
from sof_kernel import SOF, GateBlockedError

sof = SOF("factory.db")  # durable SQLite WAL event log + V-H3 replay parity
sof.scope("S_KernelOpt", fail_closed=True, min_authority="MERGED_PR")
sof.schema("KernelPatch", roles=["agent", "repo"], required=["commit_sha"])

sof.register_entity("agent-1")
sof.register_entity("sandbox-cluster")
sof.assert_policy("sandbox-cluster", "internet_egress", False, scope="S_Compliance", authority="COMPLIANCE_POLICY")

@sof.gate(
    scope="S_KernelOpt",
    target_arg="cluster",
    actor_arg="agent_id",
    compliance_checks=[("internet_egress", True, "S_Compliance")],
)
def open_network_bridge(agent_id: str, cluster: str):
    ...  # Automatically blocked with GateBlockedError([HALT_FALSE])
```

## Run the Live EIM-1 Guardrail Demo & CLI
```bash
PYTHONPATH=implementation python3 -m sof_kernel.cli demo
# Inspect any persisted SQLite DB:
PYTHONPATH=implementation python3 -m sof_kernel.cli audit factory.db
PYTHONPATH=implementation python3 -m sof_kernel.cli log factory.db
PYTHONPATH=implementation python3 -m sof_kernel.cli quarantine factory.db
```

## Connect `sof-mcp` to Any MCP Client (Claude Code, Cursor, Antigravity)
```json
{
  "mcpServers": {
    "sof-guardrail": {
      "command": "python3",
      "args": ["-m", "sof_kernel.mcp_server", "--db", "/path/to/sof_factory.db"],
      "env": { "PYTHONPATH": "/mnt/storage/Projects/sematics/implementation" }
    }
  }
}
```
Exposes 6 MCP tools: `sof_register_entity`, `sof_post_binding`, `sof_judge_policy`, `sof_propose_action`, `sof_list_quarantine`, and `sof_audit`.

## Running Tests & Benchmarks
```bash
# Run full Chapter 8 conformance, SQLite replay, @sof.gate & MCP test suite (7/7)
PYTHONPATH=implementation pytest -v implementation/tests/

# Run mechanical kernel & latency benchmarks (BM-1..BM-5)
PYTHONPATH=implementation python3 implementation/benchmarks/run_benchmarks.py
```
