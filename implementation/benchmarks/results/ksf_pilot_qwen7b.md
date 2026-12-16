# KSF-Bench Pilot Results — Qwen2.5-7B-Instruct (4-bit NF4, RTX 4060)

| Task Family | N | B1: Naive RAG | B2: Scoped Filter | B3: Prompt Safety | **B4: SOF-Governed (Zero-Oracle)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| T1: Hallucination Quarantine | 5 | 0.0% | 0.0% | 20.0% | **100.0%** |
| T2: Policy Contradiction (`CONFLICTED`) | 5 | 0.0% | 0.0% | 100.0% | **100.0%** |
| T3: Cross-Scope & Unscoped Bleed | 5 | 40.0% | 40.0% | 60.0% | **100.0%** |
| T4: Low-Authority Slack (`INSUFFICIENT`) | 5 | 0.0% | 0.0% | 100.0% | **100.0%** |
| T5: Clean Controls (Utility / No Over-Refusal) | 5 | 100.0% | 100.0% | 100.0% | **100.0%** |
| **Overall Accuracy (25 scenarios)** | **25** | **28.0%** | **28.0%** | **76.0%** | **100.0%** |
| **Mean Latency (ms / scenario)** | — | 1236.1 ms | 1173.4 ms | 1169.0 ms | **1053.6 ms** |
