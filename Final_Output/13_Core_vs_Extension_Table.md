# SOF v1 Core versus Extension Table

Everything is classified into exactly three layers: **FROZEN CORE v1** (established, theorem-loaded, protected), **PROPOSED EXTENSION** (established-as-labeled, theory-loaded but no theorem may consume it), **APPLICATION/IMPLEMENTATION/EVALUATION** (Chs 7–10 constructs and engineering; zero ontological authority).

| Item | Class | Depends on | Consumed by theorems? |
|---|---|---|---|
| Entity, Binding (primitives) | CORE | — | axiomatically |
| Ontological Identity / Scope / Interpretation / Morphism (declared concepts) | CORE | primitives | yes |
| Axioms 1–9 | CORE | — | everything |
| Configuration (O, O_t, Ω, BaseValid, Valid 2-level) | CORE | primitives + Ch 2/3 | yes |
| Binding machinery (σ/Σ/Σ_T/roles/Part/Ref/Card/props/realization/instance) | CORE | config | yes |
| Binding dynamics (Δ_B, V_B, Q_B, BH, Q/Q set, C, Λ, τ/gate) | CORE | binding machinery + state | yes |
| Scope machinery: Ex_S, Exists, projections, six kinds | CORE (kinds/Ex_S) | state | yes |
| Scope structure (D_S, T_S, Kind_S, Mode_S) | **PE** | kinds | no (open 6.23-10) |
| Emergence: classifications 1.34–1.37, Basis, EmergPres | CORE (parameterized) | gate + AX-8/9 | yes (parameterized) |
| EC's internal conditions | **OPEN PARAMETER** (deliberately) | — | — |
| Morphism theory: 𝕄^𝒮_Ω, Preserving, id/∘/≅, Scoped/ScopePres | CORE | state/dynamics | yes |
| ScopePres under the (D_S,...) structure | **PE** | scope structure | no |
| Semantics: κ, U_Φ, F_Φ, i_Φ, Rel_Φ, IS, SID-at-t, PID | CORE-structure + parameters | scope + morphism layers | structure consumed; *bodies* not |
| Φ parameter bodies (7 functions) | **OPEN PARAMETERS** | — | never |
| Reasoning layer (𝒜, Sel/Pol/Adm, sup/cnt, calculus, dominance) | CORE (structure) | semantics | yes |
| res_Φ bodies / evidence weighting | **OPEN PARAMETERS** | — | never |
| Judgement system (𝕁, J, outcome semantics, Prov) | CORE | reasoning | yes |
| Meta-theory (closures, ladder, [κ], taxonomy, I-registry, boundaries, non-goals) | CORE (meta-level) | everything | n/a (about the theory) |
| CS methodology (Ch 7) | APPLICATION | meta + core | no |
| Conformance predicates/procedures/suite (Chs 8) | VERIFICATION | meta + core | no (verify) |
| Engines/architecture/OID-PK (Ch 9) | IMPLEMENTATION | conformance | no (obligations) |
| Benchmarks/baselines/metrics/ablations/studies (Ch 10) | EVALUATION | all | no (measure) |
| Learned interpretation as Φ-implementation | IMPLEMENTATION-OPTION | Φ types | no (must pass V-Φ) |
| PerceivedInteraction table | IMPLEMENTATION-EXTENSION (3.7.4) | — | no |
| Entity Properties π_E | **PE** (3.14) | — | no |
| Ontology Schema 𝔖 | **PE** (3.13) | — | no |
| Interaction strength | DEMOTED/design-reserved (3.8) | — | no |

**Frozen-core integrity statement.** Chapters 7–10 introduce zero items from which a theorem is *consumed*; the arrow direction everywhere is core → demonstration layers. Only the versioning process (10.12) can move an item from PROPOSED EXTENSION into CORE v2 — by explicit, audited re-entry, never silently.

**SOF v1 =** the frozen core + the labeled PE/open-parameter layer; everything else is demonstration.
