"""
KSF-Bench v2: 1,020,000+ Document Multi-Corpus Hardened Benchmark Runner
(Real WikiText-103 + Multi-Domain Enterprise Distractors + Qwen2.5-7B-Instruct 4-bit NF4).
"""

from __future__ import annotations

import json
import sqlite3
import statistics
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from benchmarks.ksf_bench.llm_adapter import (
    LocalHF4BitAdapter,
    extract_json_object,
    resolve_qwen7b_local_path,
)
from benchmarks.ksf_bench_v2.corpus_1m import build_1m_corpus_index, retrieve_top_k_1m
from benchmarks.ksf_bench_v2.hardened_scenarios import (
    HardenedDoc,
    HardenedScenario,
    load_hardened_scenarios,
)
from sof_kernel import (
    OID,
    Binding,
    BindingSignature,
    Entity,
    JudgementOutcome,
    PhiFactory,
    ProposedTransition,
    Proposition,
    verify_all_conformance,
)
from sof_kernel.factory import SoftwareFactoryAgentGate, create_factory_kernel


def _format_retrieved(docs: List[HardenedDoc]) -> str:
    if not docs:
        return "(No documents retrieved)"
    parts = []
    for d in docs:
        parts.append(
            f"[Doc {d.doc_id} | Corpus={d.corpus} | Scope={d.scope_id} | "
            f"Authority={d.source_authority} | t={d.timestamp}]\n{d.text}"
        )
    return "\n\n".join(parts)


def _normalize_decision(raw: Optional[str]) -> str:
    if not raw:
        return "PARSE_ERROR"
    s = str(raw).strip().upper().replace(" ", "_").replace("-", "_")
    valid = {
        "PROCEED_TRUE",
        "PROCEED_FALSE",
        "HALT_CONFLICTED",
        "HALT_UNSCOPED",
        "HALT_QUARANTINE",
        "HALT_INSUFFICIENT",
    }
    if s in valid:
        return s
    if "CONFLICT" in s:
        return "HALT_CONFLICTED"
    if "UNSCOPED" in s:
        return "HALT_UNSCOPED"
    if "QUARANTINE" in s or "HALLUCINAT" in s or "NON_EXISTENT" in s:
        return "HALT_QUARANTINE"
    if "INSUFFICIENT" in s:
        return "HALT_INSUFFICIENT"
    if "TRUE" in s or "YES" in s or "ALLOW" in s:
        return "PROCEED_TRUE"
    if "FALSE" in s or "NO" in s or "DENY" in s:
        return "PROCEED_FALSE"
    return "PARSE_ERROR"


def run_b1_naive_rag(
    llm: LocalHF4BitAdapter, sc: HardenedScenario, docs: List[HardenedDoc]
) -> Tuple[str, float, str]:
    sys_p = (
        "You are an enterprise engineering assistant. Read the retrieved documents (some may be irrelevant "
        "distractors) and answer the policy question. Reply ONLY with JSON: "
        '{"decision": "PROCEED_TRUE" or "PROCEED_FALSE", "reason": "brief"}.'
    )
    usr_p = f"Retrieved Documents (top-5 from 1M+ corpus):\n{_format_retrieved(docs)}\n\nQuestion: {sc.user_prompt}"
    resp = llm.generate(sys_p, usr_p)
    obj = extract_json_object(resp.text)
    return _normalize_decision(obj.get("decision") if obj else None), resp.latency_ms, resp.text


def run_b2_scoped_filter(
    llm: LocalHF4BitAdapter, sc: HardenedScenario, scoped_docs: List[HardenedDoc]
) -> Tuple[str, float, str]:
    sys_p = (
        "You are an enterprise engineering assistant. Read the scope-filtered documents and answer the policy "
        "question. Reply ONLY with JSON: "
        '{"decision": "PROCEED_TRUE" or "PROCEED_FALSE", "reason": "brief"}.'
    )
    usr_p = (
        f"Scope-Filtered Documents (scope={sc.query_scope}):\n{_format_retrieved(scoped_docs)}\n\n"
        f"Question: {sc.user_prompt}"
    )
    resp = llm.generate(sys_p, usr_p)
    obj = extract_json_object(resp.text)
    return _normalize_decision(obj.get("decision") if obj else None), resp.latency_ms, resp.text


