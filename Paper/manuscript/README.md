# SOF Knowledge & Software Factory Manuscript (Multi-Venue Suite)

**Authors:**
- **Sai Rishi Gangarapu** — PES University (`sairishigangarapu@gmail.com`)
- **Narendra Kanchi** — PES University (`kanchinarendra07@gmail.com`)

## Shared Architecture (Zero Duplication)
All four venue targets share the exact same canonical paper body ([`body.tex`](body.tex)) and bibliography ([`references.bib`](references.bib)). Edit `body.tex` once to update every venue target automatically.

| File | Target Venues | Document Class / Style |
| :--- | :--- | :--- |
| `main.tex` | **arXiv / Technical Report Preprint** | `article` (11pt, A4, clean preprint) |
| `main_acm.tex` | **ACM (ICSE, FSE, OOPSLA, POPL, SIGMOD)** | `acmart` (`sigconf`; add `review,anonymous` for double-blind) |
| `main_ieee.tex` | **IEEE (ICSE-IEEE, ASE, ICDE, IEEE S&P)** | `IEEEtran` (`conference`) |
| `main_neurips.tex` | **ML/AI (NeurIPS, ICLR, ICML, AAAI)** | `article` + `neurips_2025` (`[preprint]`; remove `[preprint]` for anonymous review) |

## Building on Overleaf or Local TeX Live
Upload `body.tex`, `references.bib`, and the desired `main*.tex` wrapper to Overleaf (for `main_neurips.tex`, also include the official `neurips_2025.sty` / `neurips_2026.sty` from the conference style kit).

Locally:
```bash
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
# or swap main.tex for main_acm.tex / main_ieee.tex / main_neurips.tex
```

## Reproducing Artifacts Cited in the Paper
1. **Lean 4 Proofs (Section 5):** `cd ../../formal_lean && lake build`
2. **Conformance Tests (Section 6):** `PYTHONPATH=../../implementation pytest -v ../../implementation/tests/test_conformance.py`
3. **Benchmarks (Section 6):** `PYTHONPATH=../../implementation python3 ../../implementation/benchmarks/run_benchmarks.py`
