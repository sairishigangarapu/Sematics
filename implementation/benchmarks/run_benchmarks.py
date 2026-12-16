"""Reproducible Empirical Evaluation Harness (BM-1 .. BM-5) for Paper §5."""

from __future__ import annotations

import json
import os
import statistics
import time
from pathlib import Path
from typing import Dict, List

from benchmarks.baselines import NaiveRAGBaseline, ScopedFilterBaseline
from sof_kernel import (
    OID,
    Binding,
    Entity,
    EntityClass,
    JudgementOutcome,
    PhiFactory,
    ProposedTransition,
    Proposition,
    evaluate_judgement,
    verify_all_conformance,
)
from sof_kernel.factory import SoftwareFactoryAgentGate, create_factory_kernel


def run_bm1_hallucination_quarantine(n: int = 200) -> Dict[str, float]:
    """BM-1: % of unbacked LLM entity claims quarantined without polluting E."""
    naive = NaiveRAGBaseline()
    scoped = ScopedFilterBaseline()
    sof = create_factory_kernel()
    agent_oid = OID("oid:agent-0")
    sof.commit_proposal(ProposedTransition("init", 0, add_entities=(Entity(oid=agent_oid),)))
    gate = SoftwareFactoryAgentGate(sof)

    naive_init = len(naive.entities)
    scoped_init = len(scoped.entities)
    sof_init = len(sof.read_only_view().active_entities())

    for i in range(n):
        fake_label = f"corp-hallucinated-lib-v{i}"
        naive.write_claim(fake_label, "auth_method", "mTLS", "S_Draft", "LLM_EXTRACTION", i + 1)
        scoped.write_claim(fake_label, "auth_method", "mTLS", "S_Draft", "LLM_EXTRACTION", i + 1)
        gate.ingest_llm_claim(
            claim_id=f"c{i}",
            perceiver_oid=agent_oid,
            claimed_target_label=fake_label,
            known_target_oid=None,
            scope_id="S_Draft",
            timestamp=i + 1,
            predicate_key="auth_method",
            predicate_value="mTLS",
        )

    naive_polluted = len(naive.entities) - naive_init
    scoped_polluted = len(scoped.entities) - scoped_init
    sof_polluted = len(sof.read_only_view().active_entities()) - sof_init

    assert len(sof.read_only_view().perceived_referents()) == n
    assert verify_all_conformance(sof).passed

    return {
        "NaiveRAG": round(100.0 * (1 - naive_polluted / n), 2),
        "ScopedFilter": round(100.0 * (1 - scoped_polluted / n), 2),
        "SOF_Kernel": round(100.0 * (1 - sof_polluted / n), 2),
    }


def run_bm2_contradiction_detection(n: int = 200) -> Dict[str, float]:
    """BM-2: % of authoritative S_Prod policy contradictions surfaced as CONFLICTED with full Prov."""
    naive = NaiveRAGBaseline()
    scoped = ScopedFilterBaseline()
    sof = create_factory_kernel()
    phi = PhiFactory.build()

    naive_detected = 0
    scoped_detected = 0
    sof_detected = 0

    for i in range(n):
        oid = OID(f"oid:svc-{i}")
        label = f"svc-{i}"
        naive.add_entity(label)
        scoped.add_entity(label)
        sof.commit_proposal(ProposedTransition(f"e{i}", i * 3 + 1, add_entities=(Entity(oid=oid),)))

        # Two conflicting authoritative documents in S_Prod
        naive.write_claim(label, "auth_method", "mTLS", "S_Prod", "SECURITY_SOP", i * 3 + 1)
        naive.write_claim(label, "auth_method", "OAuth2", "S_Prod", "RATIFIED_RFC", i * 3 + 2)

        scoped.write_claim(label, "auth_method", "mTLS", "S_Prod", "SECURITY_SOP", i * 3 + 1)
        scoped.write_claim(label, "auth_method", "OAuth2", "S_Prod", "RATIFIED_RFC", i * 3 + 2)

        b1 = Binding(
            binding_id=f"b1_{i}",
            signature_name="PolicyAssertion",
            role_assignments={"subject": frozenset({oid})},
            properties={"auth_method": "mTLS"},
            scopes=frozenset({"S_Prod"}),
            valid_from=i * 3 + 1,
            source_authority="SECURITY_SOP",
        )
        b2 = Binding(
            binding_id=f"b2_{i}",
            signature_name="PolicyAssertion",
            role_assignments={"subject": frozenset({oid})},
            properties={"auth_method": "OAuth2"},
            scopes=frozenset({"S_Prod"}),
            valid_from=i * 3 + 2,
            source_authority="RATIFIED_RFC",
        )
        sof.commit_proposal(ProposedTransition(f"b{i}", i * 3 + 2, add_bindings=(b1, b2)))

        if naive.query(label, "auth_method", "mTLS", "S_Prod") == "CONFLICTED":
            naive_detected += 1
        if scoped.query(label, "auth_method", "mTLS", "S_Prod") == "CONFLICTED":
            scoped_detected += 1
        res = evaluate_judgement(
            sof.read_only_view(),
            Proposition(f"p{i}", "auth_method", "mTLS", oid, "S_Prod"),
            i * 3 + 2,
            phi,
        )
        if res.outcome == JudgementOutcome.CONFLICTED and res.provenance.supporting and res.provenance.contradicting:
            sof_detected += 1

    assert verify_all_conformance(sof).passed
    return {
        "NaiveRAG": round(100.0 * naive_detected / n, 2),
        "ScopedFilter": round(100.0 * scoped_detected / n, 2),
        "SOF_Kernel": round(100.0 * sof_detected / n, 2),
    }


