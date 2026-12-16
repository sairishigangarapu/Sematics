# SOF Knowledge & Software Factory Manuscript

**Published Preprint (alphaXiv):** https://www.alphaxiv.org/abs/2612.formal-semantic-kernel-ai-factories

**Authors:**
- **Sai Rishi Gangarapu** — PES University (`sairishigangarapu@gmail.com`)
- **Narendra Kanchi** — PES University (`kanchinarendra07@gmail.com`)

## Canonical Files
- [`main.pdf`](main.pdf) — Compiled preprint PDF
- [`main.tex`](main.tex) — Preprint LaTeX wrapper
- [`body.tex`](body.tex) — Paper body (Sections 1–8)
- [`references.bib`](references.bib) — Complete BibTeX bibliography

## Building the PDF
```bash
tectonic main.tex
# or: pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

## Reproducing Artifacts Cited in the Paper
1. **Lean 4 Proofs (Section 5):** `cd ../../formal_lean && lake build`
2. **Conformance Tests (Section 6):** `PYTHONPATH=../../implementation pytest -v ../../implementation/tests/test_conformance.py`
3. **Benchmarks (Section 6):** `PYTHONPATH=../../implementation python3 ../../implementation/benchmarks/run_benchmarks.py`
