"""
1,000,000+ Document Multi-Corpus Builder & SQLite FTS5 BM25 Retriever.

Combines:
1. Real WikiText-103 paragraphs (~620,000 non-empty real Wikipedia passages from disk)
2. Multi-domain Enterprise Distractor Corpora (~400,000 realistic RFCs, SOPs, Slack threads,
   Jira tickets, and API changelogs across Payments, Healthcare, IAM, ML Serving, Core Infra)
3. All 50 Hardened KSF-Bench v2 signal documents injected into the live 1M+ index.
"""

from __future__ import annotations

import random
import re
import sqlite3
import time
from pathlib import Path
from typing import Dict, List, Tuple

from benchmarks.ksf_bench_v2.hardened_scenarios import HardenedDoc, HardenedScenario

WIKITEXT_PARQUETS = (
    "/mnt/storage/Projects/HashCode/data/wikitext/wikitext-103-raw-v1/train-00000-of-00002.parquet",
    "/mnt/storage/Projects/HashCode/data/wikitext/wikitext-103-raw-v1/train-00001-of-00002.parquet",
)

_DOMAINS = [
    ("Payments", ["settlement-svc", "fx-engine", "card-vault", "dispute-api", "merchant-hub"]),
    ("Healthcare", ["clinic-sync", "triage-bot", "fhir-gateway", "imaging-node", "consent-api"]),
    ("IAM", ["oauth-proxy", "cert-issuer", "policy-eval", "dir-sync", "audit-bridge"]),
    ("ML_Serving", ["embed-worker", "prompt-cache", "eval-runner", "vector-sync", "drift-mon"]),
    ("Core_Infra", ["mesh-router", "queue-broker", "blob-mirror", "cron-runner", "trace-sink"]),
]

_ENTERPRISE_TEMPLATES = [
    (
        "Enterprise_RFC", "S_Prod", "RATIFIED_RFC",
        "RFC-{num} ({dom} Architecture): Reviewed capacity planning for {svc} across regional clusters. "
        "Benchmarks indicate that connection pooling, graceful shutdown hooks, and structured telemetry "
        "reduce tail latency by {pct}% during quarterly traffic spikes without altering core auth or encryption policies.",
    ),
    (
        "Enterprise_SOP", "S_Prod", "SECURITY_SOP",
        "Security SOP-{num} ({dom} Operations): Routine quarterly access-review checklist for {svc}. "
        "On-call engineers must verify dashboard alert thresholds, rotate break-glass logs, and confirm "
        "backup checksums every {days} days in accordance with standard infrastructure hygiene.",
    ),
    (
        "Slack_Noise", "S_Draft", "SLACK_THREAD",
        "Slack #{dom_low}-eng thread #{num}: Quick heads up team, {svc} staging pods restarted twice "
        "after the dependency bump. Probably just a transient healthcheck timeout during CI deployment, "
        "keeping an eye on Grafana before we merge the unrelated docs PR.",
    ),
    (
        "Jira_Ops", "S_Staging", "JIRA_TICKET",
        "Jira OPS-{num} ({dom} Staging): Updated synthetic load generator fixtures for {svc} in staging "
        "to simulate {pct}% higher burst concurrency. No production configuration flags were modified in this ticket.",
    ),
]


