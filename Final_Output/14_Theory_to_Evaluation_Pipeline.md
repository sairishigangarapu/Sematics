# SOF Full Pipeline — THEORY → APPLICATION → VALIDATION → IMPLEMENTATION → EVALUATION

```
┌─────────────── FROZEN THEORY (Chs 0–6) ────────────────┐
│ primitives → configuration → binding machinery → scope │
│ → state dynamics/emergence → morphism theory → semantics│
│ → reasoning → judgement → meta-boundaries               │
└───────────────┬─────────────────────────────────────────┘
                ↓ only representation flows out
        APPLICATION (Ch 7)
        CS-1..12 sheets; 16 cases; boundary discipline;
        underdetermination explicit per case
                ↓ cases become fixtures
        VERIFICATION (Ch 8)
        Conf_* predicates (8 conformance layers)
        rejection tests · identity/scope/history/morphism procedures
        property tests (I-registry instances) · counterexample
        procedure · proof registry (inherited from audit)
                ↓ verified machinery specified
        IMPLEMENTATION (Ch 9)
        OID/PK separation · gate-implemented morphism engine
        scope/state/history engines · interpretation layer
        (deterministic/rule/learned — all typed)
        reasoning engine · provenance stack
        neutral storage · reference architecture · conformance
                ↓ running system
        EVALUATION (Ch 10)
        BM-1..8 vs baselines · metrics · ablations
        (theory-predicted degradation as ground truth)
        error taxonomy (8 classes) · case studies ·
        reproducibility bundles · limitations recorded
                ↓ analyze → refine?
        VERSIONING GATE
        proposed change → extension register → adversarial audit
        re-run → SOF v2 (only sanctioned re-entry into THEORY)
```

**The five non-collapse laws (enforced at every arrow):**

| Law | Formal guard |
|---|---|
| application ≠ proof | Ch 7 §7.13 / 6.20 |
| proof ≠ implementation | Ch 8 §8.15 / V8.2's scope |
| implementation ≠ ontology | Ch 9 §9.1/§9.17 / 6.21 |
| empirical result ≠ theorem | Ch 10 §10.1 |
| benchmark result ≠ universal claim | Ch 10 §10.5/§10.10 |

An arrow's destination never redefines its source. Violations of any law route to: rejection (Ch 8), non-adoption (Ch 9 conformance), or the extension register + versioning (Ch 10) — never to a silent edit of Chapters 0–6.
