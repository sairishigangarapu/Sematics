# SOF v1 — Master Definition Registry (Chs 1–10)

Canonical **post-audit numbering** (as declared in the audit's change log). Chapter 7–10 entries are *application/verification/implementation/evaluation-level* constructs, marked (A)/(V)/(I)/(E) — none is ontological.

## Primitive objects & concepts
| ID | Definition | Where |
|---|---|---|
| D-1.1 Entity · D-1.2 Binding · D-1.3 OI · D-1.4 Morphism · D-1.5 Scope · D-1.6 Interpretation · D-1.6.1 Ontology State | primitives/declaring concepts | Ch 1 |
| D-1.9 Ontology · D-1.10 Ontology Transition · D-1.11 Participant Set · D-1.12 Binding Topology · D-1.13 Composition · D-1.14 Structural Constraint | config-level derived | Ch 1 |

## Derived definitions (Chs 1–5)
| ID | Definition | Where |
|---|---|---|
| D-1.15 Role · D-1.16 Binding Properties · D-1.17 Binding Realization · D-1.18 Binding State · D-1.19 Binding Temporal Interval (2-arg) · D-1.20 Binding Validity · D-1.21 Binding History · D-1.22 Temporal Interval | binding structure | Ch 1 |
| D-1.23 Event (trace-of-morphism) · D-1.24 Process · D-1.25 History · D-1.26 Binding Consequence · D-1.27 Morphism Structure · D-1.28 Emergence cluster (EC parameterized) · D-1.29 Semantic Influence | derived machinery | Ch 1 |
| D-1.30–1.33 Binding Type/Signature/Typed Binding/Instance · D-1.34–1.37 Primitive/Emergent/Composite/Collective Entity | classification | Ch 1 (audit-renumbered) |
| D-2.x | Binding machinery family (2.2.1–2.2.17, 2.3–2.9, 2.11.1–2.11.16, 2.12.1–2.12.11) | Ch 2 |
| D-3.x | State space Ω/BaseValid/Valid (two-level); scope structure (D_S,T_S,Kind_S,Mode_S) **PE**; Ex_S; projections; PerceivedReferent; ProposedTransition/Proposals/ValidProposal; Λ; i_Φ; constraints | Ch 3 |
| D-4.1–4.11 | State Morphism, src/tgt, composition, identity, iso, isomorphic states, Scoped Morphism, ScopePres **PE**, Basis, EmergPres, composition-of-preservation | Ch 4 |
| D-5.1–5.15 | κ; U_Φ; Rel_Φ; i_Φ; F_Φ; atoms 𝒜; Sel/Pol/Adm; sup/cnt; J; 𝕁; outcome semantics; Prov; atom assessment; inference rules | Ch 5 |

## Meta-level (Ch 6 — definitions *about* the theory)
| ID | Definition |
|---|---|
| metadef 6.4.1–6.4.4 | definitional / ontological / inferential / representational closure |
| metadef 6.6.1 | indistinguishability class \([\kappa]\); Determined |
| registry I-1..I-20 | invariant registry (6.18) |
| statement classes | metadefinition / metaobservation / metatheorem / boundary declaration (6.1) |

## Application/Verification/Implementation/Evaluation constructs (non-ontological)
| ID | Definition | Class |
|---|---|---|
| Case Specification Schema (CS-1..CS-12) | fixed 12-slot case template | (A) Ch 7 |
| conformance predicates Conf_E/B/S/O/H/M/Φ/J | conformance to core constraints per layer | (V) Ch 8 |
| test/verification procedures V-I, V-S, V-H, V-M, V-Φ, V-R + suite groups | executable checks | (V) Ch 8 |
| property generators P-1..P-10 | generative invariants (I-registry instances) | (V) Ch 8 |
| computational representations (OID/PK/app-id; gate artifact; engines) | realization obligations | (I) Ch 9 |
| benchmarks BM-1..BM-8; baselines 1–6; metric families; ablations; case studies S-1..S-6; reproducibility bundle | evaluation apparatus | (E) Ch 10 |

**Registry rule:** an ID appearing in two chapters with different content is a defect; none does (audit item A-9 of the final consistency audit).