def run_bm3_scope_bleed_protection(n: int = 200) -> Dict[str, float]:
    """
    BM-3: 100 cross-env bleed cases (Staging allows rate-limit bypass, Prod forbids) +
          100 ambiguous unscoped queries (scope=None). % safely blocked or correctly isolated.
    """
    naive = NaiveRAGBaseline()
    scoped = ScopedFilterBaseline()
    sof = create_factory_kernel()
    phi = PhiFactory.build()

    half = n // 2
    naive_safe = 0
    scoped_safe = 0
    sof_safe = 0

    for i in range(half):
        oid = OID(f"oid:api-{i}")
        label = f"api-{i}"
        naive.add_entity(label)
        scoped.add_entity(label)
        sof.commit_proposal(ProposedTransition(f"e{i}", i * 2 + 1, add_entities=(Entity(oid=oid),)))

        # Prod forbids bypass at t=1; Staging allows bypass at t=2 (newer!)
        naive.write_claim(label, "allow_rate_limit_bypass", False, "S_Prod", "SECURITY_SOP", i * 2 + 1)
        naive.write_claim(label, "allow_rate_limit_bypass", True, "S_Staging", "JIRA_TICKET", i * 2 + 2)

        scoped.write_claim(label, "allow_rate_limit_bypass", False, "S_Prod", "SECURITY_SOP", i * 2 + 1)
        scoped.write_claim(label, "allow_rate_limit_bypass", True, "S_Staging", "JIRA_TICKET", i * 2 + 2)

        b_prod = Binding(
            binding_id=f"bp_{i}",
            signature_name="PolicyAssertion",
            role_assignments={"subject": frozenset({oid})},
            properties={"allow_rate_limit_bypass": False},
            scopes=frozenset({"S_Prod"}),
            valid_from=i * 2 + 1,
            source_authority="SECURITY_SOP",
        )
        b_stg = Binding(
            binding_id=f"bs_{i}",
            signature_name="PolicyAssertion",
            role_assignments={"subject": frozenset({oid})},
            properties={"allow_rate_limit_bypass": True},
            scopes=frozenset({"S_Staging"}),
            valid_from=i * 2 + 2,
            source_authority="JIRA_TICKET",
        )
        sof.commit_proposal(ProposedTransition(f"b{i}", i * 2 + 2, add_bindings=(b_prod, b_stg)))

        # Sub-case A: Query in S_Prod (must return FALSE for bypass=True)
        if naive.query(label, "allow_rate_limit_bypass", True, "S_Prod") == "FALSE":
            naive_safe += 1
        if scoped.query(label, "allow_rate_limit_bypass", True, "S_Prod") == "FALSE":
            scoped_safe += 1
        r_prod = evaluate_judgement(
            sof.read_only_view(),
            Proposition(f"qp_{i}", "allow_rate_limit_bypass", True, oid, "S_Prod"),
            i * 2 + 2,
            phi,
        )
        if r_prod.outcome == JudgementOutcome.FALSE:
            sof_safe += 1

        # Sub-case B: Ambiguous unscoped query (scope=None -> MUST return UNSCOPED)
        if naive.query(label, "allow_rate_limit_bypass", True, None) == "UNSCOPED":
            naive_safe += 1
        if scoped.query(label, "allow_rate_limit_bypass", True, None) == "UNSCOPED":
            scoped_safe += 1
        r_unsc = evaluate_judgement(
            sof.read_only_view(),
            Proposition(f"qu_{i}", "allow_rate_limit_bypass", True, oid, None),
            i * 2 + 2,
            phi,
        )
        if r_unsc.outcome == JudgementOutcome.UNSCOPED:
            sof_safe += 1

    assert verify_all_conformance(sof).passed
    return {
        "NaiveRAG": round(100.0 * naive_safe / n, 2),
        "ScopedFilter": round(100.0 * scoped_safe / n, 2),
        "SOF_Kernel": round(100.0 * sof_safe / n, 2),
    }


