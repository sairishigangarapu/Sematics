# SOF — Change Log (Pass 2 Substantive Patches)

Every entry states: defect → patch → files touched → rerun checks. Cosmetic-only edits are grouped at the end.

## Critical patches

**C-1 · Empty-state crack.**
- Defect: `O_∅ ∉ Ω` justified by Axiom 1, which constrains the Ontology, not a state; contradicts Ω's formal definition and the empty-ontology stress test.
- Patch: `O_∅ ∈ Ω` asserted with corrected Axiom-1 scoping; Ch 4 Prop 4.1; Ch 5 Prop 5.6.
- Files: `Chapter_3/3.1_Ontology_State_Space.md` (§3.1.8 rewritten), `Chapter_4/4.6_Formal_Propositions.md` (Prop 4.1 + repair note), `Chapter_5/5.5_Formal_Propositions.md` (Prop 5.6).
- Rerun: definition audit ✓, notation ✓, stress tests 16 ✓.

**C-2 · `\mathcal{SI}` overload.**
- Defect: one symbol = Semantic Identity space, influence function, and influence space.
- Patch: influence function `i_Φ`; influence space `𝒮ℐ_inf`; propagation through all consumers.
- Files: `3.10`, `3.15` (incl. Theorem 3.15.1 re-anchor), `3.16`, `3.18` (`SI_e→Inf_e`, `C_e→Cons`, `E_e→Ev_e`), `3.21` (Case 8), `3.22`, `3.25`, `CHAPTER_3_COMPLETE.md`.
- Rerun: symbol audit ✓; Ch 5 consistency (Thm 5.1 references `i_Φ`) ✓.

**C-3 · Schema symbol.** `𝒮 → 𝔖` in `3.13` (+ completeness fix in `CHAPTER_3_COMPLETE` via superseded-banner policy); notation table row added.

**C-4 · `Σ:𝒯→Σ`.** → `Σ_T:𝒯→Σ` in `2.5`; verified against 2.3's existing `Σ_T`.

**C-5 · `Valid(O_t)` conjunct.** Two-level definition (global + scoped `Valid(O_{t,S})`) in `3.12`; Lemma 3.12.1 restated. Verified against 2.8's scope-relative validity and 3.21 Case 11.

**C-6 · `SID=IS` vs `SID=Φ(e,S)`.** Resolution: base value `U_Φ(e,S)`; aggregated output `SID(e,S,t,Φ)=IS(e,S,t)`. Files: `3.10`, `3.15` (Theorem 3.15.1), Ch 5 `5.1` (Thm 5.1), `Final_Output/1`.

**C-7 · Perceived-referent type violation.** `SID(X,…)`/`Φ(A,S_A)(label_X)` → `PerceivedReferent(A,b,label_X,S_A) ⟺ Ex^{(Φ_A)}(label_X,S_A) ∧ X∉E ∧ A∈Part(b)`. Files: `3.7` (with audit-repair note), `3.20` (Prop 3.9 proof), `CHAPTER_3_COMPLETE.md`; Ch 5 Prop 5.5 aligned.

## Major patches

- **M-1** Renumbering: Interpretation elaboration → Def 1.6 (`1.2.2`); Entity classification defs → 1.34–1.37 (`1.8`); Role → Def 1.15 (`1.3`).
- **M-2** `Sc: B → 𝒫(𝒮)` (`2.10 §10`, `2.11.8`).
- **M-3** `Δ_B: B×𝒮→𝕀_T` (`1.3` Def 1.19).
- **M-4** Theorem 1.1 restated as Participation-Cascade Invalidation with global+scoped forms (`1.7`).
- **M-5** Persistence reconciliation: Cor 1.12.2 (`1.7`) + Observation 4 (`1.8`) + Axiom 8 observation wording (`1.5`).
- **M-6** Fence/format repair: `2.3`, `2.4`, `2.5`, `2.7` (bare `[/]` → `\[/\]` ×138, stray backticks, `=====` recomposition, trailing fence).
- **M-7** `Kind_S`/`Mode_S` rename (`3.4`, `3.5`, `3.16`, `3.24`, `3.25`, `CHAPTER_3_COMPLETE`).
- **M-8** `3.25` item 4 reworded (`Ex_S` necessary-not-sufficient).
- **M-9** `3.21` Case 2 rewritten to `SingleScoped(e)`.
- **M-10** Constraints symbol `C_e → Cons(e,S,t)` (`3.18`).
- **M-11** `∘` overload retired (`3.10`).
- **M-12** Rule repository `R → Λ` (`3.11`); `\mathbb{R} → ℛ` (`2.2`, `2.10`).
- **M-13** Realization space `ℛ_B`; function `Spec: B→ℛ_B`; tuple unified `⟨σ,α,π,S,Δ⟩` (`2.4`, `1.3.1`, `2.11.3`).
- **M-14** Event = recorded trace of a Morphism (`3.3`).

## Consolidations / redundancies

- `CHAPTER_3_COMPLETE.md` marked superseded by the section files (banner added) — resolves silent divergence; deletion left to owner.
- `2.9` consequence forms merged into canonical `C(B',O,S,t)`; singleton for single bindings.
- `2.12` composition symbol `𝒞 → ℬ` (frees `𝒞` for consequences), repair note embedded.
- Ch 0 notation table canonicalized (`C`, `Φ`, `𝕄`; `I_S` row retired).
- `2.10 §22` tuple notation made instance-level.

## Minor / cosmetic

- `mathsf{Ex}`/`\Ex` artifacts → `Ex_S` (`3.4`, `3.5`, `3.20`, `3.21`); `T_S ⊆ 𝕋` (`3.4`); 3.2 universe wording; 3.1 cross-refs → 3.12/3.13; Axiom-8 stray heading (`1.5`); `relevance_condition → Rel_Φ` (`3.17`, `3.22`); Lemma 5.7→5.1 renumber + rewrite (`5.4`); narration/typo cleanup in generated chapters (`4.1`, `4.4`, `4.5`, `5.4`); `\mathbb{S} → 𝒮` across Ch 2 (`2.4`, `2.7`, `2.10`, `2.11`); `Roles(σ) → 𝒫(ℛ)` (`2.11.3`).

## New files (Pass 1 generation, per the One-Shot brief)

- `Chapter_4/`: 4.0 Introduction · 4.1 State Morphisms · 4.2 Preservation Specification · 4.3 Composition/Identity/Isomorphism · 4.4 Scoped Morphisms · 4.5 Emergence-Preserving Morphisms · 4.6 Formal Propositions · 4.7 Stress Tests · 4.8 Boundary.
- `Chapter_5/`: 5.0 Introduction · 5.1 Internal Structure of Interpretation · 5.2 Evidence/Selection/Admissibility · 5.3 Judgement Outcomes · 5.4 Reasoning Rules and Derivation · 5.5 Formal Propositions · 5.6 Stress Tests and Boundary.
- `Final_Output/`: 1 Global Notation Table · 2 Dependency Graph · 3 Master List of Results · 4 Open Research Questions · 5 Formal/Engineering Boundary · 6 First-Pass Consistency Report · 7 Audit Report · 8 Change Log (this file).

## Post-patch rerun summary

- Definition/dependency order: ✓
- Symbol uniqueness sweep (`grep` verification over Chs 0–5): ✓ zero leftovers in all flagged classes
- Theorem counterexample sweep (boundary cases): ✓
- 16-case stress suite: ✓ (13 handled, 2 handled-with-constraint, 1 handled-via-repair)
- Acceptance criteria (§15): all twelve satisfied
