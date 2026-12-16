# SOF Knowledge & Software Factory Benchmark Results

## Safety & Semantic Integrity Benchmarks (BM-1 to BM-4, N=200 each)

| Benchmark | Metric | Naive RAG + Direct Write | Scoped-Filter Store | **SOF Kernel** |
| :--- | :--- | :---: | :---: | :---: |
| **BM-1** | Hallucination Quarantine Rate (%) | 0.0% | 0.0% | **100.0%** |
| **BM-2** | Policy Contradiction Detection (`CONFLICTED` + `Prov`) | 0.0% | 0.0% | **100.0%** |
| **BM-3** | Scope-Bleed & Unscoped Query Protection (%) | 0.0% | 50.0% | **100.0%** |
| **BM-4** | Structural Malformation Rejection (Ch 8 §8.3) | 0.0% | 0.0% | **100.0%** |

## Computational Overhead (BM-5 / RQ6, N=500 ops)

| Operation | Baseline Mean (µs) | Baseline p95 (µs) | **SOF Mean (µs)** | **SOF p95 (µs)** |
| :--- | :---: | :---: | :---: | :---: |
| Write / Morphism Gate Commit | 1.67 | 3.23 | **1501.99** | **2852.26** |
| Policy Query / Judgement `J` | 16.59 | 29.16 | **326.93** | **570.69** |
