# SOF — Open Research Questions

Consolidated from Chapters 0–5 (Section 3.25, 3.26, 4.8, 5.7) — no duplicates, each stated once with its precise blocker.

| # | Question | Blocking dependency | Current state |
|---|---|---|---|
| 1 | **Internal conditions of the Emergence Criterion \(EC\)** | Blocks: Emergence-preservation closure (4.5), persistence theorems | Open since Def 1.28; \(EC\) is parameterized everywhere — no theorem claims its internals |
| 2 | **Is \(EC\) monotone under constituent replacement?** | Determines whether Ship-of-Theseus emergent persistence is a theorem (Prop 4.8) | Open; introduced in Ch 4 |
| 3 | **Formal emergence/persistence of nested emergence** (Employee → Department → Company) | Requires #1 | Mentioned (README, 3.25); deferred |
| 4 | **Persistence conditions of Emergent Entities** (when does \(e\) cease to exist?) | Requires #1, #2 | Partially answered structurally (Thm 4.10); not as a criterion |
| 5 | **Consequence-rule language + conflict resolution** | Blocks: complete ProposedTransition evaluation | Rule schema given (3.11.3); rule repository Λ's specific rules, priority/last-write/abort/merge decision are engineering |
| 6 | **Consequence chain cycles** | Rule-system design | Noted (Section 3.21, Case 10) |
| 7 | **Conflict policies \(\mathit{res}_Φ\)** (which are canonical?) | Ch 5 leaves it as \(\Phi\)-parameter | Open |
| 8 | **Evidence weighting** beyond selection/admissibility | Ch 5 explicitly excludes it from the calculus | Design-level (Section 3.10 candidate models) |
| 9 | **Scope structure \((D_S,T_S,Kind_S,Mode_S)\)** — necessary and sufficient components? | Blocks: stronger-than-PE status for 4.8 | Open (engineering vs math status per 3.24.3) |
| 10 | **Interaction strength** | Needs concrete use case; currently must be \(π_b\)-property only | Explicitly demoted (Section 3.8) |
| 11 | **Schema necessity conditions** (when is a general Ontology Schema required?) | Blocks 3.13 promotion from PE | Open |
| 12 | **Identity issuance mechanism** | Engineering (UUID vs formal identity issuance) | Tracked (3.22 row 2) |
| 13 | **Unbounded quantification** — deliberately excluded from the Judgement calculus; enabling it would require a finite-enumerability discipline on scopes of quantification | Ch 5 design choice | Open |
| 14 | **Extend theory to Chs 6–10** (Embeddings, Consistency, Independence, Minimality, Completeness) per README outline | Out of the One-Shot brief's five-chapter scope | Not begun |
