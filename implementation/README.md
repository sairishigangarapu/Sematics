# SOF Minimal Semantic Kernel — Reference Implementation & Benchmarks

Lightweight, zero-dependency Python 3.12 reference implementation of the **SOF v1 Minimal Semantic Kernel** (`Paper/01_Minimal_Executable_Kernel.md`) and **Knowledge & Software Factory** instantiation (`Paper/03_Factory_Parameter_Instantiation.md`).

## Package Layout

- `sof_kernel/types.py` — `OID`, `Entity`, `BindingSignature`, `Binding`, `Scope`, `PerceivedReferent`, `ProposedTransition`, `MorphismEvent`, `JudgementOutcome`, `ProvenanceNode`.
- `sof_kernel/kernel.py` — `SOFKernel` enforcing `Conf_E`, `Conf_B`, `Conf_S`, `Conf_O`, `Conf_H`, `Conf_M` (Morphism Gate + append-only `BH` + `V-H3` replay parity) and `ReadOnlyStateView`.
- `sof_kernel/interpretation.py` — Read-only typed `PhiParameters`, `PhiFactory`, and 6-outcome `evaluate_judgement` (`TRUE`, `FALSE`, `UNKNOWN`, `INSUFFICIENT`, `CONFLICTED`, `UNSCOPED`).
- `sof_kernel/factory.py` — `create_factory_kernel`, cycle-guarded `LambdaFactory`, domain-scoped `ECService`, and `SoftwareFactoryAgentGate`.
- `sof_kernel/conformance.py` — Chapter 8 mechanical conformance verifier (`verify_all_conformance`).
- `tests/test_conformance.py` — Chapter 8 §8.2–8.3 rejection tests, 6-outcome tests, and replay parity tests.
- `benchmarks/` — Comparative harness (`BM-1`–`BM-5`) against `NaiveRAGBaseline` and `ScopedFilterBaseline`.

## Running Tests & Benchmarks

```bash
# Run Chapter 8 conformance & rejection test suite
PYTHONPATH=implementation pytest -v implementation/tests/test_conformance.py

# Run reproducible empirical benchmarks (writes benchmarks/results/)
PYTHONPATH=implementation python3 implementation/benchmarks/run_benchmarks.py
```