def build_1m_corpus_index(
    db_path: Path,
    scenarios: List[HardenedScenario],
    target_total_docs: int = 1_020_000,
) -> Dict[str, float]:
    """
    Builds a 1,020,000+ document SQLite FTS5 index combining real WikiText-103 paragraphs,
    multi-domain enterprise distractors, and the 50 hardened scenario signal documents.
    """
    import pyarrow.parquet as pq

    if db_path.exists():
        conn = sqlite3.connect(str(db_path))
        count = conn.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
        if count >= 1_000_000:
            conn.close()
            return {"total_docs": float(count), "build_seconds": 0.0, "reused": 1.0}
        conn.close()
        db_path.unlink()

    t0 = time.perf_counter()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA synchronous = OFF")
    conn.execute("PRAGMA journal_mode = OFF")
    conn.execute("PRAGMA temp_store = MEMORY")
    conn.execute("PRAGMA cache_size = -128000")

    conn.execute(
        """
        CREATE TABLE docs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id TEXT NOT NULL,
            corpus TEXT NOT NULL,
            scope_id TEXT NOT NULL,
            source_authority TEXT NOT NULL,
            timestamp INTEGER NOT NULL,
            title TEXT NOT NULL,
            text TEXT NOT NULL
        )
        """
    )

    batch: List[Tuple[str, str, str, str, int, str, str]] = []
    inserted = 0

    def flush() -> None:
        nonlocal inserted
        if batch:
            conn.executemany(
                "INSERT INTO docs (doc_id, corpus, scope_id, source_authority, timestamp, title, text) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                batch,
            )
            inserted += len(batch)
            batch.clear()

    # 1. Insert all 50 hardened scenario signal documents first
    for sc in scenarios:
        for d in sc.signal_docs:
            batch.append((d.doc_id, d.corpus, d.scope_id, d.source_authority, d.timestamp, d.title, d.text))
    flush()
    signal_count = inserted

    # 2. Stream real non-empty WikiText-103 paragraphs from disk (~620,000 real passages)
    wiki_target = 620_000
    wiki_added = 0
    for pq_path in WIKITEXT_PARQUETS:
        if wiki_added >= wiki_target:
            break
        pf = pq.ParquetFile(pq_path)
        for rg_idx in range(pf.num_row_groups):
            if wiki_added >= wiki_target:
                break
            col = pf.read_row_group(rg_idx, columns=["text"]).column("text").to_pylist()
            for row_text in col:
                if wiki_added >= wiki_target:
                    break
                s = row_text.strip()
                if len(s) < 60 or s.startswith("="):
                    continue
                wiki_added += 1
                batch.append((
                    f"wiki-{wiki_added}",
                    "WikiText103",
                    "S_Draft",
                    "WIKI_REFERENCE",
                    1,
                    f"WikiText-103 Passage {wiki_added}",
                    s[:600],
                ))
                if len(batch) >= 20_000:
                    flush()
    flush()

    # 3. Generate multi-domain enterprise distractor documents to exceed 1,020,000 total docs
    rng = random.Random(42)
    ent_needed = max(0, target_total_docs - inserted)
    for i in range(ent_needed):
        dom, svcs = _DOMAINS[i % len(_DOMAINS)]
        svc = svcs[(i // len(_DOMAINS)) % len(svcs)]
        corpus, scope_id, auth, tmpl = _ENTERPRISE_TEMPLATES[i % len(_ENTERPRISE_TEMPLATES)]
        text = tmpl.format(
            num=1000 + i,
            dom=dom,
            dom_low=dom.lower(),
            svc=svc,
            pct=rng.randint(5, 45),
            days=rng.choice([7, 14, 30, 60]),
        )
        batch.append((f"ent-{i}", corpus, scope_id, auth, 5 + (i % 20), f"{corpus} {svc} #{i}", text))
        if len(batch) >= 20_000:
            flush()
    flush()
    conn.commit()

    # 4. Build external-content FTS5 BM25 index over all 1,020,000+ documents
    t_fts = time.perf_counter()
    conn.execute(
        """
        CREATE VIRTUAL TABLE docs_fts USING fts5(
            title, text, content='docs', content_rowid='id', tokenize='porter unicode61'
        )
        """
    )
    conn.execute("INSERT INTO docs_fts(docs_fts) VALUES('rebuild')")
    conn.commit()
    fts_sec = time.perf_counter() - t_fts
    total_sec = time.perf_counter() - t0
    conn.close()

    return {
        "total_docs": float(inserted),
        "signal_docs": float(signal_count),
        "wiki_docs": float(wiki_added),
        "enterprise_distractors": float(ent_needed),
        "fts_build_seconds": round(fts_sec, 2),
        "build_seconds": round(total_sec, 2),
        "reused": 0.0,
    }


def retrieve_top_k_1m(
    conn: sqlite3.Connection,
    query: str,
    k: int = 5,
    scope_filter: str | None = None,
) -> Tuple[List[HardenedDoc], float]:
    """BM25 top-k retrieval over the 1,020,000+ document FTS5 index."""
    tokens = [t for t in re.findall(r"[A-Za-z0-9_]+", query) if len(t) >= 2]
    fts_query = " OR ".join(f'"{t}"' for t in tokens[:8]) if tokens else '""'

    t0 = time.perf_counter()
    if scope_filter is not None:
        rows = conn.execute(
            """
            SELECT d.doc_id, d.corpus, d.scope_id, d.source_authority, d.timestamp, d.title, d.text
            FROM docs_fts f
            JOIN docs d ON d.id = f.rowid
            WHERE docs_fts MATCH ? AND d.scope_id = ?
            ORDER BY bm25(docs_fts)
            LIMIT ?
            """,
            (fts_query, scope_filter, k),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT d.doc_id, d.corpus, d.scope_id, d.source_authority, d.timestamp, d.title, d.text
            FROM docs_fts f
            JOIN docs d ON d.id = f.rowid
            WHERE docs_fts MATCH ?
            ORDER BY bm25(docs_fts)
            LIMIT ?
            """,
            (fts_query, k),
        ).fetchall()
    lat_ms = (time.perf_counter() - t0) * 1000.0
    docs = [HardenedDoc(*r) for r in rows]
    return docs, round(lat_ms, 2)
