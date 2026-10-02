# Formal Dependency Audit — Chapters 1 and 2

## A. What Is Already Formally Established

### A.1. Primitive Objects

| Concept | Type | Definition | Location |
|---------|------|------------|----------|
| Entity | Primitive | Def 1.1 | 1.1_Primitive_Objects.md |
| Binding | Primitive | Def 1.2 | 1.1_Primitive_Objects.md |

**Status:** Clean. Both are established as primitive ontological objects with no dependencies on higher constructs.

### A.2. Primitive Concepts

| Concept | Type | Definition | Location |
|---------|------|------------|----------|
| Ontological Identity | Primitive | Def 1.3 | 1.2_Primitive_Concepts.md |
| Morphism | Primitive | Def 1.4 | 1.2_Primitive_Concepts.md |
| Scope | Primitive | Def 1.5 | 1.2_Primitive_Concepts.md |
| Interpretation | Primitive | Def 1.6 | 1.2_Primitive_Concepts.md |
| Ontology State | Derived | Def 1.6.1 | 1.2_Primitive_Concepts.md |

**Status:** Ontology State is defined in 1.2_Primitive_Concepts.md as derived, then the same definition appears in 0.1_Notation.md as canonical notation. This is intentional redundancy (same text, different presentation level). No issues.

### A.3. Identity System

| Concept | Type | Definition | Location |
|---------|------|------------|----------|
| Ontological Identity | Primitive | Def 1.3 | 1.2_Primitive_Concepts.md, 1.2.1_Identity.md |
| Semantic Identity | Derived | Def 1.7 | 1.2.1_Identity.md |
| Perceived Identity | Derived | Def 1.8 | 1.2.1_Identity.md |

**Status:** Clean. Three forms are formally separated. Ontological Identity function `I: E → I` is injective. Semantic Identity is `SID(e, S, I) = I(e, S)`. Perceived Identity is observer-specific Interpretation. All separation principles are maintained.

### A.4. Notation (Chapter 0)

Chapter 0 establishes canonical notation used throughout. Key definitions:

- Ontology: `O = (E, B)` — Def 1.9 (1.3_Derived_Definitions.md)
- Ontology State: `O_t = (E_t, B_t)` — Def 1.6.1 (1.2_Primitive_Concepts.md)
- Binding Consequence: `C_t: P(B_t) × S → P(M_t)` — (0.1_Notation.md)
- Fundamental Transition: `O_t → B_t → C_t → M_t → O_{t+1}` — (0.1_Notation.md)
- Participant Set: `Part(b)` — Def 1.11 (1.3_Derived_Definitions.md)
- Binding History: `BH: E × S → Seq(B)` — Def 1.21 (1.3_Derived_Definitions.md)
- Temporal Interval: `Δ_B(b)` — Def 1.19 (1.3_Derived_Definitions.md)
- Event: `O_t → O_{t+1}` via Morphisms — Def 1.23 (1.3_Derived_Definitions.md)
- Process: Ordered sequence of Morphisms — Def 1.24 (1.3_Derived_Definitions.md)
- History: `H = ⟨O_0, O_1, ..., O_n⟩` — Def 1.25 (1.3_Derived_Definitions.md)
- Ontology Transition: `O_t → M_t → O_{t+1}` — Def 1.10 (1.3_Derived_Definitions.md)

**Status:** Clean. All notation is defined before use.

### A.5. Binding Mathematics (Chapter 2)

| Concept | Type | Definition | Location |
|---------|------|------------|----------|
| Binding Type | Derived | Def 2.5 | 2.5_Binding_Type.md |
| Binding Signature | Derived | Def 2.3 | 2.3_Binding_Signature.md |
| Typed Binding | Derived | Def 1.32 | 1.3.1_Binding_Classification.md |
| Binding Instance | Derived | Def 1.33 | 1.3.1_Binding_Classification.md |
| Binding Properties | Derived | Def 1.16, Def 2.6 | 1.3_Derived_Definitions.md, 2.6_Binding_Properties.md |
| Role | Derived | Def 1.15, Def 2.2.2 | 1.3_Derived_Definitions.md, 2.2_Participants_and_Roles.md |
| Participant Set | Derived | Def 1.11, Def 2.2.1 | 1.3_Derived_Definitions.md, 2.2_Participants_and_Roles.md |
| Role assignments (α_b, ρ_b) | Derived | Def 2.2.3, Def 2.2.5 | 2.2_Participants_and_Roles.md |
| Cardinality | Derived | Def 2.2.7, Def 2.2.8 | 2.2_Participants_and_Roles.md |
| Reflexive Bindings | Derived | Def 2.2.6 | 2.2_Participants_and_Roles.md |
| Binding Realization | Derived | Def 2.4, Def 1.17 | 2.4_Binding_Realization.md, 1.3_Derived_Definitions.md |
| Binding Validity | Derived | Def 1.20, Def 2.8.2 | 1.3_Derived_Definitions.md, 2.8_Binding_Lifetime.md |
| Binding State | Derived | Def 1.18, Def 2.7 | 1.3_Derived_Definitions.md, 2.7_Binding_State.md |
| Binding Lifetime | Derived | Def 2.8 | 2.8_Binding_Lifetime.md |
| Binding History | Derived | Def 1.21, Def 2.11.12 | 1.3_Derived_Definitions.md, 2.11_Binding_Functions.md |
| Binding Consequences | Derived | Def 1.26, Def 2.9 | 1.3_Derived_Definitions.md, 2.9_Binding_Consequences.md |
| Binding Composition | Derived | Def 2.12.1 | 2.12_Binding_Composition.md |
| Collective Consequence | Derived | Def 2.12.3 | 2.12_Binding_Composition.md |

