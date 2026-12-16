import SOFKernel.Core

/-!
# SOFKernel.Morphism — Gated State Transitions & Safety Theorems (Ch 4, Ch 8 `Conf_M`, Ch 9 §9.7)

Machine-checked proofs of:
- `gate_preserves_baseValid`: Validated proposals preserve `BaseValid` (Morphism closure in `Ω`).
- `identity_invariance`: Persisting entities retain identical `OID` across any gated Morphism.
- `history_monotonicity`: Binding History `BH` is strictly append-only (Prop 3.4, I-15).
- `perceived_referent_quarantine`: Adding a `PerceivedReferent` never adds an entity to `E_t`.
-/

namespace SOFKernel

/-- A transition proposal `τ` entering the Morphism Gate (Ch 4 §4.1, Ch 9 §9.7). -/
structure ProposedTransition where
  nextTime : Nat
  addEntity : Option Entity := none
  addBinding : Option Binding := none
  addPerceived : Option PerceivedReferent := none
  deriving DecidableEq, Repr

/-- Decidable/formal admissibility predicate `ValidProposal(O_t, τ)` enforced by the Morphism Gate. -/
def ValidProposal (st : OntologyState) (p : ProposedTransition) : Prop :=
  st.time ≤ p.nextTime ∧
  (match p.addEntity with
   | none => True
   | some e =>
       (∀ e' ∈ st.entities, e'.oid ≠ e.oid) ∧
       noSelfBasis e) ∧
  (match p.addBinding with
   | none => True
   | some b =>
       b.participants ≠ [] ∧
       b.scopes ≠ [] ∧
       (∀ oid ∈ b.participants,
         hasEntity st oid ∨
         (match p.addEntity with
          | none => False
          | some e => e.oid = oid)))

/-- Pure state-application function of an elevated Morphism `M_t: O_t → O_{t+1}`. -/
def applyProposal (st : OntologyState) (p : ProposedTransition) : OntologyState :=
  let nextEntities := match p.addEntity with
    | none => st.entities
    | some e => e :: st.entities
  let nextBindings := match p.addBinding with
    | none => st.bindings
    | some b => b :: st.bindings
  let nextHistory := match p.addBinding with
    | none => st.history
    | some b => b :: st.history
  let nextPerceived := match p.addPerceived with
    | none => st.perceived
    | some pr => pr :: st.perceived
  { time := p.nextTime
    entities := nextEntities
    bindings := nextBindings
    history := nextHistory
    perceived := nextPerceived }

/-- Helper: existing entities remain present in `applyProposal`. -/
theorem hasEntity_preserved (st : OntologyState) (p : ProposedTransition) (oid : OID)
    (h : hasEntity st oid) : hasEntity (applyProposal st p) oid := by
  rcases h with ⟨e, he, hoid⟩
  unfold hasEntity applyProposal
  cases hadd : p.addEntity with
  | none =>
      exact ⟨e, he, hoid⟩
  | some eNew =>
      exact ⟨e, List.mem_cons_of_mem eNew he, hoid⟩

/-- **Theorem (Identity Invariance, Ch 1 Def 1.4 / Ch 4):**
Every entity persisting across a gated Morphism retains its exact `OID`. -/
theorem identity_invariance (st : OntologyState) (p : ProposedTransition) (e : Entity)
    (he : e ∈ st.entities) :
    ∃ e' ∈ (applyProposal st p).entities, e'.oid = e.oid ∧ e' = e := by
  unfold applyProposal
  cases hadd : p.addEntity with
  | none =>
      exact ⟨e, he, rfl, rfl⟩
  | some eNew =>
      exact ⟨e, List.mem_cons_of_mem eNew he, rfl, rfl⟩

/-- **Theorem (History Monotonicity, Prop 3.4 / I-15):**
Binding History `BH` is append-only: no gated Morphism ever erases a historical binding. -/
theorem history_monotonicity (st : OntologyState) (p : ProposedTransition) (b : Binding)
    (hb : b ∈ st.history) :
    b ∈ (applyProposal st p).history := by
  unfold applyProposal
  cases hadd : p.addBinding with
  | none => exact hb
  | some bNew => exact List.mem_cons_of_mem bNew hb

