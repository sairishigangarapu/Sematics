# SOF Master Dependency Map — Chapters 1–10

## The Complete Progression

```
FROZEN CORE
Ch 0 (Notation) ──→ Ch 1 (Foundations: primitives, identity triple, Axioms 1–9)
                        ↓
                    Ch 2 (Binding mathematics: σ, roles, properties, state, lifetime, consequences)
                        ↓
                    Ch 3 (Ontology mathematics: Ω, BaseValid/Valid, Ex_S kinds, proposals/gate)
                        ↓
                    Ch 4 (Morphisms: 𝕄^𝒮_Ω, Preserving Δ_IΔ_BΔ_CΔ_S, iso, scoped/emergence-preserving)
                        ↓
                    Ch 5 (Interpretation κ/U_Φ/i_Φ/F_Φ/Rel_Φ; evidence; 𝕁; calculus; Prov)
                        ↓
                    Ch 6 (Meta-theory: ten-tier stratification, primitive closure, four closures,
                          determination ladder [κ], contradiction taxonomy, invariants I-1..I-20,
                          boundaries 6.9–6.15, non-goals 6.20, inventory 6.22)
                        ↓                      ↓                ↓              ↓
                   Ch 7 (APPLICATION)     Ch 8 (VALIDATION)  Ch 9 (IMPLEMENTATION)  Ch 10 (EVALUATION)
                   CS methodology,         Conf_E/B/S/O/H/M/Φ/J,   gate-engine stack,       benchmarks/baselines,
                   16 formal cases,        suite, counterexamples  semantic engine,         metrics/ablations/
                   comparison, limits      proof inventory         complexity, provenance   case studies, program

DEPENDENCY DIRECTION (strict):
   Ch 7 consumes Chs 1–6 (representation only).
   Ch 8 consumes Chs 1–7 (verification only).
   Ch 9 consumes Chs 1–8 (implementation only).
   Ch 10 consumes Chs 1–9 (evaluation only).
   No reverse edge exists anywhere: no case validates a definition, no test
   modifies a theorem, no benchmark rewrites a boundary, no result re-enters
   the core except through Ch 10.12's versioning process.
```

## Definition-Level Spine (frozen core — the summary graph of Final_Output/2 applies verbatim)

Tier structure: 0 primitives → 1 configuration → 2 binding structure → 3 binding dynamics → 4 scope machinery → 5 state-level dynamics/emergence → 6 morphism theory → 7 semantics → 8 reasoning → 9 judgement → 10 meta (Ch 6) → {7',8',9',10'} demonstration/verification/realization/evaluation layers of Chapters 7–10.

## Cross-Chapter Chains (Chapter 6 §6.7's table extends forward)

```
Ch 7 case ─→ its conformance check (Ch 8) ─→ conformance obligation on Ch 9 components
          ─→ benchmark instance (Ch 10 BM-*) ─→ metric/RQ answer ─→ (any change request) ─→ versioning, not core edit
```

Every reachable path obeys: **representation → verification → realization → evaluation** — never the reverse.
