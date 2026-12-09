# Mixed-Strategy Nash Equilibrium in Fast Bowling: Full vs. Short Deliveries

**Authors (Group 06):** Aditi Choudhary (`B25059`), Kushal Juneja (`B25079`), Ayush Anand (`B25173`)  
**Faculty Guide:** Prof. Sumit Sarkar (Game Theory, XLRI)

Replication package and formal proofs for the MBA Game Theory term paper examining fast bowlers' length choices (**Full** vs. **Short**) against batters' footwork (**Front foot** vs. **Back foot**) as a simultaneous-move zero-sum game.

## Repository Contents

| Path | Description |
|---|---|
| `paper/Gr06-GTMBJ25-TermPaper.pdf` | Compiled 4-page print-ready MBA term paper (3-page algebraic model, solution & figures + 1-page empirical appendix with QR code) |
| `paper/Gr06-GTMBJ25-TermPaper.typ` | Typst source file for the paper |
| `lean/BowlingMSNE.lean` | Standalone Lean 4 formal verification of Results 1–4 (zero external dependencies, zero calculus, zero `sorry`) |
| `analysis/simple_msne_analysis.py` | Pure-Python empirical analysis using only averages, percentages, and standard two-sample $z$-tests |
| `analysis/make_figures.py` | Pure-Python generator for the black-and-white vector SVG figures (`paper/fig_game_tree.svg`, `paper/fig_theory.svg`, `paper/fig_empirical.svg`) |
| `cleaned_txt/` | Cleaned ESPNcricinfo ball-by-ball commentary for 18 international Test matches (34,464 deliveries) |

## Quick Reproduction

### 1. Run the Empirical Analysis (Python 3, standard library only)
```bash
python3 analysis/simple_msne_analysis.py
```

### 2. Verify All Mathematical Theorems in Lean 4
```bash
lean lean/BowlingMSNE.lean
```
*(Verified cleanly with Lean 4.36.0 — exit code 0, zero warnings, zero `sorry`.)*

### 3. Recompile the Paper PDF (Typst)
```bash
typst compile --root . paper/Gr06-GTMBJ25-TermPaper.typ paper/Gr06-GTMBJ25-TermPaper.pdf
```
