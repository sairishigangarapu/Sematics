# SOF — Master List of Definitions, Axioms, Lemmas, Theorems

Numbering reflects the *canonical* document (post-Pass-2 repairs). Entries marked ⚠ were renumbered/redefined in the Pass-2 audit; the original numbering is given in the Change Log. "PE" = Proposed Extension (not established).

## Chapter 1 — Foundations (Defs 1.1–1.33)

| # | Concept | Status |
|---|---|---|
| 1.1 | Entity | Def |
| 1.2 | Binding | Def |
| 1.3 | Ontological Identity | Def |
| 1.4 | Morphism (primitive concept) | Def |
| 1.5 | Scope | Def |
| 1.6 | Interpretation | Def |
| 1.6.1 | Ontology State | Def (derived concept) |
| 1.7 | Semantic Identity | Def |
| 1.8 | Perceived Identity | Def |
| 1.9 | Ontology \(O=(E,B)\) ⚠ renumbered from duplicate "1.9" | Def |
| 1.10 | Ontology Transition | Def |
| 1.11 | Participant Set | Def |
| 1.12 | Binding Topology | Def |
| 1.13 | Composition (substructure sense) | Def |
| 1.14 | Structural Constraint | Def |
| 1.15 | Role ⚠ renumbered from missing slot | Def |
| 1.16 | Binding Properties | Def |
| 1.17 | Binding Realization | Def |
| 1.18 | Binding State | Def |
| 1.19 | Binding Temporal Interval \(\Delta_B(b,S)\) ⚠ two-arg form | Def |
| 1.20 | Binding Validity \(V_B\) | Def |
| 1.21 | Binding History \(BH\) | Def |
| 1.22 | Temporal Interval | Def |
| 1.23 | Event (= recorded trace of a Morphism; Pass-2 clarified vs 3.3) ⚠ | Def |
| 1.24 | Process (ordered sequence of Morphisms) | Def |
| 1.25 | History (sequence of states) | Def |
| 1.26 | Binding Consequence (function \(C\)) ⚠ canonical form | Def |
| 1.27 | Morphism Structure (src/tgt/composition) | Def |
| 1.28 | Emergence structure (Emergence / EC / Org Struct / Constituent / Org Binding) | Def (EC conditions open) |
| 1.29 | Semantic Influence | Def |
| 1.30 | Binding Type ⚠ renumbered (was colliding with Entity classification) | Def |
| 1.31 | Binding Signature ⚠ renumbered | Def |
| 1.32 | Typed Binding ⚠ renumbered | Def |
| 1.33 | Binding Instance ⚠ renumbered | Def |
| 1.34 | Primitive Entity ⚠ renumbered from old 1.30 dup | Def |
| 1.35 | Emergent Entity ⚠ | Def |
| 1.36 | Composite Entity ⚠ | Def |
| 1.37 | Collective Entity ⚠ | Def |

### Chapter 1 Axioms
Axiom 1 (Existence of the Ontology), 2 (OI Preservation), 3 (Non-Equivalence), 4 (Binding Dependency), 5 (Scoped Referential Validity), 6 (Scope Invariance), 7 (Ontological Preservation), 8 (Emergence Criterion), 9 (Acyclic Emergence).

### Chapter 1 Lemmas/Theorems
Lemmas 1.1–1.6; Theorems 1.1 (⚠ Participle-Cascade Invalidation — repaired in Pass 2), 1.2–1.12; Corollaries 1.12.1–1.12.3 (1.12.2 ⚠ repaired in Pass 2).

## Chapter 2 — Binding Mathematics (Defs 2.2–2.12)

Defs 2.2.1–2.2.17 (Participants/Roles family), 2.3–2.9 (Signature, Realization 2.4.1–2.4.4, Type, Properties, State 2.7.1–2.7.2, Lifetime 2.8.1–2.8.2, Consequences), 2.11.1–2.11.16 (Binding Functions incl. Source-State Constraint), 2.12.1–2.12.11 (Composition family incl. Anti-Circularity).

Results: invariants throughout; no numbered theorems in Ch 2 (composition laws stated as given structures later re-established as Theorems 4.4–4.5).

## Chapter 3 — Ontology Mathematics

| # | Type | Statement (short) |
|---|---|---|
| 3.1.2 | Def | \(\Omega\), BaseValid |
| 3.1.4 | Def | \(𝕄_Ω\), state-reachability |
| 3.2 | Def | Base-validity lemmas L3.2.1; intrinsic vs derived |
| 3.3 | Def | Primitive vs derived state changes; L3.3.1, L3.3.2 |
| 3.4.2 | Def ⚠ | Scope structure \((D_S,T_S,Kind_S,Mode_S)\) — PE |
| 3.4.3 | Obs | Scope kinds |
| 3.4.4 | Def | \(Ex_S\); core fix (domain ≠ existence) |
| L3.4.1 | Lemma | Projection preserves participation |
| L3.4.2 | Lemma | Existence ⟹ accessibility |
| L3.4.3 | Lemma | D ⊇ E (domain ⊇ existential projections) |
| 3.5.2 | Def | Single-scoped Entity (revised, non-∃!S) |
| 3.6 | Lem | Reference/participation independence + cross-scope |
| 3.7.2 | Def ⚠ | PerceivedReferent (Pass-2 formalizes via label-level \(Ex^{(Φ)}\), Ch 5) |
| 3.9 | Thm 3.9.1 | Historical Binding Influence ⟸ \(Rel_Φ\) (via 5.2) |
| 3.10 | Def ⚠ | Semantic Influence \(i_Φ\), aggregation via \(F_Φ/⊕_Φ\) (PE) |
| 3.11.2–3.11.4 | Def | ProposedTransition; the non-circular elevation |
| 3.11.5–3.11.6 | Obs | Chains; conflicts (open) |
| 3.12 | Def ⚠ | Constraint taxonomy; \(Valid(O_t)\) (Pass-2 repair of the scope clause) |
| 3.13 | PE | Ontology Schema 𝒮ℭ (renamed in Pass 2 — collision with 𝒮) |
| 3.14 | PE | Entity Properties \(\pi_E,\pi_{E,S}\) |
| 3.15 | Thm 3.15.1 ⚠ | Pipeline (re-anchored after \(SID=IS\) repair) |
| 3.20 | Props 3.1–3.10 | (see section) |
| 3.21 | Cases 1–18 | Case 2's `∃!S` wording repaired in Pass 2 ⚠ |