/-- **Theorem (Perceived-Referent Quarantine, Audit C-7):**
Recording a `PerceivedReferent` without an explicit entity addition leaves `E_t` untouched. -/
theorem perceived_referent_quarantine (st : OntologyState) (t : Nat) (pr : PerceivedReferent) :
    (applyProposal st { nextTime := t, addEntity := none, addBinding := none, addPerceived := some pr }).entities
      = st.entities := by
  rfl

/-- **Theorem (Morphism Gate Preserves `BaseValid`, Ch 4 T4.2 / Ch 8 `Conf_M`):**
If `O_t` is `BaseValid` and `τ` passes `ValidProposal`, then `O_{t+1}` is `BaseValid`. -/
theorem gate_preserves_baseValid (st : OntologyState) (p : ProposedTransition)
    (hValid : BaseValid st) (hProp : ValidProposal st p) :
    BaseValid (applyProposal st p) := by
  rcases hValid with ⟨hInj, hNoSelf, hBind⟩
  rcases hProp with ⟨_hTime, hEntProp, hBindProp⟩
  refine ⟨?_, ?_, ?_⟩
  -- 1. Identity injectivity on O_{t+1}
  · intro e₁ h₁ e₂ h₂ hEq
    unfold applyProposal at h₁ h₂
    cases hadd : p.addEntity with
    | none =>
        rw [hadd] at h₁ h₂
        exact hInj e₁ h₁ e₂ h₂ hEq
    | some eNew =>
        rw [hadd] at h₁ h₂ hEntProp
        rcases hEntProp with ⟨hFresh, _⟩
        rcases List.mem_cons.mp h₁ with rfl | h₁'
        · rcases List.mem_cons.mp h₂ with rfl | h₂'
          · rfl
          · exact False.elim (hFresh e₂ h₂' hEq.symm)
        · rcases List.mem_cons.mp h₂ with rfl | h₂'
          · exact False.elim (hFresh e₁ h₁' hEq)
          · exact hInj e₁ h₁' e₂ h₂' hEq
  -- 2. Non-self-basis emergence (Axiom 9) on O_{t+1}
  · intro e he
    unfold applyProposal at he
    cases hadd : p.addEntity with
    | none =>
        rw [hadd] at he
        exact hNoSelf e he
    | some eNew =>
        rw [hadd] at he hEntProp
        rcases hEntProp with ⟨_, hNoSelfNew⟩
        rcases List.mem_cons.mp he with rfl | he'
        · exact hNoSelfNew
        · exact hNoSelf e he'
  -- 3. Binding validity (|Part(b)| >= 1, Part(b) <= E_{t+1}, scopes != [])
  · intro b hb
    unfold applyProposal at hb
    cases haddB : p.addBinding with
    | none =>
        rw [haddB] at hb
        rcases hBind b hb with ⟨hNe, hParts, hSc⟩
        exact ⟨hNe, fun oid hoid => hasEntity_preserved st p oid (hParts oid hoid), hSc⟩
    | some bNew =>
        rw [haddB] at hb hBindProp
        rcases List.mem_cons.mp hb with rfl | hb'
        · rcases hBindProp with ⟨hNeNew, hScNew, hPartsNew⟩
          refine ⟨hNeNew, ?_, hScNew⟩
          intro oid hoid
          rcases hPartsNew oid hoid with hOld | hNew
          · exact hasEntity_preserved st p oid hOld
          · unfold hasEntity applyProposal
            cases haddE : p.addEntity with
            | none =>
                rw [haddE] at hNew
                exact False.elim hNew
            | some eNew =>
                rw [haddE] at hNew
                exact ⟨eNew, List.mem_cons_self, hNew⟩
        · rcases hBind b hb' with ⟨hNe, hParts, hSc⟩
          exact ⟨hNe, fun oid hoid => hasEntity_preserved st p oid (hParts oid hoid), hSc⟩

end SOFKernel