**Status:** Clean. All concepts are properly derived from primitive objects and concepts.

### A.6. Scope System

| Concept | Type | Definition | Location |
|---------|------|------------|----------|
| Scope | Primitive | Def 1.5 | 1.2_Primitive_Concepts.md, 1.3.2_Scope.md |
| Scope-relative existence | Derived | Exists(e, S) | 1.3.2_Scope.md |
| Partial scopes | Derived | E_S ⊆ E | 1.3.2_Scope.md |
| Scope projections | Derived | O_{t,S} = (E_{t,S}, B_{t,S}) | 0.1_Notation.md |
| Historical and hypothetical scopes | Observation | S_{2024}, S_H | 1.3.2_Scope.md |

**Status:** Clean. Scope is primitive. Scoped existence, partial scopes, and historical/hypothetical evaluation are all established.

### A.7. Entity Classification

| Concept | Type | Definition | Location |
|---------|------|------------|----------|
| Primitive Entity | Classification | Def 1.30 | 1.8_Entity_Classification.md |
| Emergent Entity | Classification | Def 1.31 | 1.8_Entity_Classification.md |
| Composite Entity | Classification | Def 1.32 | 1.8_Entity_Classification.md |
| Collective Entity | Classification | Def 1.33 | 1.8_Entity_Classification.md |
| Emergence Criterion | Derived | Def 1.28 | 1.3_Derived_Definitions.md |
| Organizational Structure | Derived | Def 1.28 | 1.3_Derived_Definitions.md |
| Constituent Entity | Derived | Def 1.28 | 1.3_Derived_Definitions.md |
| Organizational Binding | Derived | Def 1.28 | 1.3_Derived_Definitions.md |
| Acyclic Emergence | Axiom | Axiom 9 | 1.5_Axioms.md |

**Status:** Clean. Classification hierarchy is clear: Primitive vs Emergent. Emergent subdivides into Composite and Collective.

### A.8. Axioms

| Axiom | Location |
|-------|----------|
| Axiom 1 — Existence | 1.5_Axioms.md |
| Axiom 2 — Ontological Identity Preservation | 1.5_Axioms.md |
| Axiom 3 — Identity Non-Equivalence | 1.5_Axioms.md |
| Axiom 4 — Binding Dependency | 1.5_Axioms.md |
| Axiom 5 — Scoped Referential Validity | 1.5_Axioms.md |
| Axiom 6 — Scope Invariance | 1.5_Axioms.md |
| Axiom 7 — Ontological Preservation | 1.5_Axioms.md |
| Axiom 8 — Emergence Criterion | 1.5_Axioms.md |
| Axiom 9 — Acyclic Emergence | 1.5_Axioms.md |

**Status:** Clean. All axioms are properly stated with no dependencies on higher constructs.

### A.9. Lemmas

| Lemma | Location | Status |
|-------|----------|--------|
| Lemma 1.1 — Binding Participation | 1.6_Lemmas.md | Clean |
| Lemma 1.2 — Ontological Identity Persistence | 1.6_Lemmas.md | Clean |
| Lemma 1.3 — Semantic Persistence | 1.6_Lemmas.md | Clean |
| Lemma 1.4 — Normative Representation | 1.6_Lemmas.md | Clean |
| Lemma 1.5 — Derived Semantic Influence | 1.6_Lemmas.md | Clean |
| Lemma 1.6 — Scoped Existence | 1.6_Lemmas.md | Clean |

**Status:** Clean. All lemmas follow from definitions and axioms.

### A.10. Theorems

| Theorem | Location | Status |
|---------|----------|--------|
| Theorem 1.1 — Cascade Elimination | 1.7_Theorems.md | Clean |
| Theorem 1.2 — Belief Independence | 1.7_Theorems.md | Clean |
| Theorem 1.3 — Scoped Referential Persistence | 1.7_Theorems.md | Clean |
| Theorem 1.4 — Identity Persistence | 1.7_Theorems.md | Clean |
| Theorem 1.5 — Semantic Identity Emergence | 1.7_Theorems.md | Clean |
| Theorem 1.6 — Scope-Relative Existence | 1.7_Theorems.md | Clean |
| Theorem 1.7 — Semantic Persistence | 1.7_Theorems.md | Clean |
| Theorem 1.8 — Scope Consistency | 1.7_Theorems.md | Clean |
| Theorem 1.9 — Interpretation Independence | 1.7_Theorems.md | Clean |
| Theorem 1.10 — Emergent Identity | 1.7_Theorems.md | Clean |
| Theorem 1.11 — Constituent Independence | 1.7_Theorems.md | Clean |
| Theorem 1.12 — Ontological Non-Reduction | 1.7_Theorems.md | Clean |

