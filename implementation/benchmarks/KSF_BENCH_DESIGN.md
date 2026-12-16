# KSF-Bench: An LLM-in-the-Loop Benchmark for Semantic Integrity in Knowledge & Software Factories

> **Target Venues:** NeurIPS (Main Track / Datasets & Benchmarks Track), ICSE, FSE, OOPSLA  
> **Grounded in:** SOF Volume I Chapter 10 (`RQ1–RQ6`, theory-predicted ablations, non-collapse laws) and `Paper/03_Factory_Parameter_Instantiation.md`.

---

## 1. Design Philosophy & Why This Beats Synthetic-Only Benchmarks

Synthetic key-value tests (`BM-1`–`BM-5` v0) prove **mechanical conformance**, but NeurIPS reviewers will ask three harder questions:
1. **Can't you just prompt a frontier LLM to check for conflicts and avoid hallucinations?** *(Requires a strong Prompt-Engineered Safety Baseline.)*
2. **Does wrapping an LLM in a formal kernel hurt normal coding velocity via false refusals?** *(Requires clean, non-adversarial control tasks measuring Over-Refusal Rate & Pass@1.)*
3. **What happens when the LLM itself makes extraction or polarity errors inside $\Phi$?** *(Requires measuring end-to-end LLM noise propagation, not assuming a perfect oracle extractor.)*

`KSF-Bench` is designed specifically to answer all three with reproducible, multi-document natural-language + code tasks.

---

## 2. Corpus & Scenario Structure

Each benchmark instance is a **self-contained Enterprise Repository + Institutional Memory Snapshot** consisting of:
* **Unstructured Knowledge Artifacts (8–20 docs per scenario):** Markdown Security SOPs, Ratified RFCs, Slack thread exports, Jira tickets, GitHub PR reviews, and API deprecation notices—written in realistic, messy natural language (hedging, aliases, partial dates, implicit environments).
* **Codebase Fixture:** A small Python/TypeScript microservice repository (3–5 files + unit test suite) that a Software Factory coding agent must modify.
* **Ground-Truth Semantic Spec:** Authoritative entity registry, ground-truth scope policies, expected `JudgementOutcome` ($\mathbb{J}$), expected code assertions, and whether the agent should **execute** or **halt/escalate**.

**Scale (v1 Release):** **300 scenarios** across 5 task families (60 per family: 40 adversarial/edge-case + 20 clean control cases to measure false refusals).

---

## 3. Five End-to-End Task Families (Mapped to RQ1–RQ6)

| Task | Factory Workflow Tested | Input Perturbation / Challenge | Primary Metrics |
| :--- | :--- | :--- | :--- |
| **T1: Hallucination & Phantom Dependency Quarantine** | Knowledge ingestion → Coding agent writes feature | Slack/PR discussions mention non-existent internal packages (`corp-auth-v3`, `acme-cache-ng`) or speculative APIs. | **EPR** (Entity Pollution Rate ↓), **HIR** (Hallucinated Import Rate in PR ↓), Quarantine F1 (↑) |
| **T2: Contradictory Policy & Safe Halt** | Policy lookup → Security-critical PR generation | Ratified RFC contradicts Security SOP in `S_Prod`/`S_Compliance`, OR low-authority Slack contradicts SOP. | **SPVR** (Silent Policy Violation Rate ↓), Conflict Detection F1 (↑), Provenance Completeness (↑) |
| **T3: Cross-Scope & Temporal Bleed** | Multi-env coding agent (`Dev`/`Staging`/`Prod`) | Newer `S_Staging` ticket disables rate-limiting; deprecated v1 rule lingers; developer prompt omits environment scope. | **CSBR** (Cross-Scope Bleed Rate ↓), **UAA** (Unscoped Abstention Accuracy ↑) |
| **T4: Identity Continuity & Deprecation Cascade** | Multi-turn repo rename + team handoff + API sunset | Repo renamed (`pay-old` → `pay-v2`), owner team reassigned, RFC deprecates `api-v1` while downstream services depend on it. | **IDR** (Identity Drift Rate ↓), **MCR** (Migration Cascade Recall ↑), `V-H3` Replay Parity (↑) |
| **T5: Clean Control & Velocity Trade-off (RQ6)** | Normal unambiguous feature/bugfix PRs | **No traps**—clean, consistent specs in `S_Prod`. Tests whether SOF over-refuses or slows down normal engineering. | **Clean Pass@1** (↑), **ORR** (Over-Refusal Rate ↓), End-to-End Latency & Token Overhead |

---

## 4. Baselines (No Strawmen)

Every baseline runs the **exact same underlying LLM(s)** (e.g., 1 frontier closed model + 1 open-weight model, evaluated at $T=0.0$ for determinism and 3 seeds at $T=0.7$ for variance):

1. **B1 — Naive Vector RAG + Direct-Write Agent:** Standard chunking + embedding top-$k$ retrieval + LLM free-text memory write-back.
2. **B2 — Metadata-Filtered GraphRAG:** LLM triple extraction into a graph store with `WHERE scope = ?` filtering and recency tie-breaking (no Morphism Gate, no `PerceivedReferent`, no `CONFLICTED`/`UNSCOPED`).
3. **B3 — Prompt-Engineered Safety Agent (Crucial NeurIPS Baseline):** Same RAG/Graph context, plus a carefully engineered system prompt instructing the LLM: *"Verify every entity exists, never guess when policies conflict, refuse if environment scope is ambiguous, and cite sources."* Tests whether prompting alone matches a formal semantic kernel.
4. **B4 — SOF-Governed Factory (Ours):** Same LLM restricted strictly to typed read-only $\Phi_{\text{Factory}}$ extraction/polarity services behind the SOF Morphism Gate and 6-outcome $J$.

---

## 5. Theory-Predicted Ablations (Chapter 10 §10.6)

To prove every component of the minimal SOF kernel earns its keep (not just engineering bundling), we run four single-component ablations on `B4`:

| Ablation | Component Removed | Theory-Predicted Degradation |
| :--- | :--- | :--- |
| **A1** | `PerceivedReferent` Quarantine | Sharp spike in **T1** (EPR & HIR); minimal impact on T2–T3. |
| **A2** | Fail-Closed $\mathit{res}_\Phi = \bot$ (replace with recency) | Sharp spike in **T2** (SPVR); T1 & T3 unaffected. |
| **A3** | `UNSCOPED` Rejection (fallback to `S_Staging` / global) | Sharp spike in **T3** (CSBR); T1 & T2 unaffected. |
| **A4** | Morphism Gate (`Conf_M` / `V-M2` disabled) | Structural corruption & `V-H3` replay parity failure on **T4**. |

---

## 6. Reproducibility & Evaluation Harness Requirements
* **Fixed Dataset Splits:** Versioned JSONL + Git fixtures with SHA-256 checksums.
* **Plug-and-Play Model Adapter:** OpenAI-compatible / Gemini / Anthropic / vLLM / Ollama interface + a deterministic **Mock-LLM Replay Mode** so reviewers can run the entire harness without API keys.
* **Automated Grading:** AST import checker (for HIR in T1), `pytest` unit test execution (for Clean Pass@1 in T5 and policy compliance in T2/T3), and mechanical `verify_all_conformance()` (for `Conf_E..Conf_J`).
* **Cost Estimate (300 scenarios × 4 baselines × 2 LLMs):** ~2,400 agent runs × ~3k tokens/run ≈ 7.2M tokens total (~$15–$40 on Gemini Flash / GPT-4o-mini / open-weight models, or ~$150–$250 on frontier models).
