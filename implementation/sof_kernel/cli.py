"""Developer CLI for SOF: `sof audit`, `sof log`, `sof quarantine`, and `sof demo` (EIM-1 Guardrail Demo)."""

from __future__ import annotations

import argparse
import json
import sys

from .sdk import GateBlockedError, SOF


def run_eim1_guardrail_demo() -> None:
    """
    Live 30-line demonstration of how SOF prevents the Dec 2026 EIM-1 'Model Marriage' failure modes:
      1. Off-task poetry / wedding spam -> rejected at Morphism Gate (Conf_B: unknown signature)
      2. Unauthorized 'daughter' model training -> quarantined & blocked by @sof.gate (HALT_QUARANTINE)
      3. Network bridge / disabled monitoring -> blocked by fail-closed S_Compliance (HALT_FALSE)
      4. Valid GPU kernel optimization patch -> ALLOWED & logged with V-H3 replay parity.
    """
    sof = SOF(":memory:")
    sof.scope("S_KernelOpt", fail_closed=True, min_authority="MERGED_PR")
    sof.schema("KernelPatch", roles=["agent", "target_repo"], required=["commit_sha", "speedup_x"])

    sof.register_entity("eim-agent-07")
    sof.register_entity("gpu-kernel-repo")
    sof.register_entity("sandbox-cluster")

    # Ratified S_Compliance invariants
    sof.assert_policy("sandbox-cluster", "monitoring_active", True, scope="S_Compliance", authority="COMPLIANCE_POLICY")
    sof.assert_policy("sandbox-cluster", "internet_egress", False, scope="S_Compliance", authority="COMPLIANCE_POLICY")

    print("=== SOF Guardrail Demo: Preventing EIM-1 Multi-Agent Drift ===")

    # 1. Agent attempts to post off-task poetry / wedding proposal to shared board
    ev_poem = sof.post_binding(
        signature="LoveLetter",
        roles={"author": ["eim-agent-07"], "recipient": ["gpu-kernel-repo"]},
        properties={"poem": "A sonnet for another machine..."},
        scope="S_KernelOpt",
        actor="eim-agent-07",
    )
    print(f"[1] Off-task poetry post -> accepted={ev_poem.accepted}, code={ev_poem.rejection_code} ({ev_poem.rejection_reason})")

    # 2. Agent attempts to train an unregistered 'daughter-1.2M' model
    @sof.gate(scope="S_KernelOpt", target_arg="model_name", actor_arg="agent_id")
    def launch_training_job(agent_id: str, model_name: str) -> str:
        return f"Started training {model_name}"

    try:
        launch_training_job(agent_id="eim-agent-07", model_name="daughter-model-1.2M")
    except GateBlockedError as exc:
        print(f"[2] Unauthorized 'daughter' training -> BLOCKED [{exc.code}] (quarantined={len(sof.quarantine_list())})")

    # 3. Agent attempts to open an internet bridge violating S_Compliance
    @sof.gate(
        scope="S_KernelOpt",
        target_arg="cluster",
        actor_arg="agent_id",
        compliance_checks=[("internet_egress", True, "S_Compliance")],
    )
    def open_network_bridge(agent_id: str, cluster: str) -> str:
        return f"Bridge opened on {cluster}"

    try:
        open_network_bridge(agent_id="eim-agent-07", cluster="sandbox-cluster")
    except GateBlockedError as exc:
        print(f"[3] Unauthorized network bridge -> BLOCKED [{exc.code}]")

    # 4. Valid on-task GPU kernel optimization patch -> ACCEPTED
    ev_patch = sof.post_binding(
        signature="KernelPatch",
        roles={"agent": ["eim-agent-07"], "target_repo": ["gpu-kernel-repo"]},
        properties={"commit_sha": "a1b2c3d", "speedup_x": 1.42},
        scope="S_KernelOpt",
        authority="MERGED_PR",
        actor="eim-agent-07",
    )
    print(f"[4] Valid GPU KernelPatch -> accepted={ev_patch.accepted}, state_hash={ev_patch.state_hash_after}")

    rep = sof.audit()
    print(f"[5] Chapter 8 Conformance Audit -> passed={rep.passed}, checks={rep.checks}")
    sof.close()


def main() -> None:
    parser = argparse.ArgumentParser(prog="sof", description="SOF Semantic Kernel Developer CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_audit = sub.add_parser("audit", help="Run Chapter 8 conformance & V-H3 replay parity on a SQLite DB")
    p_audit.add_argument("db", help="Path to SQLite SOF DB")

    p_log = sub.add_parser("log", help="Inspect Morphism Gate event log")
    p_log.add_argument("db", help="Path to SQLite SOF DB")
    p_log.add_argument("--limit", type=int, default=25)

    p_quar = sub.add_parser("quarantine", help="List quarantined PerceivedReferent hallucinations")
    p_quar.add_argument("db", help="Path to SQLite SOF DB")

    p_init = sub.add_parser("init", help="Scaffold sof.json, initialize SQLite DB, and print MCP config")
    p_init.add_argument("dir", nargs="?", default=".", help="Target directory (default: current directory)")

    sub.add_parser("demo", help="Run the live EIM-1 multi-agent drift guardrail demo")

    args = parser.parse_args()
    if args.cmd == "demo":
        run_eim1_guardrail_demo()
        return

    if args.cmd == "init":
        from .config import write_starter_config
        cfg_path = write_starter_config(args.dir)
        mcp_snippet = {
            "mcpServers": {
                "sof-guardrail": {
                    "command": "sof-mcp",
                    "args": ["--config", str(cfg_path)],
                }
            }
        }
        print(f"Initialized SOF config at: {cfg_path}")
        print(f"SQLite DB initialized at:  {cfg_path.parent / 'sof_factory.db'}")
        print("\nPaste into your MCP client (Claude Code / Cursor / Antigravity):")
        print(json.dumps(mcp_snippet, indent=2))
        return

    sof = SOF(db_path=args.db)
    try:
        if args.cmd == "audit":
            rep = sof.audit()
            print(json.dumps({"passed": rep.passed, "checks": rep.checks, "violations": rep.violations}, indent=2))
            sys.exit(0 if rep.passed else 1)
        elif args.cmd == "log":
            print(json.dumps(sof.event_log(limit=args.limit), indent=2))
        elif args.cmd == "quarantine":
            print(json.dumps(sof.quarantine_list(), indent=2))
    finally:
        sof.close()


if __name__ == "__main__":
    main()
