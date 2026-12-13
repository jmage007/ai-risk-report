# The Dangers of Unregulated AI — Project Report

A complete IEEE two-column (`IEEEtran`) project report plus the code that
produces every figure. The report meets the rubric: it has **Abstract,
Introduction, Technique, Results, Conclusion, and References**, uses
real simulation results, and the figures use large fonts and distinct
markers per series.

## Repository layout

```
ai-risk-report/
├── README.md                  <- this file
├── report/
│   ├── main.tex               <- the full IEEE report (compile this)
│   ├── references.bib         <- bibliography
│   └── data/                  <- CSVs produced by the code (figures read these)
│       ├── misinformation.csv
│       ├── bias.csv
│       └── incidents.csv
└── code/                      <- the "coding" submission (stdlib-only Python)
    ├── sim_misinformation.py  <- Model 1: misinformation cascade  -> Figs. 1, 2
    ├── sim_bias_feedback.py   <- Model 2: bias feedback loop       -> Fig. 3
    ├── analyze_incidents.py   <- incident-trend analysis           -> Fig. 4
    └── sweep_beta.py          <- Model 1 sensitivity sweep         -> Fig. 5
```

## How to reproduce

### 1. Generate the data (no third-party packages required)

```bash
cd code
python3 sim_misinformation.py
python3 sim_bias_feedback.py
python3 analyze_incidents.py
python3 sweep_beta.py
```

Each script prints its headline numbers and writes a CSV into
`report/data/`. All randomness is seeded, so results are deterministic.

### 2. Build the PDF

**Option A — Overleaf (recommended, matches the prompt):**
1. Create a new project and upload the whole `report/` folder
   (`main.tex`, `references.bib`, and the `data/` directory).
2. Set the compiler to **pdfLaTeX** (Menu → Compiler).
3. Compile. Overleaf runs BibTeX automatically; if references show as
   `[?]`, press *Recompile* once more.

**Option B — Local LaTeX (TeX Live / MiKTeX):**
```bash
cd report
pdflatex main.tex
bibtex  main
pdflatex main.tex
pdflatex main.tex
```

The result is `report/main.pdf`.

## What the models show

| Metric                          | Unregulated | Regulated |
|---------------------------------|-------------|-----------|
| Peak active misinfo spreaders   | 74.4%       | 7.6%      |
| Final network reach             | 100%        | 46%       |
| Selection-rate bias gap         | ~0.04       | ~0.00     |

Fastest-growing incident category: **Misinformation, 9.2×**.

## Notes on the data

- The two simulations generate their own data; the numbers are real
  outputs of the models.
- The incident counts in `analyze_incidents.py` are **illustrative
  course-report figures** chosen to show trend and distribution. For
  any external use, replace the `RAW` table with sourced values (e.g.
  from the AI Incident Database) — the rest of the pipeline is unchanged.

## Required submissions (per the prompt)

1. **PDF report** — `report/main.pdf` (produced by the build step above;
   ≥ 6 pages in two-column format).
2. **Coding** — the three scripts in `code/`.