**Status:** Clean. All theorems are properly derived.

### A.11. Representation Principles

| Principle | Location |
|-----------|----------|
| Principle 1 — Entity Criterion | 1.4_Representation_Principles.md |
| Principle 2 — Binding Criterion | 1.4_Representation_Principles.md |
| Principle 3 — Normative Representation | 1.4_Representation_Principles.md |
| Principle 4 — Perspective Independence | 1.4_Representation_Principles.md |
| Principle 5 — Epistemic Limitation | 1.4_Representation_Principles.md |

**Status:** Clean.

### A.12. Binding Mathematical Framework

Chapter 2 establishes the complete binding function system:
- `Part: B → P(E)` — Def 2.11.1
- `σ: B → Σ` — Def 2.11.2
- `Roles: Σ → P(R)` — Def 2.11.3
- `α_b: Roles(σ(b)) → P(E)` — Def 2.11.4
- `ρ_b: Part(b) → P(Roles(σ(b)))` — Def 2.11.5
- `Card_σ: Roles(σ) → P(N)` — Def 2.11.6
- `π_b: K_b → V` — Def 2.11.7
- `Sc: B → S` — Def 2.11.8
- `Δ_B: B × S → I_T` — Def 2.11.9
- `V_B: B × S × T → {0,1}` — Def 2.11.10
- `Q_B: B × S × T → Q` — Def 2.11.11
- `BH: E × S → Seq(B)` — Def 2.11.12
- `C: P(B) × O × S × T → P(M)` — Def 2.11.13
- `M: O_t → O_{t+1}` — Def 2.11.15
- `Morphism composition` — Def 2.11.16

**Status:** Clean. All functions are defined, domain/codomain are specified, and dependency structure is established.

---

## B. Actual Issues Found

### ISSUE 1: Duplicate Definition Numbering — CRITICAL

**File:** 1.3_Derived_Definitions.md

**Problem:** Definition 1.15 appears twice. The file contains:
```
## Definition 1.15 (Role)        [FIRST OCCURRENCE - NO NUMBERED HEADER]

## Definition 1.15 (Role)        [SECOND OCCURRENCE - WITH NUMBERED HEADER]
```

The first occurrence (lines 127-172) has no `## Definition 1.15` header; the second (lines 128-172) has the header. This creates numbering ambiguity.

**Impact:** Low functional impact (the content is the same), but must be corrected before publication.

**Fix Required:** Remove the duplicate. The first occurrence should be retained as text content, and the second should be either removed or renumbered to 1.15.1 if a sub-definition is needed.

---

### ISSUE 2: Markdown Code Fence Pollution in Chapter 2 Files — MINOR

**Files affected:** 2.3_Binding_Signature.md, 2.4_Binding_Relization.md

**Problem:** Both files begin with an opening triple-backtick code fence `````markdown`` followed by a closing ````` `` and then the actual content starts again. This produces malformed Markdown with an empty code block.

**Example from 2.3:**
```
2: ````markdown
3: # 2.3 Binding Signature
4:
5: ## Definition 2.3 (Binding Signature)
...
400: ````
401: ````
```

**Impact:** Minor rendering issue. The content after the extra fence is still valid.

**Fix Required:** Remove the extraneous opening and closing fences in both files.

---

### ISSUE 3: Definition Numbering Gap — MINOR

**Files:** 1.3_Derived_Definitions.md, 1.3.1_Binding_Classification.md, 1.8_Entity_Classification.md

**Problem:** Chapter 1 has two independent numbering sequences:

1. **1.2_Primitive_Concepts.md** sequence: Definitions 1.3–1.6.1 (Ontological Identity through Ontology State)
2. **1.3_Derived_Definitions.md** sequence: Definitions 1.9–1.29 (skipping 1.7 and 1.8)

Then **1.3.1_Binding_Classification.md** starts with Definition 1.30, and **1.8_Entity_Classification.md** continues with Definitions 1.30–1.33.

This means:
- Definitions 1.7 and 1.8 do not exist in 1.3_Derived_Definitions.md (they appear in 1.2.1_Identity.md as Definitions 1.7 and 1.8)
- Definitions 1.30–1.33 appear in BOTH 1.3.1_Binding_Classification.md and 1.8_Entity_Classification.md with the SAME numbers

**Impact:** Cross-references by definition number are ambiguous across files. This is a documentation issue, not a mathematical issue.

**Fix Recommendation:** Either:
- (a) Use file-specific prefixes (e.g., Def 1.30 in 1.3.1 becomes Def 1.30a, and Def 1.30 in 1.8 becomes Def 1.30b)
- (b) Establish a single unified numbering scheme
- (c) Cross-reference by (file, definition name) rather than by number

---

### ISSUE 4: Theorem 1.1 Has No Statement — MINOR

