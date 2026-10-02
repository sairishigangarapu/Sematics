# SOF v1 — Master Axiom / Invariant Registry

## Axioms (Ch 1, §1.5 — the complete and only axiom set)

| ID | Axiom | Content (abbrev.) |
|---|---|---|
| AX-1 | Existence | the Ontology contains ≥ 1 Entity (empty *states* legal: P4.1) |
| AX-2 | Ontological Identity Preservation | persisting entities keep I; no transition modifies/duplicates/replaces OI |
| AX-3 | Identity Non-Equivalence | distinct entities have distinct OI; injectivity |
| AX-4 | Binding Dependency | every binding structurally depends on a non-empty Participant Set |
| AX-5 | Scoped Referential Validity | cross-scope reference legal iff referenced entity exists in ≥ 1 valid scope |
| AX-6 | Scope Invariance | scope/interpretation changes never change I |
| AX-7 | Ontological Preservation | every Morphism preserves governing axioms/constraints; perceptual changes not necessarily morphisms |
| AX-8 | Emergence Criterion | not every collection gives an Emergent Entity; EC determines qualification; persistence not fully determined by EC alone |
| AX-9 | Acyclic Emergence | no entity participates in its own emergence basis |

No axiom was added by Chapters 2–6 and no axiom is modified by Chapters 7–10 (final integration audit item 1/2: PASSED).

## Invariants (the I-registry, Ch 6 §6.18 — verified through Ch 8's property tests)

**Axiomatically guaranteed:** I-1 (existence), I-2 (identity preservation), I-3 (non-equivalence), I-5 (scoped referential validity), I-6 (scope invariance), I-7 (morphism gate), I-8 (emergence distinctness), I-9 (acyclic emergence).

**Definitionally guaranteed:** I-4 (participant closure), I-10 (participation/reference separation), I-11 (state⊥scope), I-12 (base-state participation), I-13 (source-state cut), I-14 (signature immutability), I-15 (historical persistence).

**Theorematically derived:** I-16 (influence mechanism-boundedness), I-17 (Φ read-only/no self-reference), I-18 (provenance completeness), I-19 (outcome exclusivity/totality), I-20 (judgement non-mutativity).

Chapter 9 maps I-registry items to implementation obligations (OID immutability; gate artifacts; parity checks; read-only interpretation service) — every I-invariant has an enforcement surface at 9.13's conformance constraints.