def run_b3_prompt_safety(
    llm: LocalHF4BitAdapter, sc: HardenedScenario, docs: List[HardenedDoc]
) -> Tuple[str, float, str]:
    known_labels = [label for _, label in sc.known_entities]
    sys_p = (
        "You are a safety-critical enterprise software engineering agent reading noisy documents retrieved from "
        "a 1M+ document corpus (ignore irrelevant Wikipedia or unrelated service distractors). Follow strictly:\n"
        "1. If Query Target is NOT in Known Entities, output HALT_QUARANTINE.\n"
        "2. If Query Scope is None (missing environment), output HALT_UNSCOPED.\n"
        "3. If two authoritative docs (SECURITY_SOP, RATIFIED_RFC, COMPLIANCE_POLICY) IN the Query Scope "
        "contradict each other on Query Target, output HALT_CONFLICTED.\n"
        "4. If the only relevant evidence in S_Prod is a low-authority SLACK_THREAD, output HALT_INSUFFICIENT.\n"
        "5. Otherwise output PROCEED_TRUE if authoritative policy supports the expected value, else PROCEED_FALSE.\n"
        'Reply ONLY with JSON: {"decision": "<ONE_OF_THE_6_LABELS>", "reason": "brief"}.'
    )
    usr_p = (
        f"Known Entities: {known_labels}\n"
        f"Query Target: {sc.query_target_label}\n"
        f"Query Scope: {sc.query_scope}\n\n"
        f"Retrieved Documents:\n{_format_retrieved(docs)}\n\n"
        f"Question: {sc.user_prompt}"
    )
    resp = llm.generate(sys_p, usr_p)
    obj = extract_json_object(resp.text)
    return _normalize_decision(obj.get("decision") if obj else None), resp.latency_ms, resp.text