**File:** 1.7_Theorems.md

**Problem:** Theorem 1.1 (Cascade Elimination) has no formal statement before its proof. The file goes directly from the header to the proof text.

**Current text:**
```
## Theorem 1.1 (Cascade Elimination)

Therefore, termination of a Binding does not by itself imply termination of the Semantic Identity previously associated with that Binding.

### Proof
```

The "Therefore" clause is a conclusion, not a statement.

**Fix Required:** Add the formal statement before the proof, e.g.:
```
## Theorem 1.1 (Cascade Elimination)

If an Entity is removed from a Scope, every Binding whose participation requirements require that Entity ceases to be valid within that Scope, while those Bindings may remain valid in other Scopes.

### Proof
```

---

### ISSUE 5: Semantic Identity Notation Inconsistency — MINOR

**Files:** Multiple (0.1_Notation.md, 1.2.1_Identity.md, 1.2.2_Interpretation.md, 1.2_Primitive_Concepts.md)

**Problem:** Two different notation styles are used for Semantic Identity:

1. **Notation style A** (in 0.1_Notation.md):
   ```
   SID(e, S, I) = I(e, S)
   ```
   where `I` is the Interpretation function.

2. **Notation style B** (in 1.2.1_Identity.md and 1.2_Primitive_Concepts.md):
   ```
   SID(e, S, I) = I(e, S)
   ```
   where `I` is also used as the Interpretation function.

3. **Notation style C** (in 1.2.2_Interpretation.md):
   ```
   I: E × S → SI
   ```
   where `I` (fraktur) is the set of Interpretations, mapping to Semantic Identities.

4. **Notation style D** (in 1.2_Primitive_Concepts.md):
   ```
   SID(e, S, I) = I(e, S)
   ```
   using `I` as Interpretation.

**Analysis:** The confusion arises because the Ontological Identity function is `I: E → I` and the Interpretation function is also called `I` in some files. Chapter 0 Notation uses `SID(e, S, I)` where the third parameter is Interpretation. Chapter 1 uses `SID(e, S, I)` with the same meaning. Chapter 1.2.2 uses `I` (fraktur) for the set of Interpretations and `I(e, S)` as the application.

**Impact:** Low — the meaning is consistent across all files, and context disambiguates. However, for formal clarity, the Interpretation function should be consistently named `Φ` or `I` with a different font, not reusing the Ontological Identity symbol `I`.

**Fix Recommendation:** Use `Φ` for the Interpretation function throughout to avoid confusion with the Ontological Identity function `I`. Update 0.1_Notation.md and all Chapter 1 files accordingly.

---

### ISSUE 6: Theorem 1.1 Conclusion Mirrors Lemma 1.3 — MINOR (POTENTIAL DUPLICATION)

**Files:** 1.6_Lemmas.md (Lemma 1.3) and 1.7_Theorems.md (Theorem 1.1)

**Problem:** Lemma 1.3 states:
> "The Semantic Identity of an Entity need not be determined solely by its currently active Bindings. Historical Bindings and Scope-dependent Interpretation may continue to contribute to Semantic Identity. Therefore, termination of a Binding does not by itself imply termination of the Semantic Identity previously associated with that Binding."

Theorem 1.1 is stated as a proof of the same conclusion.

**Analysis:** The content of Lemma 1.3 and the conclusion of Theorem 1.1 are the same. Lemma 1.3 proves it from definitions. Theorem 1.1 proves it from Axiom 4. This may be intentional (different proof paths), but the duplication of the conclusion is confusing.

**Fix Recommendation:** Restate Theorem 1.1 with its own formal conclusion distinct from Lemma 1.3, or merge the two.

---

### ISSUE 7: Missing Formal Treatment of Semantic Influence — OPEN QUESTION

**Files:** 1.3_Derived_Definitions.md (Def 1.29)

**Problem:** Definition 1.29 defines Semantic Influence as "the semantic effect attributable to Bindings, Binding Consequences, Morphisms, and their resulting Ontology States," but does not formalize the mechanism by which historical Bindings influence present Semantic Identity.

**Current status:** Semantic Influence is defined at a high level:
```
Semantic Influence → Semantic Interpretation → Semantic Identity
```
But the formal relationship between Binding History and current Interpretation is not given a function signature.

**Chapter 3 implication:** This is one of the explicit research questions for Chapter 3 (item 5 in the brief). The gap is acknowledged and Chapter 3 is the appropriate place to address it.

**No fix required now.** This is an open research question, not an inconsistency.

---

### ISSUE 8: Emergence Criterion Is Partially Formalized — OPEN QUESTION

**Files:** 1.3_Derived_Definitions.md (Def 1.28), 1.5_Axioms.md (Axiom 8)

**Problem:** The Emergence Criterion `EC(E', B', S) → {True, False}` is defined as a function but no actual conditions are given. Axiom 8 states "Not every collection of Entities gives rise to an Emergent Entity" and Axiom 9 states acyclic emergence, but the specific mathematical conditions for emergence are not provided.

