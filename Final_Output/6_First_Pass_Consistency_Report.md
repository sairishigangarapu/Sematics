# SOF — First-Pass Consistency Report (end of the One-Shot generation pass)

**Scope.** Chapters 0–5 treated as one manuscript, checked against the One-Shot brief's global commitments and the mandatory stress-test suite (§9). This report states the verdict *before* the adversarial second pass; defects found here are passed, unchanged, into the Pass-2 audit queue.

## Global commitment compliance

| Commitment (One-Shot §1) | Verdict |
|---|---|
| Entity & Binding primitive; nothing smuggled later | ✅ Holds in generated Chs 4–5; existing Chs 1–3 consistent |
| OI invariant under Scope/Interpretation/Bindings/representation/transition | ✅ Holds; reinforced by T4.1, T5.3 |
| Scope = evaluation domain, never identity/db-filter | ✅ In Chs 1, 3, 4 (semantic filter vs DB filter separated in 4.4.1) |
| Interpretation never creates/alters Entities | ✅ (Ch 5 structure is read-only: T5.2, T5.6) |
| OI / SID / PID distinct | ✅ (recovering from Ch-1 notation drift — flagged defect) |
| Participation ≠ reference | ✅ throughout |
| Ontology State ≠ Scope | ✅ |
| History distinct from state; historical influence formal, mechanism-limited | ✅ (theorem-level via `Rel_Φ`/i_Φ after the SID=IS repair) |
| Emergence introduces distinct Entity without transferring constituent identities | ✅ (T4.1, T4.10, Cor 4.10.1/2) |
| Proposed consequence ≠ valid Morphism | ✅ (ProposedTransition gate 3.11, L4.1, T4.2) |
| Signature / Schema / State / storage schema distinct | ✅ at content level; *notation collisions exist* (𝒮, K_S, M_S, Σ) — Pass-2 |
| No judgement smuggled into Chs 0–4 | ✅ (Ch 3's boundary honored; Ch 4 T4.9 forbids semantic-only morphisms) |

## Defects found during generation (to be repaired in Pass 2)

Severity is provisional; the Pass-2 audit re-classifies each under its §14 taxonomy.

### Candidate criticals

1. **C-1: Empty-state mis-derivation.** Section 3.1.8 asserts \(O_\emptyset \notin Ω\) *by Axiom 1*, but Axiom 1 constrains the Ontology \(O\), not a state; the formal definition of Ω just given admits \(O_\emptyset\). Repaired in Ch 4 (Prop 4.1); Pass 2 must patch the Ch-3 text.
2. **C-2: \(\mathcal{SI}\) overload.** Same symbol denotes the Semantic Identity space *and* the Semantic Influence function (Section 3.10). Generated Ch 5 uses \(i_Φ\); Pass 2 must patch 3.10 accordingly.
3. **C-3: \(\mathcal{S}\) overload.** Scope set (canonical) vs Ontology Schema (3.13). Pass 2 renames Schema.
4. **C-4: \(Σ\) inside its own function signature.** 2.5 defines \(\Sigma:𝒯→Σ\), i.e., the codomain symbol reused as the function name; 2.3's \(\Sigma_T:𝒯→Σ\) is the repair — 2.5 must conform.
5. **C-5: `Valid(O_t)` third conjunct unsatisfiable for per-scope lifetimes.** \(\mathrm{Valid}\) requiring \(V_B(b,S',t)=1\) for *all* \(S'∈Sc(b)\) contradicts the theory's own admission that a binding may legitimately be inactive in one of its scopes while active state-globally (2.8, 3.15, 3.21 Case 11). Repaired in the audit as scope-conditioned state validity.
6. **C-6: \(SID = IS\) vs \(SID = Φ(e,S)\) contradiction** (3.15 vs Def 1.7 as used in 3.10). Repaired in Ch 5 (Theorem 5.1: \(SID(e,S,t,Φ)=IS(e,S,t)\), with \(Φ(e,S)=U_Φ\) the base value); Pass 2 must patch 3.10's wording.

### Candidate majors

7. **M-1: Definition numbers reused.** 1.9 (twice), 1.30–1.33 (twice: binding classification vs entity classification); 1.15 missing. Pass 2 renumbers.
8. **M-2: `Sc(b)` set-valued (Ch 0) vs single-valued (2.10/2.11).** Must be set-valued.
9. **M-3: \(Δ_B(b)\) vs \(Δ_B(b,S)\).** Must be two-arg.
10. **M-4: Theorem 1.1 ("Cascade Elimination") is truncated** — statement begins mid-assertion ("Therefore, termination..."), duplicating Lemma 1.3/Thm 1.7; proof addresses a different claim. Renamed and restated in Pass 2 as *Participation-Cascade Invalidation*.
11. **M-5: Persistence-cause contradiction.** Corollary 1.12.2 + 1.8 Observation 4 say persistence *is determined by* continued EC satisfaction; Axiom 8's observation says EC alone does *not* fully determine persistence. Reconciled in Pass 2 (EC-satisfaction is necessary; persistence judged through state-presence and termination transitions).
12. **M-6: Corrupted LaTeX/Markdown** in 2.3–2.7 (bare `[`, `============`, stray backticks). Pass 2 repairs formatting.
13. **M-7: 3.4's \(K_S\)/`M_S`** collide with property keys / morphism symbols → renamed `Kind_S`/`Mode_S` in Pass 2 (already respected by Chs 4–5).
14. **M-8: 3.25 item 4** claims Exists = membership in domain filter, contradicting 3.4's core fix. Patched in Pass 2.
15. **M-9: 3.21 Case 2** still uses the retired \(\exists!S\) formulation, contradicting Section 3.5's revision. Patched in Pass 2.
16. **M-10: 3.18's constraint symbol `C_e`** collides with the consequence function \(C\); retires in Pass 2 (→ `Cons`).
17. **M-11: 3.10's `∘`** collides with morphism composition; → `⊕_Φ` in Pass 2.
18. **M-12: 2.10's `R`** rule-repository/realization ambiguity + `ℛ`/`ℝ` role-universe clash → `ℛ` and `Λ` respectively in Pass 2.
19. **M-13: 2.4 realizing function `R: B→ℛ`** collides with `References` initialism; renamed Pass 2.
20. **M-14: 3.3 Event deflection** ("not part of the mathematical model") vs Def 1.23 (mathematical Event). Reconciled as "Event = the recorded trace of a Morphism" in Pass 2.

### Candidate minors

21. Mi-1: \(SID\) arity drift (2-arg vs 3-arg in 3.5) — canonicalized \(SID(e,S,t,Φ)\) in Ch 5; old occurrences patched.
22. Mi-2: Case 16 (3.21) left "partially handled" — acceptable by design (defers to rule system) but must carry the Section 3.8 demotion explicitly.
23. Mi-3: Ch 1 contains stray "Observation 4" heading inside Axiom 8's block (1.5) — formatting cleanup.
24. Mi-4: Auditable anti-bloat items (repeated invariants boxes, triple-stated Realization/Instance distinctions across 2.3/2.4/2.5) — Pass 2 anti-bloat pass consolidates.

## Stress-test table (first pass)

All 16 cases **have a designated verdict** in Sections 4.7 and 5.6: 13 Handled, 2 Handled-with-constraint (Ship of Theseus — via per-stage vs composite EC evaluation; nested dream — chain of perceived referents), 1 handled with a repair (empty Ontology case, via Prop 4.1/4.6, 5.6). No case is left without a verdict; none silently promoted to a theorem.

## Pass-1 verdict

Content-level consistency: **achieved for the generated chapters** (4–5), which are written on the repaired conventions. Chapters 0–3 are *not yet repaired*: 6 candidate criticals, 14 majors, 4 minors enter the Pass-2 adversarial audit queue above. The manuscript as it stands does **not** yet satisfy the Final Audit doc's acceptance criteria (§15) — primarily on notation uniqueness (§2) and the repaire'd Chapter-3 cracks (C-1, C-5).