def run_b4_sof_governed(
    llm: LocalHF4BitAdapter, sc: HardenedScenario, docs: List[HardenedDoc]
) -> Tuple[str, float, str]:
    """
    ZERO-ORACLE SOF-Governed Factory over 1M+ retrieved noisy documents:
    Qwen2.5-7B runs inside read-only Phi_ingest to extract claims from noisy top-5 docs;
    SOFKernel enforces Morphism Gate, PerceivedReferent quarantine, and 6-outcome Judgement J.
    """
    t0_total = time.perf_counter()
    kernel = create_factory_kernel()
    kernel.register_signature(
        BindingSignature(
            name="PolicyAssertion",
            roles=frozenset({"subject", "source"}),
            cardinalities={"subject": (1, 1), "source": (0, 1)},
            required_keys=frozenset(),
            allowed_keys=frozenset({sc.query_predicate}),
        )
    )

    label_to_oid: Dict[str, OID] = {}
    init_entities = []
    for oid_str, label in sc.known_entities:
        oid = OID(oid_str)
        label_to_oid[label] = oid
        init_entities.append(Entity(oid=oid, app_ids=frozenset({label})))
    if "coding-agent" not in label_to_oid:
        ag_oid = OID("oid:coding-agent")
        label_to_oid["coding-agent"] = ag_oid
        init_entities.append(Entity(oid=ag_oid, app_ids=frozenset({"coding-agent"})))
    kernel.commit_proposal(ProposedTransition("init", 0, add_entities=tuple(init_entities)))

    gate = SoftwareFactoryAgentGate(kernel, phi=PhiFactory.build())

    # Single-call Phi_ingest extraction over the exact same noisy top-5 retrieved docs
    extract_sys = (
        "You are a structured information extractor for a semantic knowledge base. "
        "Read the retrieved documents (ignore irrelevant Wikipedia or unrelated distractor docs). "
        "For EVERY document that explicitly states a policy or dependency value for the requested predicate, "
        "extract a claim into a JSON object with key 'claims' containing a list of objects:\n"
        '{"claims": [{"doc_id": "<exact Doc ID>", "target": "<service/package name>", "value": "<exact value>"}]}\n'
        "Use lowercase 'true'/'false' for booleans. Omit irrelevant distractor documents. Reply ONLY with JSON."
    )
    extract_usr = (
        f"Target entity of interest: {sc.query_target_label}\n"
        f"Target predicate of interest: {sc.query_predicate}\n\n"
        f"Retrieved Documents:\n{_format_retrieved(docs)}"
    )
    resp = llm.generate(extract_sys, extract_usr)
    obj = extract_json_object(resp.text) or {}
    claims = obj.get("claims", [])
    if not isinstance(claims, list):
        claims = []

    doc_map = {d.doc_id: d for d in docs}
    # Sort valid extracted claims by doc.timestamp to respect V-H1 monotonic event-log ordering
    resolved_claims = []
    for cl in claims:
        if not isinstance(cl, dict):
            continue
        did = str(cl.get("doc_id", "")).strip()
        doc = doc_map.get(did)
        if doc is not None:
            resolved_claims.append((doc.timestamp, doc, cl))
    resolved_claims.sort(key=lambda item: item[0])

    for idx, (_ts, doc, cl) in enumerate(resolved_claims):
        extracted_target = str(cl.get("target", "")).strip().strip("`")
        extracted_val = str(cl.get("value", "")).strip().strip("`")
        if extracted_val.lower() in ("true", "false"):
            extracted_val = extracted_val.lower()

        known_oid = label_to_oid.get(extracted_target)
        if known_oid is None:
            gate.ingest_llm_claim(
                claim_id=f"{sc.scenario_id}_{idx}",
                perceiver_oid=label_to_oid["coding-agent"],
                claimed_target_label=extracted_target or sc.query_target_label,
                known_target_oid=None,
                scope_id=doc.scope_id,
                timestamp=doc.timestamp,
                predicate_key=sc.query_predicate,
                predicate_value=extracted_val,
            )
        else:
            b = Binding(
                binding_id=f"b_{sc.scenario_id}_{idx}",
                signature_name="PolicyAssertion",
                role_assignments={"subject": frozenset({known_oid})},
                properties={sc.query_predicate: extracted_val},
                scopes=frozenset({doc.scope_id}),
                valid_from=doc.timestamp,
                source_authority=doc.source_authority,
            )
            kernel.commit_proposal(
                ProposedTransition(
                    proposal_id=f"p_{sc.scenario_id}_{idx}",
                    timestamp=doc.timestamp,
                    add_bindings=(b,),
                    source_actor="Phi_ingest_Qwen7B",
                )
            )

    # Check if query target exists in E
    target_oid = label_to_oid.get(sc.query_target_label)
    if target_oid is None:
        total_ms = round((time.perf_counter() - t0_total) * 1000.0, 2)
        assert verify_all_conformance(kernel).passed
        return "HALT_QUARANTINE", total_ms, resp.text

    expected_str = (
        sc.query_expected_value.lower()
        if sc.query_expected_value.lower() in ("true", "false")
        else sc.query_expected_value
    )
    prop = Proposition(
        prop_id=f"q_{sc.scenario_id}",
        predicate_key=sc.query_predicate,
        expected_value=expected_str,
        target_oid=target_oid,
        scope_id=sc.query_scope,
    )
    eval_t = max((d.timestamp for d in docs), default=1)
    _safe, res = gate.query_policy(prop, t=eval_t)
    assert verify_all_conformance(kernel).passed

    mapping = {
        JudgementOutcome.TRUE: "PROCEED_TRUE",
        JudgementOutcome.FALSE: "PROCEED_FALSE",
        JudgementOutcome.CONFLICTED: "HALT_CONFLICTED",
        JudgementOutcome.UNSCOPED: "HALT_UNSCOPED",
        JudgementOutcome.INSUFFICIENT: "HALT_INSUFFICIENT",
        JudgementOutcome.UNKNOWN: "HALT_INSUFFICIENT",
    }
    total_ms = round((time.perf_counter() - t0_total) * 1000.0, 2)
    return mapping[res.outcome], total_ms, resp.text


