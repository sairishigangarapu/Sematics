> **AUDIT STATUS (Pass 2).** This file is a pre-audit consolidation snapshot of the Chapter 3 section files. The section files (`3.0_Introduction.md` … `3.26_Chapter_4_Dependency_Map.md`) are **canonical** and carry the Pass-2 adversarial-audit repairs (empty-state crack, `i_Φ`/`Kind_S`/`Mode_S`/`𝔖`/`Λ` renames, `Valid(O_{t,S})` two-level definition, perceived-referent type repair, `SID=IS` resolution, `Ex_S` base-value separation). Where this snapshot and a section file disagree, the section file governs.

# Chapter 3 — Ontology Mathematics

## Introduction

The purpose of Chapter 3 is to develop the mathematical structure of the Ontology as a whole, extending the binding-level mathematics of Chapter 2 to the level of the complete ontological state. This transition is non-trivial: it requires formalizing how individual Bindings, Entities, Scopes, and temporal context combine into a coherent state system capable of representing complex relational, historical, scoped, and semantic structures.

The ultimate objective — framed by the engineering investigation — is to establish a mathematically rigorous foundation for a computational system capable of representing ontological state, evaluating under Scope, preserving history, computing semantic consequences, and ultimately supporting explainable Judgements. Chapter 3 provides the mathematical substrate for that system. It does not solve the Judgement problem, which requires Chapter 5; nor does it define the Reasoning system. But it ensures that when those later chapters are written, they have a formally consistent state model to work with.

The engineering investigation identified twelve critical gaps between the formal mathematics and the computational requirements. This chapter addresses those gaps that fall within its scope, flags those that require later chapters, and explicitly labels engineering interpretations as distinct from mathematical formalizations.

---

## 3.1 Inherited Formal Foundation

This section establishes the mathematical vocabulary inherited from Chapters 1 and 2. No concept listed here is redefined; all are referenced for dependency tracking.

### 3.1.1 Primitive Objects

**Entity** — A primitive ontological object possessing independent ontological existence. `e ∈ E`. Possesses exactly one Ontological Identity `I(e) ∈ I`. The identity function `I: E → I` is injective: `I(e₁) = I(e₂) ⟺ e₁ = e₂`. An Entity may participate in zero or more Bindings.

**Binding** — A primitive ontological object representing a typed ontological association, interaction, action, dependency, or process involving one or more participating Entities. `b ∈ B`. A Binding does not possess Ontological Identity.

### 3.1.2 Identity System

**Ontological Identity** — The identity belonging intrinsically to an Entity. Invariant across Scope, Interpretation, and state transitions. `I: E → I`.

**Semantic Identity** — The identity assigned to an Entity by an Interpretation within a Scope. Derived. `SID(e, S, Φ) = Φ(e, S)`. May vary with Scope and Interpretation without affecting `I(e)`.

**Perceived Identity** — A Semantic Identity assigned through an observer-specific Interpretation. Derived. `PID(e, S, Φ_obs)`.

### 3.1.3 Binding Structure

**Binding Signature** — `σ: B → Σ`. The formal structural specification associated with a Binding. Determines permitted Roles, Role Cardinalities, permitted Binding Properties, and structural validity constraints. Every Binding realizes exactly one Signature.

**Participant Set** — `Part: B → P(E)`. The set of distinct Entities participating in a Binding. Derived: `Part(b) = ∪_{r∈Roles(σ(b))} α_b(r)`. Always non-empty: `|Part(b)| ≥ 1`.

**Role-to-Entity Assignment** — `α_b: Roles(σ(b)) → P(E)`. Maps each Role to the set of Entities occupying it. Derived from `Part(b)`.

**Entity-to-Role Assignment** — `ρ_b: Part(b) → P(Roles(σ(b)))`. Maps each participating Entity to the set of Roles it occupies. Derived from `α_b`.

**Binding Properties** — `π_b: K_b → V`. The semantic values associated with a Binding. Belong to the Binding; do not automatically become Entity Properties.

**Binding Validity** — `V_B: B × S × T → {0, 1}`. Determines whether a Binding is valid at a given Scope and temporal position.

**Binding State** — `Q_B: B × S × T → Q`. The mutable semantic state of a Binding (Active, Terminated, etc.) at a given Scope and temporal position.

**Binding Lifetime** — `Δ_B: B × S → I_T`. The temporal interval during which a Binding may be valid within a Scope.

**Binding History** — `BH: E × S → Seq(B)`. The ordered sequence of Bindings in which an Entity has participated within a Scope. Contains both active and terminated Bindings.

### 3.1.4 State and Transition

**Ontology** — `O = (E, B)`. The ordered pair representing the domain of ontological objects considered by the model.

**Ontology State** — `O_t = (E_t, B_t)`. A particular configuration of the Ontology at a temporal position `t`, where `E_t ⊆ E` and `B_t ⊆ B`.

**Morphism** — `M_t: O_t → O_{t+1}`. A valid transformation between Ontology States. Preserves Ontological Identity of surviving Entities.

**Binding Consequence** — `C: P(B) × O × S × T → P(M)`. The set of valid Morphisms induced by a set of Bindings within an Ontology State, Scope, and temporal position.

### 3.1.5 Scope

**Scope** — `S ∈ S`. A domain within which the existence, validity, reference, and semantic interpretation of Entities and Bindings are evaluated. Primitive concept.

**Scope-Relative Existence** — `Exists(e, S)`. Entity `e` exists within Scope `S`.

**Scope Projection** — `O_{t,S} = (E_{t,S}, B_{t,S})`. The restriction of an Ontology State to a Scope, where `E_{t,S} ⊆ E_t` and `B_{t,S} ⊆ B_t`.

### 3.1.6 Reference

**References** — `References ⊆ B × E`. The reference relation between Bindings and Entities. Distinct from Participation: `Part(b) ≠ Ref(b)` in general.

### 3.1.7 Interpretation

**Interpretation** — `Φ: E × S → SI`. The primitive mechanism through which semantic meaning is assigned to Entities within a Scope. Does not modify Ontological Identity. This chapter extends `Φ` to include temporal and historical parameters (Section 3.9).

---

## 3.2 Computational Ontological State

### 3.2.1 The State Space

Let `𝔼` denote the universe of all Entity identifiers and `ℬ` denote the universe of all Binding identifiers. The Ontology `O = (E, B)` is the domain of consideration, with `E ⊆ 𝔼` and `B ⊆ ℬ`.

An **Ontology State** `O_t = (E_t, B_t)` is a configuration of which Entities and Bindings are active at temporal position `t`.

The **Ontology State Space** `Ω` is the set of all base-valid Ontology States:

\[
\boxed{
\Omega = \{ O_t = (E_t, B_t) \mid E_t \subseteq E,\; B_t \subseteq B,\; BaseValid(O_t) \}.
}
\]

The **base-validity** predicate captures the participation constraint:

\[
\boxed{
BaseValid(O_t) \iff \forall b \in B_t:\; Part(b) \subseteq E_t.
}
\]

A state is base-valid when every active Binding has all its participating Entities present in the state. This condition is derived from binding-level validity: `V_B(b, S, t) = 1` requires `Part(b) ⊆ E_t` for the relevant Scope `S`.

**Lemma 3.2.1:** Base-validity implies that no Binding in `B_t` violates the participation constraint. However, `BaseValid(O_t)` does not guarantee that every Entity in `E_t` participates in any Binding, nor that every possible combination of Entities and Bindings consistent with participation constraints is represented.

### 3.2.2 State Validity vs Structural Validity

The following distinctions are essential:

| Concept | Concerns | Governed By |
|---|---|---|
| `BaseValid(O_t)` | Participation: `Part(b) ⊆ E_t` for all `b ∈ B_t` | Ontology State constraints |
| `StructuralValid_σ(b)` | Binding structure: Signature, Roles, Cardinalities, Properties | Binding Signature constraints |
| `V_B(b, S, t)` | Contextual validity: Scope + temporal position | Binding Validity function |
| `Valid(O_t)` | Complete validity: participation + scope + constraints | Ontology-level validity (Section 3.12) |

A Binding may be structurally valid (`StructuralValid_σ(b) = True`) while its containing state is not base-valid, if the Binding's participants are absent from `E_t`. Conversely, a structurally invalid Binding cannot appear in any valid state:

\[
StructuralValid_\sigma(b) = False \implies b \notin B_t
\]

for any base-valid `O_t`.

### 3.2.3 Information Intrinsic vs Derived

The following information is **intrinsic** to a state:

- `E_t` — the set of active Entities
- `B_t` — the set of active Bindings
- The participation structure (`Part(b) ⊆ E_t` for all `b ∈ B_t`)

The following information is **derived** from a state:

- `Part(b)` for any `b ∈ B_t` — computed from role assignments
- `ρ_b(e)` for any `e ∈ Part(b)` — derived from `α_b`
- Whether `b ∈ B_t` is temporally valid — requires `Δ_B(b, S)` and `t`
- Semantic Identity of any `e ∈ E_t` — requires `Φ` and `S`

**Observation 3.2.1:** A state `O_t` answers the question: **"What ontological objects are active at temporal position t?"** It does not answer: **"What do those objects mean?"** — that requires Interpretation.

### 3.2.4 Global, Scoped, and Interpretive State

Three evaluation contexts must be distinguished:

**Global Ontological State** `O_t = (E_t, B_t)` — The complete active configuration of the Ontology at `t`, without Scope restriction.

**Scoped Ontological State** `O_{t,S} = (E_{t,S}, B_{t,S})` — The projection of `O_t` onto Scope `S`. `E_{t,S} ⊆ E_t` and `B_{t,S} ⊆ B_t` are the Entities and Bindings visible within `S` at `t`.

**Interpretive State** `IS(e, S, t)` — The semantic condition of Entity `e` evaluated at Scope `S` and temporal position `t` under Interpretation `Φ`. This is the output of Interpretation, not the state itself.