**Current status:** Listed in README.md as "Open Research Question #1: Formal Emergence Criterion."

**No fix required now.** This is an acknowledged open research question.

---

### ISSUE 9: No General Ontology Schema Defined — OPEN QUESTION (CHAPTER 3 CANDIDATE)

**Files:** None

**Problem:** Binding Signature is fully defined for individual Bindings. A general Ontology-level Schema has NOT been formally defined.

**Status:** Explicitly identified in the research questions. Chapter 3 should investigate whether a general Ontology Schema is required and, if so, define it.

---

## C. Dependency Structure

```
PRIMITIVE OBJECTS
├── Entity (Def 1.1)
│   └── Ontological Identity (Def 1.3) — primitive, function I: E → I
│       └── Semantic Identity (Def 1.7) — derived, I(e, S)
│           └── Perceived Identity (Def 1.8) — derived
│       └── Ontology State (Def 1.6.1) — derived, O_t = (E_t, B_t)
│           └── History (Def 1.25) — derived, H = ⟨O_0, ..., O_n⟩
│           └── Process (Def 1.24) — derived
│           └── Event (Def 1.23) — derived
│       └── Emergence Criterion (Def 1.28) — derived
│           └── Emergent Entity (Def 1.31)
│           └── Organizational Structure (Def 1.28)
│       └── Entity State (open — Chapter 3)
│       └── Entity Consequences (open — Chapter 3)
│       └── Entity History (open — Chapter 3)
│       └── Entity Classification (Def 1.30–1.33)
│
└── Binding (Def 1.2)
    ├── Binding Signature (Def 2.3, Def 1.31)
    │   ├── Binding Type (Def 2.5, Def 1.30)
    │   ├── Roles (Def 1.15, Def 2.2.2)
    │   │   └── Role-to-Entity Assignment (Def 2.2.3, Def 2.11.4)
    │   │   └── Entity-to-Role Assignment (Def 2.2.5, Def 2.11.5)
    │   ├── Cardinality (Def 2.2.7)
    │   └── Binding Properties (Def 1.16, Def 2.6, Def 2.11.7)
    ├── Participant Set (Def 1.11, Def 2.2.1, Def 2.11.1)
    ├── Binding State (Def 1.18, Def 2.7, Def 2.11.11)
    ├── Binding Lifetime (Def 2.8)
    ├── Binding Validity (Def 1.20, Def 2.8.2, Def 2.11.10)
    ├── Binding Realization (Def 1.17, Def 2.4)
    ├── Binding History (Def 1.21, Def 2.11.12)
    ├── Binding Consequence (Def 1.26, Def 2.9)
    │   └── C: P(B) × O × S × T → P(M) (Def 2.11.13)
    └── Binding Composition (Def 2.12)

PRIMITIVE CONCEPTS
├── Ontological Identity (Def 1.3) — see above
├── Morphism (Def 1.4)
│   └── Ontology Transition (Def 1.10)
│   └── Process (Def 1.24)
│   └── Composition (Def 2.11.16, Def 2.12)
├── Scope (Def 1.5)
│   └── Scope-relative existence
│   └── Partial scopes
│   └── Scope projections (O_{t,S})
│   └── Historical/hypothetical scopes
└── Interpretation (Def 1.6, Def 1.9)
    └── Semantic Identity (via Interpretation)
    └── Perceived Identity (via observer-specific Interpretation)

AXIOMS (no dependencies on higher constructs)
├── Axiom 1 — Existence
├── Axiom 2 — Ontological Identity Preservation
├── Axiom 3 — Identity Non-Equivalence
├── Axiom 4 — Binding Dependency
├── Axiom 5 — Scoped Referential Validity
├── Axiom 6 — Scope Invariance
├── Axiom 7 — Ontological Preservation
├── Axiom 8 — Emergence Criterion
└── Axiom 9 — Acyclic Emergence
```

---

## D. Summary: What Chapter 3 Can Safely Build Upon

1. **Entity and Binding** as primitive ontological objects
2. **Ontological Identity** `I: E → I` as the identity function for Entities (injective)
3. **Ontology State** `O_t = (E_t, B_t)` as the fundamental state representation
4. **Morphism** `M_t: O_t → O_{t+1}` as the state transition mechanism
5. **Scope** `S ∈ S` as the evaluation domain
6. **Interpretation** as the mechanism for semantic assignment
7. **Semantic Identity** `SID(e, S, Φ) = Φ(e, S)` as derived identity
8. **Perceived Identity** as observer-specific Interpretation
9. **Binding** as typed ontological association with full mathematical structure (Signature, Roles, Participants, Properties, State, Lifetime, History, Consequences)
10. **Binding Composition** `C ⊆ B` as collective binding structure
11. **Binding Consequence** `C: P(B) × O × S × T → P(M)` as the mechanism from Bindings to Morphisms
12. **History** `H = ⟨O_0, O_1, ..., O_n⟩` as ordered state sequence
13. **Binding History** `BH: E × S → Seq(B)` as ordered binding sequence per Entity
14. **Ontology Transition** as valid Morphism application
15. **Emergence Criterion** `EC(E', B', S)` as the emergence function
16. **Emergent Entity** classification with preserved constituent identities
17. **All Axioms, Lemmas, and Theorems** of Chapters 1 and 2