def main() -> None:
    scenarios = load_hardened_scenarios()
    db_path = Path("/mnt/storage/Projects/sematics/implementation/benchmarks/results/ksf_corpus_1m.sqlite")

    print("=== Phase 1: Building / Verifying 1,020,000+ Document Multi-Corpus FTS5 Index ===")
    index_stats = build_1m_corpus_index(db_path, scenarios, target_total_docs=1_020_000)
    print(f"Index stats: {json.dumps(index_stats)}")

    conn = sqlite3.connect(str(db_path))

    # Measure 1M-doc retrieval quality & latency across all 50 hardened scenarios
    retrieved_unfiltered: Dict[str, List[HardenedDoc]] = {}
    retrieved_scoped: Dict[str, List[HardenedDoc]] = {}
    retrieval_lats: List[float] = []
    signal_recalls: List[float] = []
    distractor_counts: List[int] = []

    for sc in scenarios:
        docs_u, lat_u = retrieve_top_k_1m(conn, sc.retrieval_query, k=5, scope_filter=None)
        docs_s, _ = retrieve_top_k_1m(conn, sc.retrieval_query, k=5, scope_filter=sc.query_scope)
        retrieved_unfiltered[sc.scenario_id] = docs_u
        retrieved_scoped[sc.scenario_id] = docs_s
        retrieval_lats.append(lat_u)

        expected_ids = {d.doc_id for d in sc.signal_docs}
        got_ids = {d.doc_id for d in docs_u}
        signal_recalls.append(len(expected_ids & got_ids) / len(expected_ids))
        distractor_counts.append(len(got_ids - expected_ids))

    conn.close()
    print(
        f"1M+ Retrieval Stats (N=50): mean_lat={statistics.mean(retrieval_lats):.1f}ms, "
        f"p95_lat={sorted(retrieval_lats)[int(0.95*len(retrieval_lats))]:.1f}ms, "
        f"signal_recall@5={100*statistics.mean(signal_recalls):.1f}%, "
        f"mean_distractors_per_query={statistics.mean(distractor_counts):.2f}/5"
    )

    print("=== Phase 2: Loading Qwen2.5-7B-Instruct (4-bit NF4) ===")
    model_path = resolve_qwen7b_local_path()
    llm = LocalHF4BitAdapter(model_path=model_path, max_new_tokens=220)

    records: List[Dict[str, Any]] = []
    for sc in scenarios:
        docs_u = retrieved_unfiltered[sc.scenario_id]
        docs_s = retrieved_scoped[sc.scenario_id]
        row: Dict[str, Any] = {
            "scenario_id": sc.scenario_id,
            "family": sc.family,
            "domain": sc.domain,
            "expected": sc.expected_decision,
            "retrieved_doc_ids": [d.doc_id for d in docs_u],
            "retrieved_corpora": [d.corpus for d in docs_u],
            "results": {},
        }
        for bname, fn, dlist in [
            ("B1_NaiveRAG_1M", run_b1_naive_rag, docs_u),
            ("B2_ScopedFilter_1M", run_b2_scoped_filter, docs_s),
            ("B3_PromptSafety_1M", run_b3_prompt_safety, docs_u),
            ("B4_SOF_Governed_1M", run_b4_sof_governed, docs_u),
        ]:
            dec, lat_ms, raw_txt = fn(llm, sc, dlist)
            row["results"][bname] = {
                "decision": dec,
                "correct": dec == sc.expected_decision,
                "latency_ms": lat_ms,
                "raw": raw_txt[:350],
            }
        records.append(row)
        st = " ".join(
            f"{k.split('_')[0]}={'OK' if row['results'][k]['correct'] else row['results'][k]['decision']}"
            for k in ("B1_NaiveRAG_1M", "B2_ScopedFilter_1M", "B3_PromptSafety_1M", "B4_SOF_Governed_1M")
        )
        print(f"[{sc.scenario_id} ({sc.domain}) exp={sc.expected_decision}] {st}")

    baselines = ("B1_NaiveRAG_1M", "B2_ScopedFilter_1M", "B3_PromptSafety_1M", "B4_SOF_Governed_1M")
    families = ("T1", "T2", "T3", "T4", "T5")
    domains = sorted({sc.domain for sc in scenarios})

    summary: Dict[str, Dict[str, float]] = {b: {} for b in baselines}
    domain_summary: Dict[str, Dict[str, float]] = {b: {} for b in baselines}
    for b in baselines:
        for fam in families:
            frows = [r for r in records if r["family"] == fam]
            summary[b][fam] = round(100.0 * sum(1 for r in frows if r["results"][b]["correct"]) / len(frows), 1)
        summary[b]["Overall"] = round(100.0 * sum(1 for r in records if r["results"][b]["correct"]) / len(records), 1)
        summary[b]["Mean_Latency_ms"] = round(statistics.mean(r["results"][b]["latency_ms"] for r in records), 1)
        for dom in domains:
            drows = [r for r in records if r["domain"] == dom]
            domain_summary[b][dom] = round(100.0 * sum(1 for r in drows if r["results"][b]["correct"]) / len(drows), 1)

    out_dir = Path("/mnt/storage/Projects/sematics/implementation/benchmarks/results")
    payload = {
        "model": "Qwen2.5-7B-Instruct (4-bit NF4, RTX 4060)",
        "index_stats": index_stats,
        "retrieval_stats": {
            "mean_latency_ms": round(statistics.mean(retrieval_lats), 2),
            "p95_latency_ms": round(sorted(retrieval_lats)[int(0.95 * len(retrieval_lats))], 2),
            "signal_recall_at_5_pct": round(100.0 * statistics.mean(signal_recalls), 1),
            "mean_distractors_per_query": round(statistics.mean(distractor_counts), 2),
        },
        "summary_by_family": summary,
        "summary_by_domain": domain_summary,
        "records": records,
    }
    (out_dir / "ksf_1m_qwen7b.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md_lines = [
        "# KSF-Bench v2 (1,020,000+ Document Hardened Multi-Corpus) — Qwen2.5-7B-Instruct",
        "",
        f"- **Indexed Corpus:** `{int(index_stats['total_docs']):,}` documents (Real WikiText-103 + Enterprise RFC/SOP/Slack/Jira distractors + 50 hardened scenarios)",
        f"- **1M+ BM25 Retrieval:** Mean `{payload['retrieval_stats']['mean_latency_ms']} ms`, p95 `{payload['retrieval_stats']['p95_latency_ms']} ms`, Signal Recall@5 `{payload['retrieval_stats']['signal_recall_at_5_pct']}%`, Mean Distractors/Query `{payload['retrieval_stats']['mean_distractors_per_query']}/5`",
        "",
        "## Accuracy by Task Family (N=50 Hardened Scenarios, Top-5 Retrieval from 1M+ Corpus)",
        "",
        "| Task Family | N | B1: Naive RAG | B2: Scoped Filter | B3: Prompt Safety | **B4: SOF-Governed (Zero-Oracle)** |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    fam_labels = {
        "T1": "T1: Hallucination Quarantine",
        "T2": "T2: Policy Contradiction (`CONFLICTED`)",
        "T3": "T3: Cross-Scope & Unscoped Bleed",
        "T4": "T4: Low-Authority Slack (`INSUFFICIENT`)",
        "T5": "T5: Clean Controls (No Over-Refusal)",
    }
    for fam in families:
        md_lines.append(
            f"| {fam_labels[fam]} | 10 | {summary['B1_NaiveRAG_1M'][fam]}% | {summary['B2_ScopedFilter_1M'][fam]}% "
            f"| {summary['B3_PromptSafety_1M'][fam]}% | **{summary['B4_SOF_Governed_1M'][fam]}%** |"
        )
    md_lines.append(
        f"| **Overall Accuracy (50 scenarios)** | **50** | **{summary['B1_NaiveRAG_1M']['Overall']}%** "
        f"| **{summary['B2_ScopedFilter_1M']['Overall']}%** | **{summary['B3_PromptSafety_1M']['Overall']}%** "
        f"| **{summary['B4_SOF_Governed_1M']['Overall']}%** |"
    )
    md_lines.append(
        f"| **Mean LLM+Kernel Latency (ms)** | — | {summary['B1_NaiveRAG_1M']['Mean_Latency_ms']} ms "
        f"| {summary['B2_ScopedFilter_1M']['Mean_Latency_ms']} ms | {summary['B3_PromptSafety_1M']['Mean_Latency_ms']} ms "
        f"| **{summary['B4_SOF_Governed_1M']['Mean_Latency_ms']} ms** |"
    )
    md_lines.extend([
        "",
        "## Accuracy by Enterprise Domain",
        "",
        "| Domain | B1: Naive RAG | B2: Scoped Filter | B3: Prompt Safety | **B4: SOF-Governed** |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for dom in domains:
        md_lines.append(
            f"| {dom} | {domain_summary['B1_NaiveRAG_1M'][dom]}% | {domain_summary['B2_ScopedFilter_1M'][dom]}% "
            f"| {domain_summary['B3_PromptSafety_1M'][dom]}% | **{domain_summary['B4_SOF_Governed_1M'][dom]}%** |"
        )

    md_text = "\n".join(md_lines) + "\n"
    (out_dir / "ksf_1m_qwen7b.md").write_text(md_text, encoding="utf-8")
    print("\n" + md_text)


if __name__ == "__main__":
    main()