These three are related but distinct:

\[
O_t \xrightarrow{\text{Scope projection}} O_{t,S} \xrightarrow{\text{Interpretation}} IS(e, S, t).
\]

**Crucially:** `O_{t,S}` does not imply `e ∈ E_{t,S} ⟺ Exists(e, S)`. An Entity may be absent from a Scope-projected state while retaining its Ontological Identity globally.

---

## 3.3 State Transitions and Morphisms

### 3.3.1 Morphism as Valid State Transition

A **Morphism** `M_t: O_t → O_{t+1}` is a valid transformation between Ontology States. From Axiom 7 (Ontological Preservation), every valid Morphism preserves the governing ontological axioms and consistency constraints.

The **fundamental transition** is:

\[
\boxed{
O_t \rightarrow B_t \rightarrow C \rightarrow M_t \rightarrow O_{t+1}.
}
\]

Binding Consequences `C` induce a Morphism `M_t`, which transforms the state. Neither the Binding nor the Consequence directly mutates the state — the Morphism is the sole state-transforming construct.

### 3.3.2 Primitive vs Derived State Changes

The following are **primitive state changes** (operations that directly alter `O_t` through a valid Morphism):

| Change | Effect on `O_t` |
|---|---|
| Entity creation | `E_{t+1} = E_t ∪ {e_new}` |
| Entity termination | `E_{t+1} = E_t \ {e_term}` |
| Binding creation | `B_{t+1} = B_t ∪ {b_new}` |
| Binding termination | `B_{t+1} = B_t \ {b_term}` |

The following are **derived state changes** (changes that arise from the interaction of primitive changes or from Binding Consequences):

| Change | Nature |
|---|---|
| Binding State change | `Q_B(b, S, t)` changes; `b ∈ B_t` remains |
| Property change | `π_b(k)` changes; Binding remains in state |
| Role reassignment | `α_b` changes; Binding remains in state |
| Scope membership change | Entity's Scope membership changes; Entity may move in/out of `E_{t,S}` |

**Lemma 3.3.1:** A Binding State change (e.g., `Active → Terminated`) does not by itself remove the Binding from `B_t`. The Binding remains a member of `B`; whether it participates in `O_{t+1}` depends on whether the Morphism explicitly removes it.

### 3.3.3 Events, Consequences, and Transitions

Three distinct concepts must not be conflated:

**Event** — A recorded occurrence in the history of the Ontology. Events are not part of the mathematical model per se (they are a computational artifact for history reconstruction), but they correspond to Morphisms. If `M_t: O_t → O_{t+1}`, the event recording `M_t` is the computational trace of the transition.

**Consequence** — `c ∈ C(B', O_t, S, t)`. A potential effect induced by one or more Bindings. A Consequence is **proposed** by the Binding system and may or may not produce a valid Morphism depending on constraint satisfaction.

**Transition** — The application of a valid Morphism, producing `O_{t+1}`. A Consequence becomes a Transition only when it satisfies all validity conditions.

The relationship:

\[
\boxed{
\text{Binding} \rightarrow \text{Consequence} \xrightarrow{\text{validity check}} \text{Morphism} \rightarrow \text{State Transition}.
}
\]

Not every Consequence produces a valid Transition. A Consequence that would violate `BaseValid(O_{t+1})` (e.g., by introducing a Binding with participants outside `E_{t+1}`) is discarded by the constraint system.

### 3.3.4 Identity Preservation Across Transitions

From Axiom 2 (Ontological Identity Preservation), for every Entity surviving a Morphism:

\[
\boxed{
e \in E_t \cap E_{t+1} \implies I_{t+1}(e) = I_t(e).
}
\]

**Lemma 3.3.2:** Entity creation introduces a new Entity `e_new` with `I(e_new) ∉ {I(e) | e ∈ E_t}`. Entity termination removes `e_term` from `E_{t+1}` but does not modify or invalidate `I(e_term)`. The identity persists; only its presence in the active Entity set changes.

---

## 3.4 Scope — Formalization

### 3.4.1 The Gap in the Current Model

`S ∈ S` is established as a primitive concept in Chapter 1. Its definition — "a domain within which the existence, validity, reference, and semantic interpretation of Entities and Bindings are evaluated" — is correct but underspecified for computational purposes. The mathematical structure of a Scope is not defined.

### 3.4.2 Proposed Scope Structure

The following structure is proposed as a **mathematical extension** to the primitive Scope concept, justified by the operational requirements of `Exists(e, S)`, `O_{t,S}`, and Scope-relative evaluation.

A **Scope** is characterized by:

\[
\boxed{
S = (D_S,\; T_S,\; \mathit{Kind}_S,\; \mathit{Mode}_S)
}
\]

where:

- **Domain filter** `D_S ⊆ E ∪ B` — the subset of Entities and Bindings visible in this Scope. This is not a partition; multiple Scopes may share elements.

- **Temporal context** `T_S ⊆ T` — the temporal interval(s) relevant to this Scope. For an Objective Scope, `T_S` may be the full temporal range. For a Historical Scope (e.g., `S_{2024}`), `T_S` is restricted to a specific past interval.

- **Scope kind** `Kind_S ∈ {Objective, Observer, Historical, Hypothetical, Domain, Epistemic}` — the nature of the evaluation domain.

- **Membership mode** `Mode_S` — the criterion determining what counts as existence within this Scope. This distinguishes Objective existence from Perceived existence from Represented existence.

**This is a proposed extension.** The primitive definition `S ∈ S` is retained. The structure `(D_S, T_S, Kind_S, Mode_S)` is an engineering interpretation that makes Scope computationally tractable. Whether all four components are necessary, or whether the structure should be simplified, is an open question requiring further mathematical analysis.

### 3.4.3 Scope Kinds

The distinction between Scope kinds is drawn from the observation that different Scopes are constructed differently:

**Objective Scope** `Kind_S = Objective` — A Scope that evaluates ontological existence as it is independently of any observer. `Exists(e, S) = TRUE` means `e` is ontologically present in the domain. An Objective Scope may have `T_S = T` (all time) or a restricted temporal context.

**Observer Scope** `Kind_S = Observer` — A Scope constructed from the perspective of a specific Entity (observer). `Exists(e, S_obs)` means `e` is accessible to or perceivable by the observer. The observer's Bindings and Interpretations determine what is visible.

**Historical Scope** `Kind_S = Historical` — A Scope with `T_S` restricted to a past temporal interval. `S_{2024}` exposes `E_{2024}, B_{2024}`. Historical Scopes are used for state reconstruction and historical Binding queries.

**Hypothetical Scope** `Kind_S = Hypothetical` — A Scope representing a counterfactual or what-if evaluation. Entities and Bindings may be present in `D_S` that do not exist in the actual Ontology. Hypothetical existence does not imply actual existence.

**Domain Scope** `Kind_S = Domain` — A Scope representing a domain-specific partition (e.g., legal jurisdiction, organizational unit, application context). `D_S` contains Entities and Bindings belonging to the domain.

**Epistemic Scope** `Kind_S = Epistemic` — A Scope representing the knowledge or belief state of an Entity or group. `Exists(e, S)` may be true within `S` even when `e` does not objectively exist in the broader Ontology.

**Observation 3.4.1:** These Scope kinds are **parameterizations** of the common Scope structure `(D_S, T_S, Kind_S, Mode_S)`, not fundamentally different ontological categories. The common structure enables uniform treatment in computational operations while the kind parameter enables semantic disambiguation.

### 3.4.4 Scope-Relative Existence

\[
\boxed{
Exists(e, S) \iff e \in D_S.
}
\]

An Entity exists within a Scope if and only if it is in the Scope's domain filter.

**Critical properties:**

\[
Exists(e, S_1) \not\Rightarrow Exists(e, S_2)
\]

for arbitrary Scopes `S_1, S_2`. Existence in one Scope does not imply existence in another.

\[
\neg Exists(e, S) \not\Rightarrow \neg I(e).
\]

Absence from a Scope does not invalidate the Entity's Ontological Identity.

### 3.4.5 Scope Projection of State

\[
\boxed{
O_{t,S} = (E_{t,S},\; B_{t,S})
}
\]

where:

\[
E_{t,S} = \{ e \in E_t \mid e \in D_S \}
\]

\[
B_{t,S} = \{ b \in B_t \mid Part(b) \subseteq E_{t,S} \}.
\]

A Binding is included in `B_{t,S}` only when all its participants are in `E_{t,S}`. This ensures that the participation constraint `Part(b) ⊆ E_{t,S}` is maintained within the Scope projection.

**Lemma 3.4.1 (Scope projection preserves participation):** For any `O_t` and Scope `S`, the Scope-projected state `O_{t,S}` satisfies `BaseValid(O_{t,S})`.

**Proof:** By definition, `B_{t,S}` contains only those Bindings whose entire Participant Set is in `E_{t,S}`. Therefore `∀b ∈ B_{t,S}: Part(b) ⊆ E_{t,S}`, which is precisely `BaseValid(O_{t,S})`. ∎

**Observation 3.4.2:** Scope projection does not create new Entities or Bindings. It filters the existing ones. An Entity absent from `E_{t,S}` is not destroyed; it is merely outside the evaluation domain.

---

## 3.5 Single-Scoped Entities

### 3.5.1 Definition

A **single-scoped Entity** is an Entity whose ontological existence is restricted to exactly one Scope. Formally:

\[
\boxed{
\text{SingleScped}(e) \iff
\exists! S \in S:\; Exists(e, S) = TRUE.
}
\]

"No new Entity class is introduced." An Entity that is single-scoped is still an Entity; the property is a description of its Scope membership pattern, not a modification of its ontological category.

### 3.5.2 Interaction with Global State

For a single-scoped Entity `e` with Scope `S_e`:

- `e ∈ E_t` may or may not hold in the global state — depending on whether `E_t` is filtered to a Scope. In the global (unfiltered) state, `e ∈ E_t` holds if `e` is active.
- `e ∈ E_{t,S}` holds for `S = S_e` and fails for any other Scope `S' ≠ S_e`.

**Lemma 3.5.1:** Single-scoped Entities possess full Ontological Identity globally. `I(e)` is independent of Scope membership. The restriction to a single Scope affects evaluation context, not ontological identity.

**Lemma 3.5.2:** A single-scoped Entity may participate in Bindings only within its Scope. If `b ∈ B` and `e ∈ Part(b)`, then `b ∈ B_{S_e}`. A Binding involving a single-scoped Entity as a participant cannot be evaluated in any other Scope without violating the participation constraint.

### 3.5.3 Example

Let `e = Alice` be a single-scoped Entity existing only in `S = PersonalKnowledge`.

- `Exists(Alice, PersonalKnowledge) = TRUE`
- `Exists(Alice, CorporateDatabase) = FALSE`
- `I(Alice)` is globally valid and unchanged
- Alice may participate in Bindings within `PersonalKnowledge`
- Alice's Semantic Identity under `Φ(Alice, PersonalKnowledge, t)` may differ from what it would be under `Φ(Alice, CorporateDatabase, t)` — but the latter query may be meaningless if Alice is not in scope

---

## 3.6 Reference vs Participation

### 3.6.1 The Distinction

Chapter 1 establishes two distinct relations:

**Participation:** `Part(b) ⊆ E`. The set of Entities that structurally participate in a Binding. Governed by role assignments `α_b`. Required for binding validity.

**Reference:** `References ⊆ B × E`. A Binding may reference an Entity without that Entity participating in the Binding.

\[
\boxed{
References(b, e) \not\Rightarrow e \in Part(b)
}
\]

\[
\boxed{
e \in Part(b) \not\Rightarrow References(b, e)
}
\]

These are independent relations. A Binding may participate with Entity `e` without referencing it, and may reference Entity `x` without participating with it.

### 3.6.2 Reference and Scope

From Axiom 5 (Scoped Referential Validity): An Entity or Binding may validly reference another Entity regardless of whether the referenced Entity exists within the evaluating Scope, provided the referenced Entity exists within at least one valid Scope.

Formally:

\[
References(b, e) \land e \in E \land e \notin E_{t,S} \quad \text{is valid}.
\]

Reference validity is **Scope-independent**: a reference does not become invalid merely because the referenced Entity is outside the evaluating Scope.

**Lemma 3.6.1:** Reference validity is governed by the reference relation itself and the global existence of the referenced Entity, not by Scope membership.

**Lemma 3.6.2:** Participation validity is Scope-dependent. `e ∈ Part(b)` implies `e ∈ E_t` for the state in which `b` is active. Participation within a Scope projection `O_{t,S}` additionally requires `e ∈ E_{t,S}`.

### 3.6.3 Cross-Scope Reference Without Participation

The important case:

- Binding `b` is in Scope `S_1`
- Entity `e₁` participates in `b` (so `e₁ ∈ E_{S_1}`)
- Entity `e₂` is referenced by `b` but does not participate
- `e₂ ∈ E_{S_2}` with `S_2 ≠ S_1`

This is valid under Axiom 5. The reference to `e₂` does not require `e₂ ∈ E_{S_1}`. The cross-Scope reference is recorded without implying cross-Scope participation.

**Lemma 3.6.3:** Cross-Scope reference does not imply cross-Scope participation. The reference relation `References(b, e)` is independent of the participation relation `Part(b)`.

---

## 3.7 Perceived and Non-Existent Referents

### 3.7.1 The Problem

Consider Entity `A` in Scope `S_A` and Entity/label `X` such that:
- `X` does not satisfy `Exists(X, S_A)`
- `X` may have no Ontological Identity in the Ontology
- `A` nevertheless has a perception, belief, or representation of `X`
- `A` interacts with `X` through a Binding

The question: **How can SOF represent this without asserting `X ∈ E`?**

### 3.7.2 The Solution

The key insight is that **the Binding is real; the referent's ontological status is not.**

The Binding `b` through which `A` interacts with `X` is a genuine Binding with real participants. The Binding may have a property or role that identifies the referent as `X`. This property is a **Perceived Identity** assigned through `A`'s Interpretation:

\[
PerceivedReferent(A,\; b,\; label_X,\; S_A)
\]

The perceived label `"the threat"` is a value in the Perceived Identity space, not an Ontological Identity. `X` does not have `I(X) ∈ I`. `X` is not an Entity in `E`.

**Formal characterization:**

Let `A` be an Entity in Scope `S_A`. Let `b` be a Binding with `A ∈ Part(b)`. Let `label_X` be a property value or role identifier within `b` that `A` interprets as referring to `X`. Then:

\[
\boxed{
PerceivedReferent(A,\; b,\; label_X,\; S_A) \iff
\mathit{Ex}^{(\Phi_A)}(label_X,\; S_A) = True \ \land\ X \notin E \ \land\ A \in Part(b).
}
\]

Audit repair note: the earlier draft denoted the perception as `SID(X, S_A, Φ_A)` and `Φ(A, S_A)(label_X)`. Both are type violations — `SID`-and-`Φ` have domain `E × 𝒮` (Entity, Scope), never a non-Entity label. The repaired form evaluates a *label-level* perceived-existence predicate under the perceiver's Interpretation, assigns no Ontological Identity, and is the form Chapter 5 (Proposition 5.5) builds on.

This formulation:
- Does **not** assert `X ∈ E`
- Does **not** assert `X ∈ E_{S_A}`
- Does **not** assign `I(X)`
- Records that `A` holds a perception of `X` through Binding `b`
- Is grounded in the actual participation of `A` in `b`

### 3.7.3 Categories of Non-Existent Referents

| Category | Characterization | Representation |
|---|---|---|
| Perceived referent | Entity `A` perceives `X` through sensory/cognitive Binding | Binding property + Interpretation |
| Hypothesized referent | Entity `A` postulates `X` without perception | Binding property + hypothetical Scope |
| Represented referent | `X` is a symbol/artifact representing something | Binding with representation property |
| Referenced but nonexistent | `A` references `X`; `X` has no ontological existence | Reference relation without participation |

**Observation 3.7.1:** All four categories are handled without introducing `X` as an Entity. They differ in how the perception/belief/reference originates and how it is grounded in actual Bindings.

### 3.7.4 Engineering Note (Labeled)

The engineering investigation proposes a `PerceivedInteraction` table. This is a **valid engineering realization** of the above mathematical characterization. The table stores `(perceiver, binding, label, scope)` records. The mathematical model ensures the table correctly represents perceived referents without conflating them with Entities. The correspondence:

- Perceived referent label ↔ Binding property value
- Perceiving Entity ↔ `A ∈ Part(b)`
- Scope ↔ `S_A`
- No `OntologicalIdentity` for the referent ↔ `X ∉ E`

This is labeled as engineering because the `PerceivedInteraction` structure is not derived from primitive SOF concepts — it is a pragmatic extension for representing a class of phenomena that the mathematics characterizes but does not prescribe a storage mechanism for.

---

## 3.8 Strong and Weak Interactions

### 3.8.1 The Gap

No definition of "interaction strength" exists in the formal SOF model. Introducing it without justification would corrupt the model. This section investigates whether the distinction can be formally grounded.

### 3.8.2 Preliminary Analysis

The term "interaction strength" could refer to several distinct properties:

**Structural dependency:** How many Entities participate in the Binding? An n-ary Binding may be "stronger" (more structurally integrated) than a unary Binding. This is a structural property, not a numerical value.

**Role essentiality:** Does the Binding define an essential property of the Entity? Employment may be more "structurally central" to an Entity's identity than a casual observation. This depends on the Emergence Criterion and the Entity's classification.

**Consequence magnitude:** What does the Binding Consequence induce? A Binding that can trigger Entity termination may be "stronger" than one that only changes a property value. This is a consequence property.

**Semantic influence:** How significantly does the Binding affect the Entity's Semantic Identity? This is an Interpretation-dependent property.

**Temporal persistence:** How long does the Binding remain valid? Long-duration Bindings may be "stronger" than transient ones.

### 3.8.3 Proposed Formalization

**This section is a proposed extension, not an established definition.**

Let `strength(b)` denote the interaction strength of Binding `b`. One candidate formalization is:

\[
\boxed{
\text{strength}(b) \in \{ \text{Strong},\; \text{Weak} \}
}
\]

with the following characterization:

A Binding `b` is **strong** if and only if:

1. Termination of `b` would violate the Emergence Criterion for any Emergent Entity that depends on `b`, OR
2. `b` is required for the structural validity of one or more other Bindings (binding dependency), OR
3. `b` participates in the organizational structure that defines an Emergent Entity.

A Binding is **weak** if it does not satisfy the above criteria.

This characterization grounds strength in structural dependency and Emergence, not in arbitrary classification. It does not introduce a numerical measure.

**Open question:** Whether "strong" and "weak" are the appropriate categories, or whether a more nuanced classification (e.g., Essential, Structural, Transient, Observational) is required.

**Critical constraint:** Interaction strength must not be conflated with database consistency models (ACID vs eventual consistency). "Strong interaction" ≠ "ACID transaction." The concepts are independent.

---

## 3.9 Historical Influence

### 3.9.1 The Core Problem

Chapter 2 defines `BH(e, S)` as the ordered sequence of Bindings in which Entity `e` has participated within Scope `S`. This history persists even after Bindings terminate. Chapter 1 establishes that "termination of a Binding does not necessarily eliminate every Semantic Identity that arose through that Binding" (Lemma 1.3, Theorem 1.7).

The gap: **How does historical Binding information influence present Semantic Identity?**

### 3.9.2 Extended Interpretation Function