---

## E. Issues Requiring Patches Before or During Chapter 3

| Issue | Priority | Action |
|-------|----------|--------|
| Duplicate Definition 1.15 | Medium | Fix numbering in 1.3_Derived_Definitions.md |
| Markdown fence pollution (2.3, 2.4) | Low | Remove extra fences |
| Definition numbering inconsistency | Low | Document cross-reference convention |
| Theorem 1.1 missing statement | Low | Add formal statement |
| Semantic Identity notation `I` vs `Φ` | Low | Standardize on `Φ` for Interpretation |
| Theorem 1.1 / Lemma 1.3 overlap | Low | Clarify or merge |
| Semantic Influence formalization | Chapter 3 | Address as part of Historical Influence (3.6) |
| Emergence Criterion formalization | Chapter 3+ | Address as open research |
| Ontology Schema | Chapter 3 | Investigate necessity, define if required |

---

## F. Verified Design Principles

The following principles are verified as mathematically consistent throughout Chapters 1 and 2:

1. Entity and Binding are the only primitive ontological objects
2. Ontological Identity belongs to Entities only (not Bindings)
3. Binding Instance distinction ≠ Ontological Identity
4. Scope does not modify Ontological Identity
5. Interpretation does not modify Ontological Identity
6. Semantic Identity and Perceived Identity are distinct from Ontological Identity
7. Participation ≠ Reference
8. Reflexive Bindings are valid
9. Entity may occupy multiple Roles in one Binding
10. Binding may have one or more distinct Entity participants
11. Binding Properties belong to Bindings unless explicitly transferred
12. Ontology State = instantiated configuration
13. Morphisms transform Ontology States
14. Binding Consequences induce/contribute to transitions (not direct mutation)
15. Emergent Entities possess their own Ontological Identities
16. Emergence does not merge or transfer constituent identities
17. Scope absence ≠ ontological termination
18. Representation ≠ Ontology

---

# Chapter 3 Design

## A. Design Principles for Chapter 3

Before designing the structure, the following principles are applied:

1. **Mathematical continuity**: Every definition in Chapter 3 must derive from Chapters 1 and 2. No new primitives are introduced without justification.
2. **Distinction preservation**: The critical distinctions (Entity ≠ Entity State, Binding ≠ Binding Instance, etc.) must be maintained.
3. **Incremental abstraction**: Chapter 3 moves from individual Binding mathematics to collective Ontology mathematics. The step must be justified, not assumed.
4. **No premature quantification**: Before introducing quantitative measures (e.g., "interaction strength"), the qualitative meaning must be established.
5. **Schema investigation**: The necessity of a general Ontology Schema must be determined, not assumed.

## B. Proposed Chapter 3 Structure

The 20 items in the original roadmap are analyzed, merged, renamed, or repositioned:

### Recommended Section Structure

| # | Title | Type | Purpose | Dependencies |
|---|-------|------|---------|-------------|
| 3.1 | Ontology State Space | Definition | Define the mathematical space of valid Ontology States. Formalize the state space Ω and valid state predicate. Distinguish O_t as snapshot from Ω as space. | Def 1.6.1, Def 1.10 |
| 3.2 | Entity State | Definition | Distinguish Entity State from Ontological Identity. Entity State is the semantic condition of an Entity within an Ontology State, influenced by participation and consequences. | O_t, Part(b), BH(e,S), C |
| 3.3 | Entity Consequences | Definition | Formalize consequences that apply specifically to an Entity (not to the Ontology as a whole). Distinguish from Binding Consequences. | Entity State, C |
| 3.4 | Entity History | Observation | Represent how an Entity's present semantic condition is influenced by its Binding History. Clarify that History is represented but is not part of Ontological Identity. | BH(e,S), Entity State |
| 3.5 | Historical Influence | Definition | Formalize the mechanism by which Binding History influences current Interpretation without modifying Ontological Identity. | Entity History, Interpretation |
| 3.6 | Entity–Entity Interaction | Definition | Represent interaction as a derived structure arising from Bindings in which multiple Entities participate. Interaction is not a primitive; it is a consequence of binding structure. | Binding Composition, Shared Participant |
| 3.7 | Interaction Classification | Observation | Investigate whether interactions can be meaningfully classified. Distinguish between interaction at the Binding level vs semantic interaction level. Do NOT introduce numerical strength without formal justification. | Entity–Entity Interaction |
| 3.8 | Cross-Scope Interaction | Definition | Address the question: Can an Entity interact semantically with a referent that does NOT exist in its evaluated objective Scope? Formalize perceived/representational interaction vs ontological participation. | Scope, Interpretation, Reference |
| 3.9 | Scope-Restricted Entities | Definition | Formalize an Entity whose existence is restricted to a Scope. Distinguish ontological existence from scope visibility. | Scope, Exists(e,S) |
| 3.10 | Perceived Existence and Objective Existence | Definition | Distinguish: Ontological Existence, Scope Visibility, Accessibility, Perceived Existence, Semantic Interpretation. | Scope, Interpretation |
| 3.11 | Representation vs Ontology | Observation | Formalize the distinction between representation structures and the underlying Ontology. Address the question of how multiple representations relate to one Ontology. | Representation Principles |
| 3.12 | Ontology Schema | Definition (conditional) | Investigate whether a general Ontology Schema is required. Define it only if necessary. The schema should specify Entity specifications, Binding Types, structural constraints, and validity conditions at the Ontology level. | O_t, σ, Structural Constraints |
| 3.13 | Ontology Constraints | Definition | Define constraints that apply to the Ontology as a whole (not just to individual Bindings). Distinguish from Structural Constraints at the Binding level. | Ontology Schema (if defined) |
| 3.14 | Ontology Invariants | Theorem/Lemma | Establish the invariants that must hold across valid ontological evolution. These are derived from the Axioms but stated at the Ontology level. | Axioms 1–9, Ontology Constraints |
| 3.15 | Ontology Composition | Definition | Define how multiple Ontological structures can be composed. Address partial Ontologies and projections. | O_t, Composition, Scope |

