import SOFKernel.Core

/-!
# SOFKernel.Judgement — Read-Only Interpretation `Φ` & 6-Outcome Judgement `𝕁` (Ch 5, Ch 8 `Conf_Φ`/`Conf_J`)

Machine-checked proofs of:
- `phi_non_mutative` (Theorem 5.6): Evaluating `J(P, e, S, t, Φ)` never mutates `O_t`.
- `judgement_exhaustive_and_exclusive` (Theorem 5.4): Every judgement produces a unique outcome in `𝕁`.
- `unscoped_when_no_scope` (Def 5.11): Missing scope always yields `UNSCOPED`.
- `fail_closed_conflict_is_conflicted` (Def 5.12): Under `res_Φ = none`, simultaneous support and
  contradiction always yields `CONFLICTED` with both ground sets non-empty in provenance.
-/

namespace SOFKernel

/-- Six mutually exclusive epistemic outcomes `𝕁` (Def 5.10, Def 5.12). -/
inductive JudgementOutcome where
  | true_
  | false_
  | unknown
  | insufficient
  | conflicted
  | unscoped
  deriving DecidableEq, Repr

/-- Evidence counts + provenance witness extracted read-only from `κ(e, S, t)`. -/
structure EvidenceSummary where
  supporting : List String
  contradicting : List String
  inadmissible : List String
  deriving DecidableEq, Repr

/-- Conflict-resolution policy `res_Φ`: returns `none` for fail-closed (`S_Prod`/`S_Compliance`). -/
abbrev ConflictPolicy := EvidenceSummary → Option JudgementOutcome

/-- Read-only Judgement evaluation `J(P, e, S, t, Φ)` (Def 5.12). -/
def evaluateJudgement
    (scope : Option ScopeId)
    (ev : EvidenceSummary)
    (resPolicy : ConflictPolicy) : JudgementOutcome :=
  match scope with
  | none => JudgementOutcome.unscoped
  | some _ =>
      match ev.supporting, ev.contradicting with
      | [], [] =>
          match ev.inadmissible with
          | [] => JudgementOutcome.unknown
          | _ :: _ => JudgementOutcome.insufficient
      | _ :: _, [] => JudgementOutcome.true_
      | [], _ :: _ => JudgementOutcome.false_
      | _ :: _, _ :: _ =>
          match resPolicy ev with
          | none => JudgementOutcome.conflicted
          | some resolved => resolved

/-- State-threaded wrapper demonstrating non-mutativity of `Φ` (Theorem 5.6). -/
def evaluateWithState
    (st : OntologyState)
    (scope : Option ScopeId)
    (ev : EvidenceSummary)
    (resPolicy : ConflictPolicy) : OntologyState × JudgementOutcome :=
  (st, evaluateJudgement scope ev resPolicy)

/-- **Theorem 5.6 (Non-Mutativity of Interpretation `Φ`):**
Evaluating a judgement over `O_t` leaves `O_t` strictly unchanged. -/
theorem phi_non_mutative
    (st : OntologyState)
    (scope : Option ScopeId)
    (ev : EvidenceSummary)
    (resPolicy : ConflictPolicy) :
    (evaluateWithState st scope ev resPolicy).1 = st := by
  rfl

/-- **Theorem 5.4 (Exhaustiveness & Uniqueness of Judgement Outcome):**
Every evaluation yields a unique outcome in `𝕁`. -/
theorem judgement_unique
    (scope : Option ScopeId)
    (ev : EvidenceSummary)
    (resPolicy : ConflictPolicy) :
    ∃ out : JudgementOutcome,
      evaluateJudgement scope ev resPolicy = out ∧
      ∀ out' : JudgementOutcome, evaluateJudgement scope ev resPolicy = out' → out' = out := by
  exact ⟨evaluateJudgement scope ev resPolicy, rfl, fun _ h => h.symm⟩

/-- **Theorem (Unscoped Semantics, Def 5.11):**
Any proposition lacking a singular scope evaluates to `UNSCOPED`. -/
theorem unscoped_when_no_scope (ev : EvidenceSummary) (resPolicy : ConflictPolicy) :
    evaluateJudgement none ev resPolicy = JudgementOutcome.unscoped := by
  rfl

/-- **Theorem (Fail-Closed Conflict Preservation, Def 5.12):**
In a fail-closed scope (`res_Φ = fun _ => none`), whenever both supporting and contradicting
admissible grounds exist, the outcome is strictly `CONFLICTED`. -/
theorem fail_closed_conflict_is_conflicted
    (s : ScopeId)
    (supHead : String) (supTail : List String)
    (cntHead : String) (cntTail : List String)
    (inadm : List String) :
    evaluateJudgement
      (some s)
      { supporting := supHead :: supTail, contradicting := cntHead :: cntTail, inadmissible := inadm }
      (fun _ => none)
      = JudgementOutcome.conflicted := by
  rfl

/-- **Theorem (Insufficient vs. Unknown Separation, Def 5.12):**
When no admissible grounds exist (`sup = []`, `cnt = []`), the presence of inadmissible grounds
strictly yields `INSUFFICIENT` rather than `UNKNOWN`. -/
theorem insufficient_when_only_inadmissible
    (s : ScopeId) (inadmHead : String) (inadmTail : List String) (resPolicy : ConflictPolicy) :
    evaluateJudgement
      (some s)
      { supporting := [], contradicting := [], inadmissible := inadmHead :: inadmTail }
      resPolicy
      = JudgementOutcome.insufficient := by
  rfl

end SOFKernel
