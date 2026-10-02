# SOF — Global Notation Table (Master)

One symbol, one meaning. Entries marked ⚠ are **repaired** in Pass 2 (see the Audit Report and Change Log); the entry gives the canonical repaired form.

| Symbol | Meaning | Ch. / Origin |
|---|---|---|
| \(E\), \(B\) | Entity set / Binding set of the Ontology | 0, 1.1, 1.2 |
| \(𝔼\), \(ℬ\) | Entity / Binding universes (\(E⊆𝔼, B⊆ℬ\)) | 2.10, 3.1 |
| \(e\), \(b\) | Entity / Binding (members) | 0 |
| \(O\) | The Ontology, \(O=(E,B)\) | 0, Def 1.9 |
| \(O_t=(E_t,B_t)\) | Ontology State at position \(t\) | 0, Def 1.6.1 |
| \(O_{t,S}=(E_{t,S},B_{t,S})\) | Scope-projected (existential) state | 0, 3.4.5 |
| \(Ω\) | Ontology state space (base-valid configurations) | 3.1.2 |
| \(\mathrm{BaseValid}(O_t)\) | Participation validity of a state: ∀b∈B_t: Part(b)⊆E_t | 3.1.2 |
| \(\mathrm{Valid}(O_t)\) | Complete validity predicate (participation + structural + constraint) — repaired in Pass 2 (Major, item C-5) | 3.12 |
| \(S\), \(𝒮\) | Scope; set of Scopes (**exclusively** — Schema uses 𝔖 after Pass 2) | 1.5, 3.4 |
| \(D_S\), \(T_S\) | Scope domain filter / temporal context | 3.4.2 |
| \(Kind_S\) | Scope kind ∈ {Objective, Observer, Historical, Hypothetical, Domain, Epistemic} (was \(K_S\); renamed — collision with property keys) | 3.4.2 ⚠ |
| \(Mode_S\) | Scope membership mode (was \(M_S\); renamed — collision with morphism symbols) | 3.4.2 ⚠ |
| \(Ex_S\), \(\mathrm{Exists}(e,S)\) | Scope-specific existence predicate; \(\mathrm{Exists} ⟺ Ex_S(e)\) | 3.4.4 |
| \(I: E→ℐ\) | Ontological Identity function, injective | 1.1, 1.2 |
| \(ℐ\) | Set of Ontological Identities (**exclusively**) | 0 ⚠ |
| \(SID(e,S,t,Φ)\) | Semantic Identity = aggregated interpretation output at \(t\); \(SID=IS\) | 1.7, 3.15, 5.1 ⚠ |
| \(PID(e,S,Φ_{\mathrm{obs}})\) | Perceived Identity | 1.8 |
| \(Φ\) | Interpretation function — canonical; \(𝔍\) is the Ch 1 alias, retired in Pass 2 | 3.1.7 ⚠ |
| \(\kappa(e,S,t)\) | Evaluation context \((O_{t,S}, B_e^{t,S}, BH(e,S), Cons)\) | 5.1 |
| \(U_Φ\), \(F_Φ\) | Base semantic value / aggregation function | 5.1, 3.10 |
| \(i_Φ\) | Semantic Influence function (was overloaded \(\mathcal{SI}\); renamed — collision) | 3.10 ⚠ |
| \(SI\), \(𝒮ℐ\) | Space of Semantic Identities (never the influence space \(𝒮ℐ_{\mathit{inf}}\)) | 1.2 ⚠ |
| \(IS(e,S,t)\) | Interpretive State | 3.2.4, 3.9 |
| \(Rel_Φ(b,e,S,t)\) | Historical relevance predicate (was unnamed `relevance_condition`) | 3.17 ⚠, 5.3 |
| \(σ: B→Σ\) | Binding Signature function; unique per binding | 2.11.2 |
| \(Σ\), \(𝒯\) | Set of Signatures / Binding Types; type-map \(Σ_T: 𝒯→Σ\) (2.5's competing `Σ:𝒯→Σ` retired in Pass 2) | 2.3, 2.5 ⚠ |
| \(α_b, ρ_b\) | Role→Entity assignment; derived Entity→Role assignment | 2.2, 2.11 |
| \(Part(b)\) | Participant set \(= \bigcup_r α_b(r)\); \(|Part(b)|≥1\) | 1.11, 2.11.1 |
| \(Ref(b)\), \(References⊆ B×E\) | Reference relation (distinct from participation) | 0, 1.1 |
| \(Sc(b)⊆𝒮\) | Scopes associated with a binding (set-valued — Pass 2 repairs single-valued 2.10/2.11 forms) | 0 ⚠ |
| \(Card_σ: Roles(σ)→𝒫(ℕ)\) | Role cardinality constraint | 2.11.6 |
| \(ℛ\) | Universe of Roles (never \(ℝ\)) | 1.3 ⚠ |
| \(K_b, K_σ, K_σ^{req}, 𝕂, 𝕍\) | Binding property keys family; key universe; value universe | 2.6, 2.11.7, 2.10 |
| \(\mathfrak{S}\) (𝔖) | Ontology Schema — Proposed Extension (was \(\mathcal{S}\), colliding with the Scope set; renamed Pass 2) | 3.13 ⚠ |
| \(π_b: K_b→𝕍\) | Binding property assignment | 1.16, 2.6 |
| \(\pi_E(e,k)\), \(\pi_{E,S}\) | Entity Property — Proposed Extension only | 3.14 |
| \(Q_B: B×𝒮×𝕋→𝕈\) | Binding State function; \(𝕈\) = Binding State set (∋ Active, Terminated) | 2.11.11 |
| \(Δ_B: B×𝒮→𝕀_T\) | Binding lifetime/temporal validity interval (Pass 2 repairs Ch 1's \(Δ_B(b)\) one-arg form) | 2.11.9 ⚠ |
| \(V_B: B×𝒮×𝕋→\{0,1\}\) | Binding validity | 2.11.10 |
| \(BH: E×𝒮→Seq(B)\) | Binding History (participants only; terminated included) | 1.21, 2.11.12 |
| \(C: 𝒫(B)×𝒪×𝒮×𝕋→𝒫(𝕄)\) | Binding Consequence function (sole form; validates that lineage passed through ProposedTransition in Ch 3.11) — Pass 2 repairs Ch 0's \(C_t\) and 2.9's per-binding signature | 2.11.13 ⚠ |
| \(τ = (O_t, δ, O_{t+1}^{prop})\) | ProposedTransition (not a Morphism) | 3.11.2 |
| \(Proposals(B',O_t,S,t)\), \(ValidProposal\) | Proposal generation / validity elevation | 3.11.3–3.11.4 |
| \(Λ\) | Consequence-rule repository (was `R`, colliding with Roles universe) | 3.11.3 ⚠ |
| \(EC(E',B',S)→\{T,F\}\) | Emergence Criterion — parameterized; conditions open | 1.28, 3.20 |
| \(\mathrm{Basis}(e_E)\) | Emergence basis (constituents, organizational bindings) | 4.5 |
| \(M_t: O_t→O_{t+1}\), \(src\), \(tgt\) | Morphism and its ends — M reserved for morphisms | 1.4, 4.2 |
| \(𝕄\), \(𝕄_Ω\), \(𝕄^{𝒮}_Ω\) | Morphism set; between-Ω-states; State Morphisms (Ch 4) | 2.10, 3.1.4, 4.1 |
| \(\mathrm{id}_O\), \(\circ\) | Identity morphism; composition (sole meaning of \(\circ\); Pass 2 retires 3.10's `∘` overload) | 2.10, 4.3, 4.4 ⚠ |
| \(\mathrm{Iso}\), \(\cong\) | Isomorphism; isomorphic states | 4.5, 4.6 |
| \(\mathrm{Preserving} = Δ_I∧Δ_B∧Δ_C∧Δ_S\) | Preservation clauses (identity, binding validity, constraints, scope semantics) | 4.2 |
| \(\mathrm{ScopePres}_S\), \(\mathrm{EmergPres}^{EC}_{e_E}\) | Scope- / emergence-preserving morphisms | 4.4, 4.5 |
| \(𝒜\), \(Sel_Φ\), \(Pol_Φ\), \(Adm_Φ\) | Atomic propositions; evidence selection; polarity; admissibility | 5.2 |
| \(\mathit{sup}_Φ, \mathit{cnt}_Φ\) | Admissible support / contradiction counts | 5.2 |
| \(\mathbb{J}\), \(J\) | Judgement outcome set \(\{T,F,UNKNOWN,CONFLICTED,INSUFFICIENT,UNSCOPED\}\); judgement function | 5.3 ⚠ |
| \(res_Φ\) | Conflict policy of an Interpretation (∧=⊥ unresolved) | 5.3 |
| \(Prov(\cdot)\) | Provenance trace of a verdict | 5.3 |
| \(Cons(O_t,S)\) | Applicable constraint family (Pass 2 retires 3.18's `C_e` constraints notation) | 5.0 ⚠ |
| \(\mathcal T: 𝕋→Ω\) | Temporal progression function \(O_t=\mathcal T(t)\) (𝒯 = Binding Types — distinct fonts, one meaning each; the double-assignment flagged in Pass 1 is resolved by keeping both but recording the collision risk) | 3.1.6 |
| \(ℋ\) | History (sequence of states) `(Def 1.25)` | 1.19 |
| `𝕁`-related poisons | INSUFFICIENT/CONFLICTED/UNSCOPED propagate through ∧/∨ tables | 5.4 |

---

# Chapter 6 additions (meta-level)

| Symbol | Meaning | Ch. / Origin |
|---|---|---|
| \([\kappa]\) | Indistinguishability class of an evaluation context (compatible admissible completions) | 6.6 |
| Representable / Evaluable / Derivable / Decidable / Determined | Determination-ladder predicates over propositions (meta-level) | 6.6 |
| Definitional / Ontological / Inferential / Representational closure | Four distinct closure notions; only fragment-relative claims made | 6.4 |
| \(I\)-1..I-20 | Invariant identifiers (roman numeral registry, not a function: no collision with \(I:E\to\mathcal I\)) | 6.18 |
| Metadefinition / Metaobservation / Metatheorem / Boundary declaration | Chapter-6 statement classes | 6.1 |

---

# Chapters 7–10 additions (application/verification/implementation/evaluation notation)

| Symbol | Meaning | Ch. / Origin |
|---|---|---|
| CS-1..CS-12 | Case Specification Schema slots (fixed case template; documentation object, not ontological) | 7.2 |
| EC-candidate / ①②③⑥ | Case-table legend: determined / criteria-dependent / declined / parameter-underdetermined | 7.8, 7.12 |
| Conf_E / Conf_B / Conf_S / Conf_O / Conf_H / Conf_M / Conf_Phi / Conf_J | Eight conformance predicates (artifact ↔ frozen core) | 8.2 |
| V-I*, V-S*, V-H*, V-M*, V-Phi*, V-R* | Verification procedure families (identity/scope/history/morphism/semantic/reasoning) | 8.4–8.9 |
| P-1..P-10 | Property-test invariants (instances of the I-registry) | 8.11 |
| BM-1..BM-8 | Benchmark categories | 10.3 |
| RQ1..RQ6 | Research questions (observables pinned) | 10.2 |
| S-1..S-6 | Case-study identifiers | 10.8 |
| SOF v1 / v2 | Frozen core / versioned successor (only via the versioning gate) | 10.12 |

Master table coverage: Chapters 0–10 complete; one symbol, one meaning maintained across the full monograph.