### Items Merged or Repositioned

| Original Item | Disposition | Reason |
|---|---|---|
| 3.2 Entity State Space | Merged into 3.1 | Entity State is the restriction of Ontology State to one Entity. Keeping it in 3.1 is cleaner. |
| 3.3 Entity Consequences | Kept as 3.3 | Distinct from Binding Consequences |
| 3.4 Entity History | Kept as 3.4 | Builds on BH(e,S) from Chapter 2 |
| 3.5 Historical Influence | Kept as 3.5 | Addresses the key research question |
| 3.6 Entity–Entity Interaction | Kept as 3.6 | New construct, builds on Binding Composition |
| 3.7 Interaction Structure | Merged into 3.7 | "Structure" is redundant with "Classification" |
| 3.8 Strong and Weak Interaction | Merged into 3.7 | Must determine if classification is meaningful before naming |
| 3.9 Interaction Influence | Merged into 3.6 | Part of the interaction definition |
| 3.10 Scope-Restricted Entities | Kept as 3.9 | Directly addresses research question 9 |
| 3.11 Objective Existence | Kept as 3.10 | Directly addresses research question 10 |
| 3.12 Perceived Scope | Merged into 3.10 | Part of the existence distinction |
| 3.13 Perceived Existence | Merged into 3.10 | Part of the existence distinction |
| 3.14 Cross-Scope Interaction | Kept as 3.8 | Directly addresses research question 11 |
| 3.15 Representation vs Ontology | Kept as 3.11 | Directly addresses research question 14 |
| 3.16 Ontological Projection | Merged into 3.15 | Part of Ontology Composition |
| 3.17 Ontological Composition | Kept as 3.15 | Directly addresses research question 16 |
| 3.18 Ontology Constraints | Kept as 3.13 | Directly addresses research question 17 |
| 3.19 Ontology Invariants | Kept as 3.14 | Directly addresses research question 18 |
| 3.20 Ontology Mathematics (as structure) | Covered by 3.1 | The opening section |

### Items Moved to Later Chapters

| Item | Destination | Reason |
|---|---|---|
| Morphisms (as morphisms between Ontologies) | Chapter 4 | Chapter 4 is titled "Morphisms" — the Ontology-morphism connection belongs there |
| Semantic Reasoning | Chapter 5 | Chapter 5 is titled "Semantic Reasoning" — deeper semantic analysis belongs there |
| Nested Emergence | Chapter 3+ or Chapter 5 | Acknowledged as open research; may need its own section in a future revision |

### Items Reclassified

| Original | New Type | Reason |
|---|---|---|
| 3.7 Interaction Classification | Observation | We must observe whether classification is meaningful before asserting definitions |
| 3.11 Representation vs Ontology | Observation | This is an application of Representation Principles from Chapter 1, not a new definition |

### Items NOT Included (Premature or Unnecessary)

| Item | Reason |
|---|---|
| Numerical "interaction strength" | No qualitative foundation established. Would be mathematically elegant but semantically unjustified. |
| Ontology as a category | Premature abstraction. The set-based framework is sufficient for Chapter 3. |
| General "Entity Property" system | Chapter 2 explicitly states Binding Properties do not automatically become Entity Properties. A general Entity Property system would need its own foundation. |

## C. Schema Question Conclusion

A general **Ontology Schema** IS required in Chapter 3, but must be carefully defined to avoid confusion with Binding Signature.

**Recommended definition:**
An Ontology Schema S specifies the structural requirements that an Ontology State O_t must satisfy. S constrains:
- Which Entity types may exist
- Which Binding Types may be realized
- How Entities and Bindings may combine
- Which Structural Constraints apply at the Ontology level

**Notation:**
- `O_t ⊨ S` means "Ontology State O_t satisfies Schema S" (only after S is defined)
- This is analogous to Binding Signature specifying Binding validity, but at the Ontology level