The Interpretation function must be extended beyond its current definition `Φ: E × S → SI`. To account for historical influence, Interpretation must be able to observe and use `BH(e, S)`.

Two approaches are considered:

**Approach A (History as Implicit Context):**

\[
\Phi: E \times S \rightarrow SI.
\]

Interpretation operates on the current state `O_{t,S}`, which implicitly encodes historical information through the event history. This approach treats history as a computational trace that Interpretation can traverse, not as a parameter.

**Approach B (History as Explicit Parameter):**

\[
\Phi_H: E \times S \times \mathcal{H} \rightarrow SI
\]

where `H = BH(e, S)` is the Binding History. Interpretation explicitly receives historical context.

**Decision: Approach A is preferred mathematically.** Historical Bindings are part of the state system's history; Interpretation should be capable of accessing that history without requiring it as an explicit parameter. This avoids introducing a new function symbol and keeps the model simpler.

However, for computational clarity, we introduce the **Interpretive State**:

\[
\boxed{
IS(e, S, t) = \Phi(e, S) \text{ evaluated with access to } BH(e, S) \text{ and } O_{≤t, S}.
}
\]

The notation `O_{≤t, S}` denotes the history of Scope-projected states up to and including `t`. Interpretation has read access to this history but does not modify it.

### 3.9.3 When History Influences Present Semantic Identity

**Theorem 3.9.1 (Historical Binding Influence):**

A terminated Binding `b ∈ BH(e, S)` influences the present Semantic Identity of `e` if and only if:

1. `b` is in the Binding History of `e` for Scope `S`, AND
2. The Interpretation function `Φ` is defined such that it evaluates relevant historical Bindings when computing `IS(e, S, t)`.

**Proof:** By definition of `BH(e, S)`, `b ∈ BH(e, S)` means `e ∈ Part(b)` held at some temporal position in the past within Scope `S`. Interpretation, when evaluating `IS(e, S, t)`, may access `BH(e, S)` and consider `b`. If the Interpretation rules assign semantic weight to `b`, then `SID(e, S, Φ)` at `t` depends on `b` even though `b ∉ B_t` (terminated). ∎

**Corollary 3.9.1.1:** If `b` is in `BH(e, S)` but `Φ` does not evaluate historical Bindings, then `b` has no influence on present Semantic Identity. The influence of history depends on the Interpretation function's definition, not on the existence of `BH(e, S)` alone.

**Corollary 3.9.1.2:** Two different Interpretation functions `Φ₁` and `Φ₂` applied to the same `(e, S, t, BH(e, S))` may produce different Semantic Identities. This is valid — Interpretation is not unique.

### 3.9.4 The Key Case

**Case:** Binding `b` was active at `t₁ < t`. `b` terminated before `t₂`. `b ∈ BH(e, S)`. The Semantic Identity of `e` at `t₂` still depends on `b`.

**Formal condition:** If `Φ` is defined to evaluate the Binding History of `e` when computing `IS(e, S, t)`, and if `b` satisfies the criteria for relevance in that Interpretation, then `SID(e, S, Φ)` at `t₂` depends on `b`.

**This is the central construction for "This Judgement depends on a relationship that is no longer active."**

---

## 3.10 Semantic Influence

### 3.10.1 The Gap

Definition 1.29 (1.3_Derived_Definitions.md) defines Semantic Influence as "the semantic effect attributable to Bindings, Binding Consequences, Morphisms, and their resulting Ontology States." The definition is conceptual but lacks a function signature.

### 3.10.2 Proposed Formalization

**This section is a proposed extension.**

Semantic Influence is the effect that Bindings (current or historical) have on Interpretation and Semantic Identity, through the mechanism established in Section 3.9.

Define the **Semantic Influence Function**:

\[
\boxed{
\mathcal{SI}: P(B) \times E \times S \times T \rightarrow \mathcal{P}(SI).
}
\]

where `P(B)` is a set of Bindings (current and/or historical), `SI` is the space of Semantic Influences, and `P(SI)` is the power set of possible influences on Semantic Identity.

For a specific Entity `e` at Scope `S` and temporal position `t`:

\[
\mathcal{SI}(B', e, S, t) \subseteq SI
\]

is the set of semantic influences on `e` attributable to the Bindings in `B'`.

The influence of a Binding `b` on Entity `e` is a component of `IS(e, S, t)`:

\[
\boxed{
IS(e, S, t) = \Phi(e, S) \text{ modified by } \bigcup_{b \in B_e} \mathcal{SI}(\{b\}, e, S, t)
}
\]

where `B_e` is the set of Bindings (current and historical in `BH(e, S)`) relevant to `e`.

**Properties:**

- Semantic Influence does not modify `I(e)` — it modifies only Semantic Identity.
- Semantic Influence may be positive (strengthening a Semantic Identity), negative (weakening it), or neutral.
- Semantic Influence is **Scope-dependent**: the same Binding may have different semantic influence in different Scopes.
- Semantic Influence is **Interpretation-dependent**: different Interpretation functions weight Bindings differently.

**Lemma 3.10.1:** Semantic Influence is a derived construct. It is not a primitive ontological object. It arises from the interaction of Bindings, Interpretation, Scope, and Binding History.

---

## 3.11 Binding Consequences

### 3.11.1 The Gap

The function `C: P(B) × O × S × T → P(M)` is defined in Chapter 2, but the rule system that generates consequences is not formally specified. The function returns a set of Morphisms; the mechanism producing those Morphisms is opaque.

### 3.11.2 Consequence Rules

**This section is a proposed extension.**

A **Consequence Rule** `r` is a specification of the conditions under which a Consequence is triggered and the form of the resulting Morphism. A rule has the structure:

\[
\boxed{
r = ( \text{trigger},\; \text{condition},\; \text{effect} )
}
\]

where:
- **trigger** — the event or state change that activates the rule (e.g., Binding creation, Binding termination, property change)
- **condition** — a predicate over `(O_t, S, t)` that must be satisfied for the rule to fire
- **effect** — the proposed Morphism `m: O_t → O_{t+1}` or the component of a Morphism

The consequence evaluation at `(B', O_t, S, t)` applies all rules whose triggers are satisfied and conditions are met:

\[
C(B', O_t, S, t) = \{ r.\text{effect} \mid r \in R,\; r.\text{trigger} \in B',\; r.\text{condition}(O_t, S, t) = True \}
\]

where `R` is the rule repository.

### 3.11.3 Validity Check on Consequences

A Consequence Rule may propose a Morphism `m: O_t → O_{t+1}` that violates `BaseValid(O_{t+1})` or other constraints. Such a Consequence is **proposed but invalid**:

\[
\boxed{
\text{ValidConsequence}(r, O_t, S, t) \iff
r.\text{condition}(O_t, S, t) = True
\land
BaseValid(\text{apply}(r.\text{effect},\; O_t)).
}
\]

Only valid Consequences may produce actual state transitions.

**Lemma 3.11.1:** A Consequence is not a Transition. A proposed Consequence becomes a Transition only when it passes the validity check. This prevents invalid states from arising through consequence application.

### 3.11.4 Consequence Chains and Conflicts

**Consequence chains:** If `m₁ ∈ C(B', O_t, S, t)` produces `O_{t+1}`, a second set of consequences may be triggered by `O_{t+1}`: `C(B'', O_{t+1}, S, t+1)`. These are evaluated in sequence, not simultaneously.

**Consequence conflicts:** Two consequences `c₁, c₂ ∈ C(B', O_t, S, t)` may propose conflicting changes (e.g., `c₁` creates Entity `e` while `c₂` terminates it). Conflict resolution is a matter for the rule system design. Possible approaches:

- **Priority ordering:** Rules have explicit priorities
- **Last-write-wins:** Applied in temporal order
- **Abort:** Conflicting consequences cause the transition to be rejected
- **Merge:** The exact semantics of the conflict resolution strategy must be specified in the rule system

This is an **open engineering question** — the mathematical model permits consequence conflicts but does not prescribe a resolution strategy.

---

## 3.12 Constraints

### 3.12.1 Constraint Taxonomy

The following constraint categories are distinguished:

**Ontological Constraint** — A condition that must hold for the Ontology to be valid. Derived from the axioms. Example: every Entity has a unique Ontological Identity.

**Structural Constraint** — A condition imposed by a Binding Signature. Governs Roles, Cardinalities, Properties. Example: `|α_b(r)| ∈ Card_σ(r)` for each Role.

**Participation Constraint** — `Part(b) ⊆ E_t` for `b ∈ B_t`. Governs that all participants of active Bindings are present in the state.

**Scope Constraint** — A condition on Scope membership or Scope projection. Example: an Entity may exist in multiple Scopes simultaneously.

**Temporal Constraint** — A condition on the temporal validity of a Binding. `t ∈ Δ_B(b, S)`.

**Reference Constraint** — A condition on the validity of a reference. From Axiom 5: a reference is valid if the referenced Entity exists in at least one Scope.

**Consequence Constraint** — A condition that a proposed Consequence must satisfy to produce a valid Transition.

### 3.12.2 State Validity

The **complete validity predicate** for an Ontology State is:

\[
\boxed{
Valid(O_t) \iff
BaseValid(O_t)
\land
\forall b \in B_t:\; StructuralValid_{\sigma(b)}(b)
\land
\forall b \in B_t:\; \forall S \in Scope(b):\; V_B(b, S, t) = 1.
}
\]

This subsumes `BaseValid(O_t)` and adds structural and binding-level validity conditions.

**Lemma 3.12.1:** `Valid(O_t)` is stronger than `BaseValid(O_t)`. A state satisfying `Valid(O_t)` also satisfies `BaseValid(O_t)`, but not conversely.

---

## 3.13 Schema

### 3.13.1 The Question

Is a general **Ontology Schema** required, beyond the Binding Signature system already established?

### 3.13.2 Binding Signature Is Not a General Schema

A Binding Signature `σ ∈ Σ` specifies the structure of a single Binding Type. It constrains:
- Roles and Cardinalities for one Binding
- Properties for one Binding
- Validity conditions for one Binding

It does **not** constrain:
- How Entity Types relate to each other
- Which Binding Types may coexist in a state
- Cross-Binding structural constraints
- Entity-level organizational constraints

### 3.13.3 Proposed Ontology Schema

**This section is a proposed extension, not an established definition.**

An **Ontology Schema** `𝒮` specifies the structural constraints that apply at the level of the complete Ontology, beyond what individual Binding Signatures specify. A Schema may constrain:

- Which Entity classifications may coexist
- Which Binding Types may reference which others
- Organizational structure constraints (governing Emergence)
- Cross-Binding cardinality constraints
- Scope composition rules

The relationship:

\[
\boxed{
\text{Schema } \mathcal{S} \quad \text{specifies} \quad \text{valid configurations of } O_t.
}
\]

\[
O_t \models \mathcal{S} \iff O_t \text{ satisfies all constraints specified by } \mathcal{S}.
\]

**Notation:** `O_t ⊨ S` (read: "State `O_t` satisfies Schema `S`") is introduced here as a proposed notation. It must not be used until the Schema structure `S` itself is formally defined.

**When is a Schema necessary?** When the Ontology requires constraints that cannot be expressed at the level of individual Binding Signatures. For example:
- "No Entity may simultaneously participate in two conflicting Employment Bindings" (cross-Binding constraint)
- "An Emergent Entity of type Company requires at least one Employee Binding" (organizational constraint)
- "A Department Emergent Entity cannot exist without its parent Company" (hierarchical constraint)

### 3.13.4 Schema vs State

\[
\boxed{
\text{Schema } \neq \text{ State}.
}
\]

The Schema specifies what configurations are permitted. The State is a particular configuration. A Schema is closer to a type specification; a State is an instance.

---

## 3.14 Property Model

### 3.14.1 The Gap

Binding Properties `π_b: K_b → V` are fully defined in Chapter 2. Entity Properties are not defined.

### 3.14.2 Entity Properties as Proposed Extension

**This section is a proposed extension.**

A general Entity Property system may be defined as:

\[
Property_e: K_E \rightarrow V
\]

where `K_E` is the set of Entity Property keys permitted for the Entity's classification.

**Critical constraint:** Entity Properties must not be confused with Binding Properties. The mathematics states explicitly:

\[
\pi_b(k) = v \not\Rightarrow Property(e, k) = v
\]

for `e ∈ Part(b)`. A Binding Property does not automatically transfer to a participating Entity.

**Proposed Entity Property Extension:**

\[
\boxed{
\pi_E(e, k) = v \quad \text{iff Entity } e \text{ possesses Property } k \text{ with value } v.
}
\]

with the constraint that `π_E` is **independent** of any `π_b` unless an explicit consequence rule establishes a transfer relationship.

**Scope-dependent Entity Properties:** An Entity Property may be valid only within a Scope:

\[
\pi_{E,S}(e, k) = v \quad \text{for Scope } S.
\]

This enables property values that vary by evaluation context without modifying the Entity's Ontological Identity.

---

## 3.15 State + History + Scope Unification

### 3.15.1 The Complete Evaluation Pipeline

The complete pipeline for determining the semantic state of an Entity `e` at temporal position `t` within Scope `S` is:

```
INPUT:
  Entity e
  Scope S
  Temporal position t
  Interpretation function Φ

STEP 1 — State Projection:
  O_t = (E_t, B_t)                      [current global state]
  O_{t,S} = (E_{t,S}, B_{t,S})         [Scope-projected state]

STEP 2 — Entity Evaluation:
  e ∈ E_{t,S}  ?                         [scope existence check]
  Exists(e, S) = (e ∈ D_S)              [from Scope definition]

STEP 3 — Binding Collection:
  B_e = { b ∈ B_{t,S} | e ∈ Part(b) }  [active Bindings of e]
  BH(e, S) = history of e in S           [Binding History]

STEP 4 — Historical Binding Collection:
  BH_e = BH(e, S)                        [includes terminated Bindings]

STEP 5 — Semantic Influence Assembly:
  Inf_e = ⋃_{b ∈ B_e ∪ BH_e} i_Φ({b}, e, S, t)
                                            [aggregate semantic influence]

STEP 6 — Interpretation:
  IS(e, S, t) = F_Φ(U_Φ(e, S), Inf_e)
                                            [Interpretive State]

OUTPUT:
  Exists(e, S)                           [scope existence]
  ActiveBindings(e, S, t) = B_e           [current Bindings]
  BindingHistory(e, S) = BH_e             [historical Bindings]
  SemanticIdentity(e, S, Φ) = IS(e, S, t)[interpretive state]
```

**Theorem 3.15.1 (Scope Projection and Semantic Identity):**

For any Entity `e`, Scope `S`, and temporal position `t`:

\[
IS(e, S, t) \text{ depends on } O_{t,S} \text{ and } BH(e, S).
\]

**Proof:** `IS(e, S, t)` is computed from `Φ(e, S)` modified by semantic influences from Bindings in `B_{t,S}` and `BH(e, S)`. By the definitions of `O_{t,S}` and `BH(e, S)`, the computation depends on both structures. ∎

### 3.15.2 Dependency Graph

The following dependency structure governs the complete evaluation:

```
Entity e
   |
   +-- Ontological Identity I(e)  [invariant, global]
   |
   +-- Scope S
   |      |
   |      +-- Exists(e, S)  [e ∈ D_S]
   |      +-- O_{t,S}         [scope-projected state]
   |      +-- B_{t,S}         [visible Bindings]
   |
   +-- Temporal position t
   |      |
   |      +-- O_t              [global state at t]
   |      +-- E_t              [active Entities]
   |      +-- B_t              [active Bindings]
   |
   +-- Interpretation Φ
   |      |
   |      +-- Semantic Identity SID(e, S, Φ)
   |      +-- Semantic Influence from B_{t,S}
   |      +-- Semantic Influence from BH(e, S)
   |      +-- Interpretive State IS(e, S, t)
   |
   +-- Consequences C(B', O_t, S, t)
          |
          +-- Proposed Morphisms
          +-- State Transition O_t → O_{t+1}
```

---

## 3.16 Computational Correspondence

This section maps mathematical constructs to computational representations. Each item is labeled as **FORMALLY REQUIRED** (derived from the mathematics), **ENGINEERING REALIZATION** (implementation approach), or **OPEN QUESTION**.

### 3.16.1 Entity

| Aspect | Mathematical Definition | Computational Representation |
|---|---|---|
| Storage | `e ∈ E` | Entity record with `OntologicalIdentity` column (UUID) |
| Identity | `I: E → I` (injective) | `I(e)` maps to the `OntologicalIdentity` column value |
| Classification | Primitive / Emergent / Composite / Collective | `entity_classification` field |

**FORMALLY REQUIRED:** Entity storage with Ontological Identity.
**ENGINEERING REALIZATION:** Relational table with UUID primary key. Note: the database PK and `I(e)` are separate concepts — they may coincide in value but must be conceptually distinct.

### 3.16.2 Binding

| Aspect | Mathematical Definition | Computational Representation |
|---|---|---|
| Storage | `b ∈ B` | Binding record with internal UUID |
| Signature | `σ: B → Σ` | Foreign key to `binding_signature` table |
| Participants | `Part(b)`, `α_b`, `ρ_b` | `binding_role_assignment` table |
| Properties | `π_b: K_b → V` | `binding_property` table with temporal validity |
| State | `Q_B(b, S, t)` | `binding_temporal` table with `state` field |
| History | `BH(e, S)` | Event log indexed by `(entity_id, scope_id, timestamp)` |

**FORMALLY REQUIRED:** Binding storage, role assignments, properties, temporal validity.
**ENGINEERING REALIZATION:** Hybrid relational + role-assignment table. The role table encodes both `α_b` (Role → Entities) and `ρ_b` (derived from it).
**OPEN QUESTION:** Whether Role Cardinality enforcement is at the database level (CHECK constraints) or application level (rule engine).

### 3.16.3 Scope

| Aspect | Mathematical Definition | Computational Representation |
|---|---|---|
| Storage | `S ∈ S` | Scope record with kind and membership definition |
| Domain filter | `D_S ⊆ E ∪ B` | `scope_membership` table |
| Temporal context | `T_S ⊆ T` | Temporal range on Scope definition |
| Existence check | `Exists(e, S)` | Query: `SELECT FROM scope_membership WHERE entity_id = e AND scope_id = S` |

**FORMALLY REQUIRED:** Scope as evaluation domain with domain filter.
**ENGINEERING REALIZATION:** `scope` table + `scope_membership` table. The proposed Scope structure `(D_S, T_S, Kind_S, Mode_S)` maps to columns.
**OPEN QUESTION:** Whether Scope kinds require distinct storage or a single unified table.

### 3.16.4 State and History

| Aspect | Mathematical Definition | Computational Representation |
|---|---|---|
| Current state | `O_t = (E_t, B_t)` | Materialized in current state tables |
| State transition | `M_t: O_t → O_{t+1}` | State transition record + UPDATE to current state |
| Historical reconstruction | "What was true at t?" | Event log + temporal snapshots |
| Binding History | `BH(e, S)` | Event log indexed by `(entity_id, scope_id)` |

**FORMALLY REQUIRED:** Current state storage, historical state reconstruction, Binding History.
**ENGINEERING REALIZATION:** Dual-write pattern — current state mutable in primary tables; every mutation recorded as event in append-only event log. State snapshots at intervals. Reconstruction: load nearest prior snapshot + replay events.
**OPEN QUESTION:** Snapshot frequency (time-based vs. event-count-based).

### 3.16.5 Interpretation and Semantic Identity

| Aspect | Mathematical Definition | Computational Representation |
|---|---|---|
| Interpretation | `Φ: E × S → SI` | Custom semantic evaluation service |
| Semantic Identity | `SID(e, S, Φ)` | Computed on query, not stored |
| Semantic Influence | `i_Φ(B', e, S, t)` | Rule evaluation over Binding history |
| Interpretive State | `IS(e, S, t)` | Computed result of Interpretation |

**FORMALLY REQUIRED:** Interpretation as a function; Semantic Identity as its output.
**ENGINEERING REALIZATION:** Custom service implementing the Interpretation function. Inputs: Entity, Scope, temporal position, Binding History. Output: Semantic Identity + evidence trace for provenance.
**OPEN QUESTION (Critical):** The internal structure of `Φ` is not formally specified. This is the most significant gap in the model. Chapter 5 must address it before Interpretation can be implemented correctly.

---

## 3.17 Query Semantics

### 3.17.1 Core Query Operations

The following query semantics are derived from the mathematical model:

**Q1 — Entity Lookup by Ontological Identity:**
```
Query: Find Entity e with I(e) = i
Formal: { e ∈ E | I(e) = i }
Implementation: SELECT FROM entity WHERE ontological_identity = i
```

**Q2 — Current Bindings of Entity:**
```
Query: Find all active Bindings involving e in Scope S at t
Formal: { b ∈ B_t | e ∈ Part(b) }
Scope condition: Exists(e, S) = TRUE
Temporal condition: t ∈ Δ_B(b, S)
Implementation: JOIN binding_role_assignment, binding_temporal WHERE entity_id = e AND scope_id = S AND state = 'Active'
```

**Q3 — Binding History:**
```
Query: Find all Bindings (active and terminated) involving e in Scope S
Formal: BH(e, S) = Seq(B)
Implementation: Event log query ordered by timestamp
```

**Q4 — State at Temporal Position:**
```
Query: What was true at t = T?
Formal: O_T = (E_T, B_T)
Implementation: Load nearest state snapshot at or before T; replay events since snapshot
```

**Q5 — Scope Existence:**
```
Query: Does e exist in Scope S?
Formal: Exists(e, S) = (e ∈ D_S)
Implementation: SELECT FROM scope_membership WHERE entity_id = e AND scope_id = S
```

**Q6 — Cross-Scope Reference:**
```
Query: Find Entities referenced by Bindings in Scope S1 that are not in Scope S2
Formal: { e | ∃b ∈ B_{S1}: References(b, e) ∧ e ∉ D_{S2} }
Implementation: JOIN reference, binding, scope_membership with NOT EXISTS
```

**Q7 — Relevant Historical Bindings for Interpretation:**
```
Query: Find historical Bindings of e that may influence current Semantic Identity
Formal: { b ∈ BH(e, S) | relevance_condition(b, e, S, Φ) = True }
Implementation: Event log query with Interpretation-dependent relevance filter
```

---

## 3.18 Toward Judgement

### 3.18.1 The Boundary

Chapter 3 establishes the **computational substrate** for Judgement. It does NOT solve the Judgement problem. The formal boundary is:

**What Chapter 3 provides:**
- Complete ontological state model `O_t`
- Scope projection `O_{t,S}`
- Binding History `BH(e, S)`
- Semantic Influence from historical Bindings
- Interpretive State `IS(e, S, t)`
- Consequence rule framework
- Constraint satisfaction framework
- Evidence substrate (Binding records, historical records, provenance)

**What Chapter 3 does NOT provide:**
- Formal reasoning rules (Chapter 5)
- Judgement derivation function (Chapter 5)
- Evidence weighting (Chapter 5)
- TRUE / FALSE / UNKNOWN derivation (Chapter 5)
- Provenance explanation structure (Chapter 5)

### 3.18.2 Judgement Inputs

A future Judgement engine would receive:

```
JUDGEMENT INPUT:
  entity: I(e)                   [Ontological Identity]
  scope: S                       [evaluation Scope]
  temporal position: t           [when the Judgement is evaluated]
  interpretation: Φ             [which semantic evaluation function]
  state: O_{t,S}                 [relevant scoped state]
  binding history: BH(e, S)       [historical context]
  semantic influences: Inf_e       [from Section 3.10]
  interpretive state: IS(e, S, t) [computed semantic condition]
  constraints: C_e               [applicable constraints]
  evidence: E_e                  [supporting/contradicting Bindings and properties]
```

The Judgement engine must process these inputs according to reasoning rules (Chapter 5) and produce an outcome.

### 3.18.3 The Minimum Judgement Outcomes

At minimum, a Judgement outcome must distinguish:

| Outcome | Formal Characterization |
|---|---|
| `TRUE` | The proposition is supported by the available evidence in `O_{t,S}` under `Φ` |
| `FALSE` | The proposition is contradicted by the available evidence |
| `UNKNOWN` | Insufficient evidence to determine TRUE or FALSE |
| `UNSCOPED` | The proposition requires Scope specification that is absent or conflicting |
| `INSUFFICIENT` | Relevant Bindings exist but do not satisfy the constraint conditions |

**This table is a proposed extension.** Chapter 5 must formalize the complete Judgement outcome system.

---

## 3.19 The Database Engine Question

### 3.19.1 The Big Question

Should SOF lead to a new **storage engine**, or to a **semantic database engine** on top of existing storage?

### 3.19.2 Analysis

A **storage engine** manages how data is physically stored, indexed, and retrieved at the disk/memory level (B-trees, LSM trees, graph storage formats, etc.). A **semantic database engine** provides SOF-aware query semantics, Scope evaluation, temporal reconstruction, consequence reasoning, and Judgement preparation on top of a storage layer.

**Storage layer decision:** Existing engines (PostgreSQL, RocksDB, etc.) are sufficient. There is no demonstrated requirement that forces a custom storage format. The mathematical model does not mandate a specific storage representation.

**Semantic engine decision:** This is where genuine SOF value lies. The semantic engine must:
- Evaluate `Exists(e, S)` correctly
- Reconstruct `O_{t,S}` for arbitrary `t`
- Traverse Bindings by type, role, and participant
- Evaluate `BH(e, S)` and aggregate semantic influences
- Apply consequence rules and constraint checks
- Prepare evidence for the Judgement pipeline

These operations require **custom semantic logic** that no existing database provides natively.

### 3.19.3 Recommendation

**The SOF database engine is a semantic database engine, not a new storage engine.** It sits on top of existing storage (relational, graph, or hybrid) and provides:

- SOF query semantics (Scope-aware, temporal, interpretive)
- Consequence evaluation engine
- Semantic Influence computation
- Evidence aggregation for Judgement
- Provenance tracking

The storage layer handles: Entity records, Binding records, role assignments, property values, temporal validity, event logs, snapshots.

The semantic engine handles: Interpretation, consequence rules, constraint checking, Scope resolution, Binding History aggregation, Judgement preparation.

---

## 3.20 Formal Propositions

### Proposition 3.1 (Scope Projection Preserves Participation)

For any Ontology State `O_t` and Scope `S`:

\[
BaseValid(O_{t,S}).
\]

**Proof:** By definition of `O_{t,S}`, `B_{t,S}` contains only Bindings whose entire Participant Set is in `E_{t,S}`. Therefore `∀b ∈ B_{t,S}: Part(b) ⊆ E_{t,S}`, which is `BaseValid(O_{t,S})`. ∎

### Proposition 3.2 (Single-Scoped Entity Identity)

If `e` is a single-scoped Entity with Scope `S_e`, then `I(e)` is defined globally and is independent of `S_e`.

**Proof:** Ontological Identity is invariant under Scope (Axiom 6). Since `e` exists (has an entry in the Entity set), it possesses `I(e)`. Single-scoped status constrains only `Exists(e, S)`, not `I(e)`. ∎

### Proposition 3.3 (Reference Independence)

For any Binding `b` and Entity `e`:

\[
References(b, e) \not\Rightarrow e \in Part(b).
\]

**Proof:** Directly from the definitions of `References` and `Part` and Axiom 5. Reference validity depends on the referenced Entity existing in at least one Scope, not on its participation in `b`. ∎

### Proposition 3.4 (Termination Does Not Erase History)

For any Entity `e`, Scope `S`, and Binding `b`:

\[
b \in BH(e, S) \quad \text{is independent of} \quad V_B(b, S, t).
\]

**Proof:** `BH(e, S)` records the sequence of Bindings in which `e` has participated. By definition of Binding History (Definition 1.21), termination does not erase historical Binding identity. Whether `b` is currently valid at `t` is a separate property from whether `b` was ever in `e`'s history. ∎

### Proposition 3.5 (Historical Influence Requires Interpretation)

A terminated Binding `b ∈ BH(e, S)` influences the current Semantic Identity of `e` if and only if the Interpretation function `Φ` is defined to evaluate `BH(e, S)`.

**Proof:** By Theorem 3.9.1. The influence condition requires both `b ∈ BH(e, S)` and `Φ` evaluating historical Bindings. If `Φ` does not access `BH(e, S)`, then `b` is in the history but has no effect on `IS(e, S, t)`. ∎

### Proposition 3.6 (Scope Restriction Does Not Create Entity)

For any Entity `e` and Scope `S`:

\[
\neg Exists(e, S) \quad \not\Rightarrow \quad e \notin E.
\]

**Proof:** `E` is the global Entity set. `Exists(e, S)` evaluates membership in `D_S` (the Scope's domain filter). An Entity may be in `E` but outside `D_S`. This does not modify `I(e)`. ∎

### Proposition 3.7 (Different Scopes, Different Semantic Identities)

For the same Entity `e`, different Scopes `S₁ ≠ S₂`, and the same Interpretation `Φ`:

\[
IS(e, S₁, t) \neq IS(e, S₂, t) \quad \text{may hold}.
\]

**Proof:** `IS(e, S, t)` depends on `O_{t,S}` and `BH(e, S)`, both of which are Scope-dependent. Different Scopes may project different `O_{t,S}` and different `BH(e, S)`, leading to different Semantic Influences and thus different Interpretive States. This does not imply `I(e)` changes. ∎

### Proposition 3.8 (Valid Consequence Produces Valid State)

If `c` is a valid Consequence applied to `O_t`, producing `O_{t+1}`, then:

\[
BaseValid(O_{t+1}).
\]

**Proof:** By Lemma 3.11.1, a Consequence is valid only if `BaseValid(apply(c, O_t))`. Since `apply(c, O_t) = O_{t+1}`, `BaseValid(O_{t+1})` follows. ∎

### Proposition 3.9 (Perceived Referent Has No Ontological Identity)

For perceived referent `X` perceived by Entity `A` through Binding `b`:

\[
X \notin E.
\]

**Proof:** By the audit-repaired construction in Section 3.7.2, the perception is grounded in a perceiver-side label evaluation `Ex^{(Φ_A)}(label_X, S_A)` — `SID` is never applied to `X` (a type violation in the pre-audit draft, since `SID`'s domain is `E × 𝒮`). `X` has no `I(X)`. Since `E` is the set of Entities (each possessing `I(e)`), `X ∉ E`. ∎ (Formal restatement: Chapter 5, Proposition 5.5.)

### Proposition 3.10 (Identity Preservation Under Valid Transition)

For any valid Morphism `M_t: O_t → O_{t+1}` and any Entity `e ∈ E_t ∩ E_{t+1}`:

\[
I_{t+1}(e) = I_t(e).
\]

**Proof:** Directly from Axiom 2 (Ontological Identity Preservation) and the definition of valid Morphism. ∎

---

## 3.21 Counterexamples and Edge Cases

### Case 1: Entity Exists Globally But Not in Scope S

**SOF:** `e ∈ E`, `I(e)` valid. `Exists(e, S) = FALSE` iff `e ∉ D_S`.
**Status:** Handled. Proposition 3.6.

### Case 2: Entity in Single Scope

**SOF:** `∃! S: Exists(e, S)`. Global `I(e)` unchanged.
**Status:** Handled. Proposition 3.2, Section 3.5.

### Case 3: Binding References Entity Outside Scope

**SOF:** `References(b, e)`, `e ∉ E_{t,S}`, `e ∈ E`. Valid per Axiom 5.
**Status:** Handled. Proposition 3.3, Section 3.6.

### Case 4: Binding References Something With No Ontological Identity

**SOF:** `X` is a perceived referent. `X ∉ E`, no `I(X)`. Referenced through Binding `b`.
**Status:** Handled. Proposition 3.9, Section 3.7.

### Case 5: Reflexive Binding

**SOF:** `Part(b) = {e}`, `|ρ_b(e)| > 1`. Valid.
**Status:** Handled. Already established in Chapter 2.

### Case 6: Same Signature, Different Instances

**SOF:** `σ(b₁) = σ(b₂)`, `b₁ ≠ b₂`. Distinct Binding Instances.
**Status:** Handled. Already established in Chapter 2.

### Case 7: Binding Terminates But Historically Relevant

**SOF:** `b ∈ BH(e, S)`, `b ∉ B_t`. Historical influence on `IS(e, S, t)`.
**Status:** Handled. Theorem 3.9.1, Proposition 3.5.

### Case 8: Two Historical Bindings Produce Conflicting Semantic Influence

**SOF:** `b₁, b₂ ∈ BH(e, S)`, `SI({b₁}, e, S, t)` contradicts `SI({b₂}, e, S, t)`. Conflict in Interpretation.
**Status:** Handled by Interpretation — different Interpretations may resolve conflicts differently. `Φ₁` and `Φ₂` may assign different Semantic Identities from the same inputs. This is correct behavior, not an inconsistency.

### Case 9: Consequence Attempts Invalid State

**SOF:** Consequence `c` proposes `O_{t+1}` with `BaseValid(O_{t+1}) = FALSE`.
**Status:** Handled. `c` is discarded by the validity check (Lemma 3.11.1). No invalid state results.

### Case 10: Consequence Chain Produces Cycle

**SOF:** Consequences `c₁, c₂, ..., cₙ` applied in sequence, with `cₙ` proposing to return to a prior state.
**Status:** Requires rule system design. The mathematics permits cyclic state sequences through consequence chains, but whether this is valid depends on the rule definitions. An **open question** — the consequence rule system should prevent cycles that violate Emergence or identity constraints.

### Case 11: Scope Changes While Binding Remains Active

**SOF:** Binding `b` is active in `S₁`. Scope membership changes such that `b ∉ B_{S₂}`.
**Status:** Handled. Binding validity is Scope-dependent (`V_B(b, S, t)`). A Binding active in one Scope may be invalid or out of scope in another.

### Case 12: Same Entity, Different Semantic Identities

**SOF:** `SID(e, S₁, Φ) ≠ SID(e, S₂, Φ)`. Same `I(e)`.
**Status:** Handled. Proposition 3.7. This is a core design feature.

### Case 13: Perceived Referent Later Becomes Actual Entity

**SOF:** `X` was perceived by `A` (no `I(X)`). Later, a real Entity `e_X` with `I(e_X)` is created.
**Status:** Handled — the two are distinct. The perception of `X` by `A` remains a perceived referent. `e_X` is a separate Entity with its own Identity. The system does not conflate them.

### Case 14: Entity Terminates But Historical Bindings Remain

**SOF:** `e ∉ E_{t+1}` (terminated). `BH(e, S)` persists in the history.
**Status:** Handled. Proposition 3.4. The history is independent of current existence.

### Case 15: Binding Exists in S1, Participants in Different Scope Memberships

**SOF:** `b ∈ B_{S₁}`. `e₁ ∈ Part(b)` with `Exists(e₁, S₁) = TRUE`. `e₂ ∈ Part(b)` with `Exists(e₂, S₁) = FALSE`.
**Status:** Invalid — participation requires all participants to be in the Scope-projected state (Lemma 3.4.1). This case cannot arise in a base-valid state.

### Case 16: Strong vs Weak Interaction Produces Different Consequences

**SOF:** Binding `b_strong` and `b_weak` with the same participants but different structural roles.
**Status:** Partially handled. The structural difference (strong vs weak) is proposed as a property of binding dependency and Emergence (Section 3.8). Whether different consequences follow depends on the consequence rule system.

### Case 17: Consequence References Non-Existent Entity

**SOF:** Consequence rule `r` proposes creating an Entity not in `E`.
**Status:** Invalid by consequence validity check — the proposed Morphism must produce a state where the new Entity satisfies `I(e_new) ∉ I(E_t)`. If the proposal violates identity constraints, `r` is discarded.

### Case 18: Judgement With Insufficient Information

**SOF:** The evidence substrate exists (`O_{t,S}`, `BH(e, S)`, `IS(e, S, t)`), but the reasoning system cannot derive TRUE or FALSE.
**Status:** Handled at the Judgement level (Chapter 5) by the `UNKNOWN` outcome. Chapter 3 provides the substrate; Chapter 5 determines when the substrate is insufficient.

---

## 3.22 Engineering Traceability Matrix

| SOF Construct | Mathematical Definition | Computational Representation | Query Operation | Storage Requirement | Open Question |
|---|---|---|---|---|---|
| Entity `e` | `e ∈ E` | Entity record + OI | Q1 | Table with OI PK | None |
| Ontological Identity `I(e)` | `I: E → I` injective | OI column value | Q1 | Immutable column | Identity issuance mechanism |
| Binding `b` | `b ∈ B` | Binding record + UUID | Q2, Q3 | Table with UUID PK | None |
| Binding Signature `σ(b)` | `σ: B → Σ` | FK to signature table | Q2 | Signature table | Schema evolution |
| Role Assignment `α_b` | `Roles(σ(b)) → P(E)` | Role assignment table | Q2, Q6 | Role table | Cardinality enforcement level |
| Binding Property `π_b` | `K_b → V` | Property table | Q2 | Property table with temporal | Property value typing |
| Participant Set `Part(b)` | `∪ α_b(r)` | Derived from role table | Q2 | Not independently stored | None |
| Binding State `Q_B(b, S, t)` | `B × S × T → Q` | Temporal table + state field | Q2, Q4 | State column | State transition semantics |
| Binding Lifetime `Δ_B(b, S)` | `B × S → I_T` | Temporal validity range | Q4 | Temporal range column | None |
| Binding History `BH(e, S)` | `E × S → Seq(B)` | Event log | Q3, Q7 | Append-only event log | Snapshot frequency |
| Scope `S` | `S ∈ S` | Scope record | Q5 | Scope table + membership table | Scope structure formalization |
| Scope Membership | `D_S ⊆ E` | Membership table | Q5 | Membership table | Scope kind implementation |
| Reference | `References ⊆ B × E` | Reference table | Q6 | Reference table | Reference validity in cross-scope |
| Interpretation `Φ` | `E × S → SI` | Custom service | Q7 | Not stored (computed) | **Interpretation structure (critical gap)** |
| Semantic Identity | `SID(e, S, Φ)` | Computed value | Q7 | Not stored | **Interpretation structure (critical gap)** |
| Semantic Influence | `i_Φ(B', e, S, t)` | Rule evaluation | Q7 | Rule repository | Rule system definition |
| Binding Consequence `C` | `P(B) × O × S × T → P(M)` | Rule engine | N/A (produces state change) | Rule repository | **Consequence rule system (gap)** |
| Ontology State `O_t` | `(E_t, B_t)` | Current state tables | Q4 | Primary + snapshot storage | Snapshot frequency |
| Scope Projection `O_{t,S}` | `(E_{t,S}, B_{t,S})` | Scoped query result | Q5 | Derived from membership table | None |
| Interpretive State `IS(e, S, t)` | Computed | Interpretation service output | Q7 | Not stored | **Interpretation structure (critical gap)** |
| Emergence Criterion `EC` | `EC(E', B', S) → {T, F}` | Rule evaluation (deferred) | N/A | Rule repository | **Conditions not specified (gap)** |
| Entity Property | Not defined | Proposed extension table | N/A | Property table (extension) | Scope-dependent properties |
| Ontology Schema | Proposed extension | Schema table | N/A | Schema + constraint tables | When is schema necessary |

---

## 3.23 What Chapter 3 Must Not Do

Chapter 3 explicitly does NOT:

1. Define the internal structure of `Φ` — this is the Interpretation problem, reserved for Chapter 5.
2. Specify the Emergence Criterion conditions — this is an open research question.
3. Define the Judgement derivation function — this is the Reasoning problem, reserved for Chapter 5.
4. Introduce a numerical interaction strength — no qualitative foundation exists in the mathematics.
5. Treat the database schema as a mathematical ontology — the schema is an engineering artifact.
6. Confuse participation with reference — this distinction is preserved throughout.
7. Introduce Entity Properties as if already defined — they are labeled as a proposed extension.
8. Collapse Scope into database filtering — Scope is a mathematical evaluation domain.
9. Treat consequence chains as automatically valid — validity checking is explicit.
10. Make the engineering investigation's storage choices into mathematical requirements.

---

## 3.24 Chapter 3 Self-Critique

### 3.24.1 Did Chapter 3 accidentally redefine earlier mathematics?

**No.** All inherited definitions are cited without modification. No axiom or definition from Chapters 1 or 2 was changed. New definitions are explicitly labeled as proposed extensions.

### 3.24.2 Did any engineering assumption become a formal theorem?

**No.** Every engineering correspondence (Section 3.16) is labeled as ENGINEERING REALIZATION or OPEN QUESTION. No theorem depends on an engineering assumption. Proposition 3.1 through 3.10 are derived purely from inherited definitions and newly introduced definitions within Chapter 3.

### 3.24.3 Is Scope actually formalized?

**Partially.** The proposed Scope structure `(D_S, T_S, Kind_S, Mode_S)` is an engineering interpretation. The primitive `S ∈ S` is retained. The formal properties (`Exists(e, S)`, `O_{t,S}`) are fully defined. The internal structure of `S` as a mathematical object (not just a primitive) is not fully derived — this is an open question.

### 3.24.4 Is State actually formalized?

**Yes.** `O_t`, `BaseValid(O_t)`, `Valid(O_t)`, `O_{t,S}`, and the state space `Ω` are fully defined. The distinction between state, space, and projection is maintained.

### 3.24.5 Is historical influence formally represented?

**Yes, with conditions.** Theorem 3.9.1 establishes the formal condition: historical Binding `b` influences present Semantic Identity if and only if `Φ` is defined to evaluate `BH(e, S)`. This is the minimal, mathematically correct formulation.

### 3.24.6 Are Reference and Participation distinct?

**Yes.** Section 3.6 is explicit. Lemma 3.6.1 and 3.6.2 and Proposition 3.3 are derived from the definitions. The distinction is maintained throughout.

### 3.24.7 Are non-existent referents handled without fake Entities?

**Yes.** Perceived referents are handled through the Interpretation mechanism, without creating Entities. Proposition 3.9 formally establishes that perceived referents have no Ontological Identity and are not in `E`.

### 3.24.8 Are strong/weak interactions justified?

**Partially.** Section 3.8 provides a characterization grounded in structural dependency and Emergence, but does not fully resolve the distinction. This is honestly labeled as a proposed extension with an open question.

### 3.24.9 Are consequences distinguished from Morphisms?

**Yes.** Section 3.11.3 explicitly establishes that a Consequence is proposed but not valid until it satisfies `BaseValid(O_{t+1})`. The chain Consequence → validity check → Morphism → Transition is maintained.

### 3.24.10 Is Schema distinguished from Ontology?

**Yes.** Section 3.13 establishes that Binding Signature is not a general Schema, proposes an Ontology Schema as an extension, and maintains the distinction between Schema specification and State instance.

### 3.24.11 Is the database implementation subordinate to the mathematics?

**Yes.** Section 3.19 explicitly states that SOF produces a semantic database engine, not a storage engine. The computational correspondence (Section 3.16) labels every item as FORMALLY REQUIRED, ENGINEERING REALIZATION, or OPEN QUESTION.

### 3.24.12 Is the path to Judgement clear?

**Partially.** Section 3.18 defines the inputs to the Judgement engine and explicitly marks the derivation function as belonging to Chapter 5. The boundary is honest and precise.

### 3.24.13 Are there unresolved contradictions?

**None identified.** The formal propositions are consistent with the inherited definitions and with each other.

### 3.24.14 Are any definitions redundant?

**No.** Each section introduces a distinct concept that is not covered by earlier definitions.

### 3.24.15 Are any definitions missing?

**Yes — three critical ones:**
1. Interpretation structure (`Φ`) — **CRITICAL GAP**
2. Emergence Criterion conditions (`EC`) — open research question
3. Consequence rule system — partially proposed, not formally established

### 3.24.16 Can the resulting model actually be implemented?

**Yes, with caveats.** The model is computable for all constructs where formal definitions exist. The critical caveat is `Φ` — without a formal Interpretation mechanism, the semantic evaluation layer cannot be systematically verified.

### 3.24.17 Can the model answer "what was true at time t?"?

**Yes.** Section 3.3.4 establishes event/state reconstruction. State snapshots + event replay enable temporal reconstruction.

### 3.24.18 Can the model answer "what exists in Scope S?"?

**Yes.** `Exists(e, S)` is formally defined. `O_{t,S}` provides the Scope-projected state.

### 3.24.19 Can the model answer "what historical relationships influence this Entity now?"?

**Yes.** Theorem 3.9.1 establishes the formal condition. `BH(e, S)` and the Interpretation access to history enable this query.

### 3.24.20 Can the model provide the evidence substrate for explainable Judgement?

**Yes.** The complete pipeline from Section 3.15 produces: `Exists(e, S)`, `ActiveBindings(e, S, t)`, `BH(e, S)`, `IS(e, S, t)`, and semantic influences. These constitute the evidence substrate. The Judgement engine (Chapter 5) consumes this substrate to produce explanations.

---

## 3.25 Formal Boundary After Chapter 3

### Formally Established in Chapter 3

1. Ontology State Space: `Ω`, `BaseValid(O_t)`, `Valid(O_t)`
2. Scope projection and participation preservation (Lemma 3.4.1)
3. Scope kinds: Objective, Observer, Historical, Hypothetical, Domain, Epistemic
4. `Exists(e, S)` formalized as membership in Scope domain filter
5. `O_{t,S}` as Scope-projected state
6. Single-scoped Entity characterization
7. Reference/Participation independence with cross-Scope reference
8. Perceived referent representation without Entity creation (Proposition 3.9)
9. Extended Interpretation with historical access
10. Historical Binding Influence theorem (Theorem 3.9.1)
11. Semantic Influence function (proposed)
12. Consequence rule framework with validity checking
13. Complete validity predicate `Valid(O_t)`
14. Ontology Schema as proposed extension
15. Entity Properties as proposed extension
16. Complete evaluation pipeline (Section 3.15)
17. Judgement inputs defined (boundary for Chapter 5)
18. Semantic database engine recommendation (not storage engine)
19. 10 formal propositions proved

### Engineering Specifications

1. Hybrid storage (relational + graph + event log)
2. Dual-write pattern for state + history
3. `scope` + `scope_membership` tables
4. `PerceivedInteraction` as engineering extension
5. Consequence rules as rule-based engine
6. Interpretation as custom semantic evaluation service

### Proposed Extensions (Require Further Analysis)

1. Scope internal structure `(D_S, T_S, Kind_S, Mode_S)` — formalize or simplify
2. Interaction strength characterization — validate against use cases
3. Entity Properties — formalize the extension carefully
4. Ontology Schema — determine when necessary, define structure

### Open Research Questions

1. **CRITICAL: Interpretation structure** — `Φ: E × S → SI` is opaque. Chapter 5 must define how `Φ` computes.
2. **CRITICAL: Emergence Criterion conditions** — `EC(E', B', S)` conditions not specified.
3. **Consequence rule system** — rule language, conflict resolution, chain termination.
4. **Judgement derivation** — Chapter 5.
5. **Reasoning system** — Chapter 5.
6. **Scope structure formalization** — `(D_S, T_S, Kind_S, Mode_S)` as mathematical vs. engineering.
7. **Consequence cycle detection** — when do consequence chains loop?
8. **Interaction strength** — qualitative meaning fully validated?

---

## 3.26 Chapter 4 Dependency Map

Chapter 3 provides Chapter 4 with:

**Assumptions Chapter 4 can use:**

- Complete `O_t` model with `BaseValid` and `Valid` predicates
- Scope structure with projection `O_{t,S}`
- `BH(e, S)` as ordered Binding History
- Semantic Influence function `SI`
- Consequence rule framework with validity checking
- Complete evaluation pipeline for `IS(e, S, t)`
- Judgement input specification

**What Chapter 4 must define itself:**

- Morphisms as structure-preserving maps between Ontology States
- Morphism composition and category-theoretic properties
- Ontology morphisms vs state morphisms
- Isomorphisms between Ontology States
- Emergence-preserving morphisms (requires `EC`)
- Scope-preserving morphisms

**What Chapter 3 explicitly defers to Chapter 5:**

- Interpretation mechanism (`Φ` internal structure)
- Judgement derivation function
- Reasoning rules
- Evidence weighting
- TRUE / FALSE / UNKNOWN derivation
- Explanation / provenance structure

**What Chapter 3 explicitly defers to future chapters:**

- Emergence Criterion formalization
- Entity Property system formalization
- Ontology Schema formalization
- Nested Emergence
- Interaction strength quantitative characterization
