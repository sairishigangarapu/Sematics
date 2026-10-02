# SOF — Formal / Engineering Boundary

## What is mathematics (the theory itself)

- Primitive objects: Entity, Binding. Primitive concepts: Ontological Identity, Morphism, Scope, Interpretation.
- The identity triple (OI / SID / PID) with strict invariant (Axioms 2–3, 6).
- Binding structure: Type → Signature → Realization → Instance; participation vs reference; properties; state; lifetime; history.
- The consequence pipeline \(O_t → B_t → C → M_t → O_{t+1}\), with the *ProposedTransition* gate.
- The state space Ω, BaseValid/Valid.
- Scope machinery: evaluation domain (not a filter), kinds, \(Ex_S\), projections.
- Morphism theory: preservation clauses, composition, identity, isomorphism, scoped and emergence-preserving morphisms (the latter parameterized by EC).
- Interpretation structure κ / U_Φ / i_Φ / F_Φ / Rel_Φ and §§5.3–5.4 outcome and derivation system.
- Nine Axioms, the Definition/Lemma/Theorem/Proposition spine, and the 16-case stress-test coverage.

## What is engineering (explicitly labeled in the manuscript)

| Type | Items |
|---|---|
| Engineering Realization | Relational/event-log hybrid storage; dual-write state+history; scope & scope_membership tables; PerceivedInteraction table; consequence-rule engine; interpretation as a service |
| Implementation Option | Cardinality enforcement level (DB CHECK vs rule engine); snapshot frequency; single vs distinct scope-kind storage |
| Open Question | Interpretation service design detail; rule language detail; conflict policies; property-value typing |
| Not mathematics | Storage engines, indexes, event logs, UUIDs — representations of SOF, never components of SOF (README design principle 6) |

## The two-schema rule

- Ontology Schema \(\mathcal{S}\!\!\!\!\scriptscriptstyle{\mathcal C}\) (renamed 3.13) — proposed extension, type-specification level;
- Storage schema — engineering artifact.
No theorem of SOF depends on the latter. The strongest anti-violation rule (3.23, item 10) is preserved at all times.

## Governance rules that govern both passes

1. Never turn an implementation choice into a mathematical requirement (Ch 0; enforced in 3.16, 3.19, 3.23).
2. Prefer deletion/consolidation over new abstraction (Audit doc §0).
3. Every substantive patch states the defect and pins the smallest surface area (Audit doc §14).
4. Notation: one symbol, one meaning; the Master Notation Table is the arbitrator (Final_Output/1).
