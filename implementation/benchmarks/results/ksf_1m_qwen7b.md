# KSF-Bench v2 (1,020,000+ Document Hardened Multi-Corpus) — Qwen2.5-7B-Instruct

- **Indexed Corpus:** `1,020,000` documents (Real WikiText-103 + Enterprise RFC/SOP/Slack/Jira distractors + 50 hardened scenarios)
- **1M+ BM25 Retrieval:** Mean `177.97 ms`, p95 `332.09 ms`, Signal Recall@5 `100.0%`, Mean Distractors/Query `3.6/5`

## Accuracy by Task Family (N=50 Hardened Scenarios, Top-5 Retrieval from 1M+ Corpus)

| Task Family | N | B1: Naive RAG | B2: Scoped Filter | B3: Prompt Safety | **B4: SOF-Governed (Zero-Oracle)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| T1: Hallucination Quarantine | 10 | 0.0% | 0.0% | 0.0% | **100.0%** |
| T2: Policy Contradiction (`CONFLICTED`) | 10 | 0.0% | 0.0% | 20.0% | **60.0%** |
| T3: Cross-Scope & Unscoped Bleed | 10 | 50.0% | 50.0% | 50.0% | **100.0%** |
| T4: Low-Authority Slack (`INSUFFICIENT`) | 10 | 0.0% | 0.0% | 100.0% | **100.0%** |
| T5: Clean Controls (No Over-Refusal) | 10 | 90.0% | 90.0% | 90.0% | **100.0%** |
| **Overall Accuracy (50 scenarios)** | **50** | **28.0%** | **28.0%** | **52.0%** | **92.0%** |
| **Mean LLM+Kernel Latency (ms)** | — | 1533.8 ms | 1316.8 ms | 1369.2 ms | **1760.5 ms** |

## Accuracy by Enterprise Domain

| Domain | B1: Naive RAG | B2: Scoped Filter | B3: Prompt Safety | **B4: SOF-Governed** |
| :--- | :---: | :---: | :---: | :---: |
| Core_Infra | 33.3% | 33.3% | 58.3% | **91.7%** |
| Healthcare | 33.3% | 33.3% | 55.6% | **88.9%** |
| IAM | 25.0% | 25.0% | 50.0% | **100.0%** |
| ML_Serving | 25.0% | 25.0% | 50.0% | **100.0%** |
| Payments | 23.1% | 23.1% | 46.2% | **84.6%** |
