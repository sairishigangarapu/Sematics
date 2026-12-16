# SOFKernel — Machine-Checked Lean 4 Formalization

Zero-`sorry`, zero-external-dependency Lean 4 mechanization of the core safety theorems of the **Semantic Ontology Foundation (SOF) v1 Minimal Semantic Kernel**.

## Machine-Checked Theorems

| Module | Theorem | SOF Monograph Anchor |
| :--- | :--- | :--- |
| `SOFKernel.Core` | `emptyState_baseValid` | Audit C-1 (`O_∅ ∈ Ω`) |
| `SOFKernel.Morphism` | `identity_invariance` | Ch 1 Def 1.4 / Ch 4 (`I_{t+1}(e) = I_t(e)`) |
| `SOFKernel.Morphism` | `history_monotonicity` | Prop 3.4 / I-15 (append-only `BH`) |
| `SOFKernel.Morphism` | `perceived_referent_quarantine` | Ch 3 §3.7 / Audit C-7 (unbacked referents never enter `E`) |
| `SOFKernel.Morphism` | `gate_preserves_baseValid` | Ch 4 T4.2 / Ch 8 `Conf_M` (Morphism Gate closure in `Ω`) |
| `SOFKernel.Judgement` | `phi_non_mutative` | Theorem 5.6 (read-only Interpretation `Φ`) |
| `SOFKernel.Judgement` | `judgement_unique` | Theorem 5.4 (exhaustiveness & mutual exclusivity of `𝕁`) |
| `SOFKernel.Judgement` | `unscoped_when_no_scope` | Def 5.11 (`UNSCOPED` semantics) |
| `SOFKernel.Judgement` | `fail_closed_conflict_is_conflicted` | Def 5.12 (`CONFLICTED` under `res_Φ = ⊥`) |
| `SOFKernel.Judgement` | `insufficient_when_only_inadmissible` | Def 5.12 (`INSUFFICIENT` vs. `UNKNOWN`) |

## Build & Verify

```bash
cd formal_lean
lake build
```
