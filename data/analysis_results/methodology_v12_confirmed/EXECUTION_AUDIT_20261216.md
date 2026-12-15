# Confirmed-input 37-pair exploratory analysis audit

Execution recorded at **2026-12-16T00:29:41.704685+09:00 (JST)**.

- Repository branch: `research/acquisition-qa-r142`.
- Workflow run: https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/49576329894
- Downloadable workflow artifact: `methodology-input-audit`, artifact ID `16897098983` (contains full 37-row results CSV and JSON summaries).
- Successful exploratory analyses: **37/37**; skipped **0**.
- Observations: **5,017**; confirmed input catalog: **37** batch records, **51** manifest candidates.
- Models: **35** national time-series OLS-HAC, **2** regional/month fixed effects with regional-cluster SE.
- Statistical family counts: 9 A/weekly HAC, 11 A/monthly HAC, 15 B/monthly HAC, 2 A/monthly TWFE.
- Exploratory post-hoc BH-FDR q<0.05: **13/37**. This is **not** a preregistered confirmatory claim.
- Every result: `EXPLORATORY_HOLD`, formal paper adoption **NONE**.

## Input identifiers and QA

| Source | Git blob SHA |
|---|---|
| `data/analysis_confirmed/README.md` | `638e2e41e2b81ebd5b1493116ae55d073559312a` |
| `data/analysis_confirmed/observations.csv` | `19528b388c4852c18713e4a005a7b56205712212` |
| `data/analysis_confirmed/batch.csv` | `eedd3f62c3df75daa73a9b25293786ab2b060b29` |
| `data/analysis_confirmed/manifest.csv` | `4b49f016db150127c632009767d136ef569d72ac` |

Code: `scripts/methodology_v12_confirmed_batch.py` (blob `514fff59895e725f1f2003a0ae2151cc60f5065c`).
Input cardinalities, candidate-ID mapping, per-candidate counts, duplicate region-period keys, time continuity and COVID case reporting cutoffs were checked. All 37 pairs passed the program's calculation gates.

## Examples for further quality review (NOT journal-ready)

The exploratory q values refer to **regression slope tests**, not a separately fitted test of Pearson r.

| Candidate | X / Y | n | Pearson r | Exploratory q |
|---|---|---:|---:|---:|
| 498 | E00-8 / H01-1 | 31 | +0.8214 | 4.33e-7 |
| 480 | E00-7 / C04-9 | 31 | -0.7226 | 3.10e-10 |
| 49 | P01-2 / C04-9 | 36 | -0.6806 | 6.20e-10 |
| 3 | P01-2 / E00-7 | 137 | +0.5664 | 1.60e-4 |
| 430 | E00-1 / C04-9 | 31 | -0.0002 | 0.999 |
| 17 | P01-2 / H01-1 | 36 | -0.0073 | 0.973 |
| 4 | P01-2 / E00-8 | 137 | -0.0260 | 0.870 |

## Restrictions

1. This directory contains *confirmed analysis inputs*, not formally PASS-approved outcome evidence.
2. Observational associations do not establish causal policy effects.
3. Time trends, seasonality, confounding, endogenous policy adoption and reporting-regime changes require independent sensitivity analyses.
4. `E00-8` / `H01-1` may contain a subset/whole definitional overlap; correlation should not be interpreted as independent substantive evidence without checking underlying definitions.
5. Lack of correlation does not demonstrate statistical equivalence or zero effect.
6. The BH-FDR families were formed for exploratory reporting; they are not retrospectively upgraded to preregistered families.
7. Keep all official 109-item source QA decisions and HOLD statuses unchanged; full machine-readable outputs remain in the referenced Actions artifact.