## Chapter 4 — Morphisms

| # | Type | Statement (short) |
|---|---|---|
| 4.1–4.2 | Defs | State Morphism; src/tgt |
| L4.1, L4.2 | Lemmas | Proposal≠Morphism; target validity |
| T4.1, T4.2 | Thms | No identity modification; invalid proposals die |
| 4.2 | Def | Preservation clauses \(Δ_I,Δ_B,Δ_C,Δ_S\) |
| T4.3 | Thm | Valid transition ⟺ Preserving State Morphism |
| T4.4, T4.5 | Thms | Assoc/identity laws; non-commutativity |
| 4.5, 4.6 | Defs | Isomorphism; isomorphic states |
| T4.6 | Thm | Isomorphisms preserve content; no identity introduction |
| 4.7 | Def | Scoped Morphism |
| 4.8 (PE) | Def | Scope-preserving |
| L4.7, L4.8 | Lemmas | Reflexivity; composition of scope preservation |
| T4.9 | Thm | Pure semantic change is not a Morphism |
| 4.9–4.11 | Defs | Emergence basis; emergence-preserving (param. by EC); boundary/convergence lemmas |
| T4.10 | Thm | Emergent termination is state-level; Cor 4.10.1/4.10.2 |
| P4.1–P4.10 | Props | Empty state ∈ Ω (⚠ repair); singleton; minimal binding; composition closure; no OI-duplication; reference-to-absent; scoped composition; Ship-of-Theseus; teleport; time travel |

## Chapter 5 — Semantic Reasoning and Judgement

| # | Type | Statement (short) |
|---|---|---|
| 5.1 | Def | Evaluation context \(\kappa\) |
| 5.2–5.5 | Defs | \(U_Φ\), \(Rel_Φ\), \(i_Φ\), \(F_Φ\) |
| T5.1 | Thm | Canonical composition Φ_t; SID=IS ⚠ |
| T5.2 | Thm | No self-reference (circularity closed) |
| T5.3 | Thm | Identity invariance under Φ |
| 5.6–5.9 | Defs | Atoms; \(Sel_Φ\); \(Pol_Φ/Adm_Φ\); sup/cnt |
| 5.10–5.13 | Defs | Judgement \(J\); \(\mathbb{J}\); outcome semantics; \(Prov\) |
| T5.4 | Thm | Mutual exclusivity of outcomes |
| T5.5 | Thm | UNKNOWN is not falsehood |
| T5.6–5.7 | Thms | Verdict non-mutativity; poison propagation |
| 5.14–5.15 | Defs | Atom assessment; inference rules |
| L5.7 | Lemma | Poison propagation (formal) |
| T5.7, T5.8 | Thms | Boolean soundness; derivation decoupling |
| P5.1–P5.7 | Props | Totality; historical influence closed form; conflicting evidence; INSUFFICIENT/UNKNOWN/FALSE boundary; PerceivedReferent formal; empty-ontology judgement; transparency |

## Chapter 6 — Meta-Theoretical Consolidation and Boundary

| # | Type | Statement (short) |
|---|---|---|
| 6.1 | Meta | Meta-position; four statement classes (metadefinition / metaobservation / metatheorem / boundary declaration) |
| 6.2 | Metastructure | Ten-tier dependency table + graph; stratification, top-placement of judgement, source-state cut (Metaobservations 6.2.1–6.2.3) |
| T6.1 | Metatheorem | Primitive closure (ontological-object sense) |
| T6.2 | Metatheorem | Grounded irreducibility — declared parameters are the only irreducible residue |
| 6.4.x | Metadefs | Four closure notions with statuses |
| T6.3 | Metatheorem | Determination ladder: Determined ⇒ Decidable ⇒ Derivable (= Evaluable in SOF) ⇒ Representable; Decidable ⇏ Determined (counterexample) |
| 6.6.1 | Metadef | Indistinguishability class \([\kappa]\); Determined |
| 6.7 | Table | Underdetermination situations mapped to existing outcomes (no new uncertainty theory) |
| 6.8 | Taxonomy | Seven contradiction kinds; non-promotion rules; T6.4 layer separation |
| T6.4 | Metatheorem | Evidence/interpretive conflicts never induce state change (via T5.6/T5.8/Thm 1.8) |
| T6.5 | Metatheorem | Strongest soundness claim: verdict-relativity to admissible evidence + fixed Φ |
| 6.17 | Boundary | Four completeness notions: two achieved, one fragment-relative, two declined |
| 6.18 | Registry | Invariants I-1..I-20 with status and protective role |
| 6.19 | Taxonomy | Failure modes: admission failures vs honest-verdict failures; identity not a failure layer |
| 6.22 | Inventory | Full formal status of Chs 0–5 |
| 6.23 | Open | 16 open problems classified (not-defined / not-implemented / impossible-now / outside) |
| 6.24 | Summary | 10-question summary; Can/Cannot table; Known Boundaries |
| 6.25 | Self-audit | Requirements/anti-bloat checks; 26-case adversarial check (0 new exceptions) |
