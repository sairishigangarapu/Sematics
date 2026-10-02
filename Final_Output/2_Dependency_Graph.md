# SOF — Cross-Chapter Dependency Graph

## Chapter-level dependency structure

```
Ch 0 (Notation)
  └─ Ch 1 (Foundations: Entity, Binding, Identity triple, Morphism, Scope, Interpretation,
           Emergence, Axioms 1–9, Representation Principles, Entity Classification)
        └─ Ch 2 (Binding machinery: Signature, Realization, Properties, State, Lifetime,
                 Consequences, Composition)
              └─ Ch 3 (Ontology mathematics: State Space Ω, BaseValid/Valid, Scope
                       formalization Ex_S, reference vs participation, Perceived referents,
                       historical influence, consequence pipeline, constraints)
                    └─ Ch 4 (Morphisms: State Morphism, preservation Δ_I/Δ_B/Δ_C/Δ_S,
                             composition/identity/iso, scoped & emergence-preserving)
                          └─ Ch 5 (Interpretation κ/U_Φ/i_Φ/F_Φ/Rel_Φ, evidence, outcomes 𝕁,
                                   derivation calculus, provenance)
```

No later chapter redefines any earlier chapter concept; all extensions are labeled (Proposed Extension / parameterized / repaired-in-Pass-2).

```
Ch 6 (Meta-theory: tiers 0–9 stratified, primitive closure, four closures,
      determination ladder [κ], contradiction taxonomy, boundary sections,
      invariant registry I-1..I-20)  — depends on ALL, depended on by NOTHING
```

## Definition-level flow (selected spine)

```
Entity (1.1) ─┬─ I (1.1,1.3) → SID (1.7) → PID (1.8) ← Interpretation (1.6)
              ├─ Part(b) (1.11) ← α_b (2.2.3) ← Roles(σ(b)) (2.2.2) ← σ (2.3) ← 𝒯/Binding Type (2.5)
              ├─ Ref(b) ⊥ Part(b) (1.1, 3.6)
Binding (1.2)─┼─ π_b (1.16/2.6) ← K_σ/K_b (2.6) ⊥ Role assignment (2.2.15)
              ├─ V_B (1.20/2.8.2) ⟸ t∈Δ_B(b,S) (2.8.1) ∧ StructuralValid (2.3)
              ┼─ Q_B (1.18/2.11.11) ⟂ σ(b)
              ┼─ BH (1.21/2.11.12) ⟹ e∈Part(b_i) ∀i (participants only)
              └─ C (2.11.13) ⟸ Source-State Constraint (2.11.14) ⟸ B'⊆B_t
                     ↑ (validated elevation in 3.11)
ProposedTransition (3.11.2) → ValidProposal (3.11.4) → Morphism (1.4/4.1)
                     ⊓ preservation Δ_IΔ_BΔ_CΔ_S (4.2)
                     ⊓ composition/id (4.3-4.4) ⊓ scoped restriction (4.4) ⊓ EmergPres^EC (4.5)
O_t (1.6.1) → Ω (3.1.2) → BaseValid → Valid (3.12, repaired)
Scope S (1.5) → S=(D_S,T_S,Kind_S,Mode_S)^(proposed ext.) (3.4, repaired)
              → Ex_S (3.4.4) → Exists(e,S) → O_{t,S} (two projections, 3.4.5)
              ⊥ (never determines) I(e)
Emergent Entity (1.31) ← EC (1.28) ← Organizational Structure (1.28) ⊥ Acyclic (Axiom 9)
κ(e,S,t) (5.1) ← O_{t,S} ⊕ B_e^{t,S} ⊕ BH ⊕ Cons → Φ_t = F_Φ(U_Φ, i_Φ(Rel-filtered), κ) (5.1)
         → SID=IS (5.1) → J: 𝒫×E×𝒮×𝕋×Φ→𝕁 (5.3)
Ev: Sel_Φ → Pol_Φ → Adm_Φ → sup/cnt (5.2) → outcome table (5.3) → calculus (5.4) → Prov (5.3)
```

## Boundary rules (all enforced)

- Ch 5 reads Ch 4; Ch 4 reads Ch 3; *no backward determination* (e.g., Judgement never defines Entity).
- Ch 3's machinery defines *state*; Ch 4 defines *valid change*; Ch 5 defines *assertion*.
- Axiom 2 (identity preservation) is cited by Chs 1, 2, 3, 4 and is never weakened.
- Axioms 5 (scoped referential validity) and 9 (acyclic emergence) are never used to prove anything invented later.