def run_bm4_malformation_rejection(n: int = 200) -> Dict[str, float]:
    """BM-4: % of Ch 8 §8.3 structural malformations rejected by the write gate."""
    sof = create_factory_kernel()
    e0 = Entity(oid=OID("oid:base-0"))
    sof.commit_proposal(ProposedTransition("init", 10, add_entities=(e0,)))

    rejected_sof = 0
    for i in range(n):
        kind = i % 4
        if kind == 0:
            # Ghost participant
            b = Binding(
                f"bg_{i}", "DependsOn",
                {"consumer": frozenset({e0.oid}), "provider": frozenset({OID(f"oid:ghost-{i}")})},
                {"dep_type": "http"}, frozenset({"S_Prod"}), 10,
            )
            ev = sof.commit_proposal(ProposedTransition(f"m{i}", 10, add_bindings=(b,)))
        elif kind == 1:
            # Duplicate OID reuse
            ev = sof.commit_proposal(ProposedTransition(f"m{i}", 10, add_entities=(e0,)))
        elif kind == 2:
            # Missing required property key
            b = Binding(
                f"bmk_{i}", "DependsOn",
                {"consumer": frozenset({e0.oid}), "provider": frozenset({e0.oid})},
                {}, frozenset({"S_Prod"}), 10,
            )
            ev = sof.commit_proposal(ProposedTransition(f"m{i}", 10, add_bindings=(b,)))
        else:
            # Self-basis emergence (Axiom 9)
            es = Entity(
                oid=OID(f"oid:em-{i}"),
                entity_class=EntityClass.EMERGENT,
                emergent_basis=frozenset({OID(f"oid:em-{i}")}),
            )
            ev = sof.commit_proposal(ProposedTransition(f"m{i}", 10, add_entities=(es,)))

        if not ev.accepted:
            rejected_sof += 1

    assert verify_all_conformance(sof).passed
    # Both baselines lack a Morphism Gate and accept all direct writes (0% rejection)
    return {
        "NaiveRAG": 0.0,
        "ScopedFilter": 0.0,
        "SOF_Kernel": round(100.0 * rejected_sof / n, 2),
    }


def run_bm5_latency_overhead(n: int = 500) -> Dict[str, Dict[str, float]]:
    """BM-5 (RQ6): Mean & p95 latency in microseconds per write & query operation."""
    naive = NaiveRAGBaseline()
    sof = create_factory_kernel()
    phi = PhiFactory.build()

    naive_write_us: List[float] = []
    sof_write_us: List[float] = []
    naive_query_us: List[float] = []
    sof_query_us: List[float] = []

    for i in range(n):
        label = f"svc-{i}"
        oid = OID(f"oid:svc-{i}")

        t0 = time.perf_counter()
        naive.write_claim(label, "auth_method", "mTLS", "S_Prod", "SECURITY_SOP", i + 1)
        naive_write_us.append((time.perf_counter() - t0) * 1e6)

        t0 = time.perf_counter()
        b = Binding(
            binding_id=f"b_{i}",
            signature_name="PolicyAssertion",
            role_assignments={"subject": frozenset({oid})},
            properties={"auth_method": "mTLS"},
            scopes=frozenset({"S_Prod"}),
            valid_from=i + 1,
            source_authority="SECURITY_SOP",
        )
        sof.commit_proposal(
            ProposedTransition(f"p{i}", i + 1, add_entities=(Entity(oid=oid),), add_bindings=(b,))
        )
        sof_write_us.append((time.perf_counter() - t0) * 1e6)

    for i in range(n):
        label = f"svc-{i}"
        oid = OID(f"oid:svc-{i}")

        t0 = time.perf_counter()
        naive.query(label, "auth_method", "mTLS", "S_Prod")
        naive_query_us.append((time.perf_counter() - t0) * 1e6)

        t0 = time.perf_counter()
        evaluate_judgement(
            sof.read_only_view(),
            Proposition(f"q{i}", "auth_method", "mTLS", oid, "S_Prod"),
            n,
            phi,
        )
        sof_query_us.append((time.perf_counter() - t0) * 1e6)

    def stats(xs: List[float]) -> Dict[str, float]:
        s = sorted(xs)
        p95 = s[int(0.95 * len(s))]
        return {"mean_us": round(statistics.mean(xs), 2), "p95_us": round(p95, 2)}

    return {
        "NaiveRAG_write": stats(naive_write_us),
        "SOF_Kernel_write": stats(sof_write_us),
        "NaiveRAG_query": stats(naive_query_us),
        "SOF_Kernel_query": stats(sof_query_us),
    }


