/-!
# SOFKernel.Core — Formalization of SOF Volume I Core Primitives (Chapters 1–3)

Machine-checked Lean 4 definitions of:
- Entities and injective Ontological Identity `OID` (Def 1.1, Def 1.3, Axioms 2–3)
- Typed Bindings with non-empty participant sets (Def 1.2)
- Scopes and scope-relative existence `Ex_S` (Def 1.5, Axiom 6)
- Quarantined `PerceivedReferent` (Ch 3 §3.7, Audit C-7)
- `OntologyState` and `BaseValid` (Ch 3 §3.1, §3.12)
-/

namespace SOFKernel

/-- Immutable Ontological Identity `I(e) ∈ ℐ` (Def 1.3, Axiom 3). -/
structure OID where
  val : Nat
  deriving DecidableEq, Repr

/-- Entity classification (Defs 1.34–1.37). -/
inductive EntityClass where
  | atomic
  | composite
  | emergent
  | abstract
  deriving DecidableEq, Repr

/-- Primitive ontological Entity (Def 1.1) separating OID from mutable App-IDs (Ch 9 §9.2). -/
structure Entity where
  oid : OID
  cls : EntityClass
  appIds : List String
  emergentBasis : List OID
  deriving DecidableEq, Repr

/-- Axiom 3 (Injectivity of Ontological Identity): two entities with equal OIDs are ontologically identical. -/
def identityInjective (entities : List Entity) : Prop :=
  ∀ e₁ ∈ entities, ∀ e₂ ∈ entities, e₁.oid = e₂.oid → e₁ = e₂

/-- Axiom 9 (Non-Self-Basis Emergence): an emergent entity cannot appear in its own basis. -/
def noSelfBasis (e : Entity) : Prop :=
  e.cls = EntityClass.emergent → e.oid ∉ e.emergentBasis

/-- Scope identifier `S ∈ 𝒮` (Def 1.5). -/
abbrev ScopeId := String

/-- Primitive ontological Binding (Def 1.2). Does NOT possess Ontological Identity. -/
structure Binding where
  bindingId : String
  signature : String
  participants : List OID
  scopes : List ScopeId
  validFrom : Nat
  validUntil : Option Nat
  deriving DecidableEq, Repr

/-- Quarantined PerceivedReferent (Ch 3 §3.7, Audit C-7): lives outside `E`. -/
structure PerceivedReferent where
  perceiver : OID
  label : String
  scope : ScopeId
  deriving DecidableEq, Repr

/-- Ontology State `O_t` paired with append-only Binding History `BH` and quarantined referents. -/
structure OntologyState where
  time : Nat
  entities : List Entity
  bindings : List Binding
  history : List Binding
  perceived : List PerceivedReferent
  deriving DecidableEq, Repr

/-- Active entity OID membership `e ∈ E_t`. -/
def hasEntity (st : OntologyState) (oid : OID) : Prop :=
  ∃ e ∈ st.entities, e.oid = oid

/--
`BaseValid(O_t)` (Ch 3 §3.1, §3.12, Ch 8 `Conf_E`/`Conf_B`/`Conf_O`):
1. Ontological Identity injectivity holds on `E_t`.
2. No emergent entity has a self-basis (Axiom 9).
3. Every active binding has `|Part(b)| ≥ 1` and `Part(b) ⊆ E_t` (no ghost participants).
4. Every active binding declares at least one Scope.
-/
def BaseValid (st : OntologyState) : Prop :=
  identityInjective st.entities ∧
  (∀ e ∈ st.entities, noSelfBasis e) ∧
  (∀ b ∈ st.bindings, b.participants ≠ [] ∧
    (∀ oid ∈ b.participants, hasEntity st oid) ∧
    b.scopes ≠ [])

/-- Audit C-1 verification: the empty state `O_∅` is `BaseValid` (`O_∅ ∈ Ω`). -/
def emptyState : OntologyState :=
  { time := 0, entities := [], bindings := [], history := [], perceived := [] }

theorem emptyState_baseValid : BaseValid emptyState := by
  refine ⟨?_, ?_, ?_⟩
  · intro e₁ h₁; cases h₁
  · intro e h; cases h
  · intro b h; cases h

end SOFKernel