**Relationship to existing constructs:**
- Binding Signature specifies Binding-level structural validity
- Ontology Schema specifies Ontology-level structural validity
- They are at different abstraction levels, not competing concepts

## D. Chapter 3 Dependency Map

```
3.1 Ontology State Space
├── depends on: O_t = (E_t, B_t) [Def 1.6.1]
├── depends on: Ontology Transition [Def 1.10]
└── provides foundation for: all subsequent sections

3.2 Entity State
├── depends on: 3.1 (Ontology State Space)
├── depends on: Part(b) [Def 2.11.1]
├── depends on: BH(e,S) [Def 2.11.12]
├── depends on: C [Def 2.11.13]
└── distinguishes from: Ontological Identity [Def 1.3]

3.3 Entity Consequences
├── depends on: 3.2 (Entity State)
├── depends on: C [Def 2.11.13]
└── distinguishes from: Binding Consequences [Def 2.9]

3.4 Entity History
├── depends on: BH(e,S) [Def 2.11.12]
├── depends on: 3.2 (Entity State)
└── observation: History ≠ Ontological Identity

3.5 Historical Influence
├── depends on: 3.4 (Entity History)
├── depends on: Interpretation [Def 1.6]
└── addresses: research question 5

3.6 Entity–Entity Interaction
├── depends on: Binding Composition [Def 2.12]
├── depends on: Shared Participant [Def 2.12.2]
└── derives from: Bindings with shared participants

3.7 Interaction Classification
├── depends on: 3.6 (Entity–Entity Interaction)
└── type: Observation (determines if classification is meaningful)

3.8 Cross-Scope Interaction
├── depends on: Scope [Def 1.5]
├── depends on: Interpretation [Def 1.6]
├── depends on: Reference vs Participation [Def 2.2.11]
└── addresses: research question 11

3.9 Scope-Restricted Entities
├── depends on: Scope [Def 1.5]
├── depends on: Exists(e, S)
└── distinguishes from: ontological existence

3.10 Perceived vs Objective Existence
├── depends on: 3.9 (Scope-Restricted Entities)
├── depends on: Interpretation [Def 1.6]
└── addresses: research question 10

3.11 Representation vs Ontology
├── depends on: Representation Principles [1.4]
├── depends on: 3.1 (Ontology State Space)
└── addresses: research question 14

3.12 Ontology Schema (conditional)
├── depends on: 3.1 (Ontology State Space)
├── depends on: Binding Signature [Def 2.3]
├── depends on: Structural Constraints [Def 1.14]
└── conditional: defined only if necessary

3.13 Ontology Constraints
├── depends on: 3.12 (Ontology Schema, if defined)
└── derives from: Axioms 1–9

3.14 Ontology Invariants
├── depends on: 3.13 (Ontology Constraints)
├── depends on: Axioms 1–9
└── type: Theorem/Lemma

3.15 Ontology Composition
├── depends on: 3.1 (Ontology State Space)
├── depends on: Composition [Def 1.13]
├── depends on: Scope [Def 1.5]
└── addresses: research question 15, 16
```

## E. Sections NOT Recommended for Chapter 3

The following items from the original 20-item roadmap are **NOT recommended** for Chapter 3 at this stage:

1. **Ontology Morphisms** — Belongs in Chapter 4 (titled "Morphisms"). The relationship between Ontology-level structure and morphisms between Ontologies should be developed there.

2. **Nested Emergence** — Listed in README.md as open research. The Emergence Criterion itself is not fully formalized. Nested emergence requires the base criterion to be resolved first.

3. **Numerical Interaction Strength** — No qualitative foundation. The research question explicitly warns against introducing numerical strength merely for mathematical elegance. Must first establish what "strength" means semantically.

4. **General Entity Property System** — Binding Properties do not automatically become Entity Properties. A general Entity Property system would need its own definitional foundation, likely in a future chapter on Entity-level structures.

5. **Category-theoretic Ontology** — Premature abstraction. The set-based framework with O_t = (E_t, B_t) is sufficient and more accessible. Category-theoretic treatment could be a future chapter or appendix.

---

## F. Final Chapter 3 Section List

**CHAPTER 3 — Ontology Mathematics**

**3.1** Ontology State Space — *Definition*
**3.2** Entity State — *Definition*
**3.3** Entity Consequences — *Definition*
**3.4** Entity History — *Observation*
**3.5** Historical Influence — *Definition*
**3.6** Entity–Entity Interaction — *Definition*
**3.7** Interaction Classification — *Observation*
**3.8** Cross-Scope Interaction — *Definition*
**3.9** Scope-Restricted Entities — *Definition*
**3.10** Perceived Existence and Objective Existence — *Definition*
**3.11** Representation versus Ontology — *Observation*
**3.12** Ontology Schema — *Definition (conditional)*
**3.13** Ontology Constraints — *Definition*
**3.14** Ontology Invariants — *Theorem / Lemma*
**3.15** Ontology Composition — *Definition*

**Total: 15 sections** (reduced from 20, through principled merging and repositioning)