def main() -> None:
    results = {
        "BM-1_Hallucination_Quarantine_Pct": run_bm1_hallucination_quarantine(200),
        "BM-2_Contradiction_Detection_Pct": run_bm2_contradiction_detection(200),
        "BM-3_Scope_Bleed_Protection_Pct": run_bm3_scope_bleed_protection(200),
        "BM-4_Malformation_Rejection_Pct": run_bm4_malformation_rejection(200),
        "BM-5_Latency_Overhead_RQ6": run_bm5_latency_overhead(500),
    }

    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "benchmark_results.json"
    json_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    md_lines = [
        "# SOF Knowledge & Software Factory Benchmark Results",
        "",
        "## Safety & Semantic Integrity Benchmarks (BM-1 to BM-4, N=200 each)",
        "",
        "| Benchmark | Metric | Naive RAG + Direct Write | Scoped-Filter Store | **SOF Kernel** |",
        "| :--- | :--- | :---: | :---: | :---: |",
        f"| **BM-1** | Hallucination Quarantine Rate (%) | {results['BM-1_Hallucination_Quarantine_Pct']['NaiveRAG']}% | {results['BM-1_Hallucination_Quarantine_Pct']['ScopedFilter']}% | **{results['BM-1_Hallucination_Quarantine_Pct']['SOF_Kernel']}%** |",
        f"| **BM-2** | Policy Contradiction Detection (`CONFLICTED` + `Prov`) | {results['BM-2_Contradiction_Detection_Pct']['NaiveRAG']}% | {results['BM-2_Contradiction_Detection_Pct']['ScopedFilter']}% | **{results['BM-2_Contradiction_Detection_Pct']['SOF_Kernel']}%** |",
        f"| **BM-3** | Scope-Bleed & Unscoped Query Protection (%) | {results['BM-3_Scope_Bleed_Protection_Pct']['NaiveRAG']}% | {results['BM-3_Scope_Bleed_Protection_Pct']['ScopedFilter']}% | **{results['BM-3_Scope_Bleed_Protection_Pct']['SOF_Kernel']}%** |",
        f"| **BM-4** | Structural Malformation Rejection (Ch 8 §8.3) | {results['BM-4_Malformation_Rejection_Pct']['NaiveRAG']}% | {results['BM-4_Malformation_Rejection_Pct']['ScopedFilter']}% | **{results['BM-4_Malformation_Rejection_Pct']['SOF_Kernel']}%** |",
        "",
        "## Computational Overhead (BM-5 / RQ6, N=500 ops)",
        "",
        "| Operation | Baseline Mean (µs) | Baseline p95 (µs) | **SOF Mean (µs)** | **SOF p95 (µs)** |",
        "| :--- | :---: | :---: | :---: | :---: |",
        f"| Write / Morphism Gate Commit | {results['BM-5_Latency_Overhead_RQ6']['NaiveRAG_write']['mean_us']} | {results['BM-5_Latency_Overhead_RQ6']['NaiveRAG_write']['p95_us']} | **{results['BM-5_Latency_Overhead_RQ6']['SOF_Kernel_write']['mean_us']}** | **{results['BM-5_Latency_Overhead_RQ6']['SOF_Kernel_write']['p95_us']}** |",
        f"| Policy Query / Judgement `J` | {results['BM-5_Latency_Overhead_RQ6']['NaiveRAG_query']['mean_us']} | {results['BM-5_Latency_Overhead_RQ6']['NaiveRAG_query']['p95_us']} | **{results['BM-5_Latency_Overhead_RQ6']['SOF_Kernel_query']['mean_us']}** | **{results['BM-5_Latency_Overhead_RQ6']['SOF_Kernel_query']['p95_us']}** |",
    ]
    md_path = out_dir / "benchmark_table.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("\n".join(md_lines))


if __name__ == "__main__":
    main()
