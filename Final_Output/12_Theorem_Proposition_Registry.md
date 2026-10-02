# SOF v1 — Master Theorem / Proposition Registry

Full inventory with chains (content summarized; detailed statements in source files). All proofs adversarially counterexample-tested (Final Output §7/§8 of the audit pass; Ch 8 §8.13 inherits the registry).

## Chapter 1 (Foundations)
| ID | Statement (short) | Depends on |
|---|---|---|
| L1.1 | valid bindings admit reflexive/multi-role participation | AX-4, D-1.11/1.15 |
| L1.2 / T1.4 | identity persistence across transitions | AX-2 |
| L1.3 / T1.7 | semantic persistence beyond binding termination | D-1.21, D-1.7 |
| L1.4 | normatives representable as typed bindings | Principle 3 |
| L1.5 | semantic influence derived, not primitive | D-1.29 |
| L1.6 / T1.6 | existence scope-relative | D-1.5 |
| T1.1 | Participation-Cascade Invalidation (participant loss ⇒ binding invalidation in the evaluated state; semantic persistence is separate) | AX-4, D-1.11 (audit-restated) |
| T1.2 | Belief independence (belief binding ≠ referent's objective existence) | AX-5 |
| T1.3 | scoped referential persistence | AX-5 |
| T1.5 | semantic identity arises from Interpretation within Scope | D-1.6/D-1.7 |
| T1.8 | cross-scope disagreement ≠ inconsistency | D-1.5 |
| T1.9 | interpretation independence (multiple Φ, one I) | D-1.6 |
| T1.10–1.12 (+ Cor 1.12.1–1.12.3) | emergent identity distinct; constituent independence; non-reduction; ontology expansion; persistence = presence ∧ EC (necessary-not-sufficient) | AX-8, D-1.28 |

## Chapter 2 (Binding mathematics)
Structural invariants and the canonical function family (no numbered theorems; laws established for all transitions: associativity, identity, non-commutativity — re-established as T4.4–4.5). Key results: source-state constraint (anti-circularity, 2.11.14); composition ≠ binding-merge; emergence ≠ fusion.

## Chapter 3 (Ontology mathematics)
| ID | Statement |
|---|---|
| L3.2.1, L3.3.1–3.3.2 | state sheet basics (derived info; binding-state ≠ state-membership; identity bookkeeping rules) |
| L3.4.1 / P3.1 | scope projection preserves base-validity |
| L3.4.2 | existence ⇒ accessibility (not conversely) |
| L3.4.3 / P3.6 | D ⊇ E projections; scope absence ≠ nonexistence |
| P3.2 | single-scoped identity global |
| P3.3 / L3.6.x | reference/participation independence cross-scope |
| P3.4 | termination ≠ history erasure |
| P3.5 / T3.9.1 / T3.15.1 | historical influence ⟺ Rel_Φ mechanism; pipeline |
| P3.8 | valid consequence ⇒ base-valid result |
| P3.9 | perceived referent has no OI (audit-repaired form) |
| P3.10 | identity preservation under valid transition |
| L3.11.1–3.11.2 | proposals vs morphisms; elevated subset |
| L3.12.1 | Valid ⊃ BaseValid (scoped form post-repair) |

## Chapter 4 (Morphisms)
| ID | Statement |
|---|---|
| L4.1/L4.2, T4.1/T4.2 | gate discipline; no identity modification; invalid proposals die |
| T4.3 | valid transition ⟺ Preserving State Morphism |
| T4.4/T4.5 | composition laws; non-commutativity |
| T4.6 | isomorphism ⇔ reversible presence change; no OI introduction |
| L4.7/L4.8 | ScopePres reflexivity/composition |
| T4.9 | pure semantic change is not a Morphism |
| T4.10 (+Cor 4.10.1–4.10.2) | emergent termination state-level; constituents persist; shared constituents safe |
| P4.1–P4.10 | boundary battery: empty state ∈ Ω; singleton; minimal binding; composition closure; no shared-OI morphism; reference-to-absent; scoped/global commutation; Theseus decomposition; teleportation; time travel |

## Chapter 5 (Semantics/judgement)
| ID | Statement |
|---|---|
| T5.1 | canonical Φ composition; SID(e,S,t,Φ)=IS |
| T5.2 | κ no self-reference |
| T5.3 | identity invariance under Φ |
| T5.4 | outcome mutual exclusivity |
| T5.5 | UNKNOWN is not falsehood (symmetry) |
| T5.6 | verdict non-mutativity |
| T5.7 (L5.1 in-file) / T5.8 | Boolean soundness; derivation decoupling (no write path) |
| L5.1 | poison dominance |
| P5.1–P5.7 | totality; historical influence closed form; conflicting evidence; INS/UNKNOWN/FALSE boundary; PerceivedReferent; empty-ontology judgement; provenance transparency |

## Chapter 6 (Meta-theory)
| ID | Statement |
|---|---|
| T6.1/T6.2 | primitive closure; grounded irreducibility (declared parameters only) |
| T6.3 | determination ladder; Decidable ⇏ Determined (counterexample) |
| T6.4 | evidence/interpretive conflicts never induce state change |
| T6.5 | strongest soundness claim: verdict-relative to admissible evidence + fixed Φ |
| Metaobs 6.2.1–6.2.3 | stratification; judgement top-placement; source-state cut |

## Chapters 7–10 (demonstration layers — no theorems of the core; verifications only)
Ch 7: none (representation claims). Ch 8: V8.2 (conformance theorem, derived from core theorems). Ch 9: none (obligations). Ch 10: none (empirical program).
