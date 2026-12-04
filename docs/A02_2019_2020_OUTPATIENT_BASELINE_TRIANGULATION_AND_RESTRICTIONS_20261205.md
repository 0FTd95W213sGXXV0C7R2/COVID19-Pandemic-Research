> **後続監査による状態更新（2026-12-05T00:42:09+09:00 JST）**：この文書の2019/2020年G4「原CSV未取得」「47都道府県合計HOLD」は当時の履歴であり、後にGitHub Actionsで原本が回収され、両年の47都道府県加算が全国総数と完全一致することを確認済み。2019–2024年の6年・47地域の算術検証も全年度PASS。詳細： [A02 6年・47都道府県一次資料監査](A02_2019_2024_SIX_YEAR_PREFECTURE_PANEL_VERIFICATION_20261205.md)。ただし、経年の定義同等性・報告完全性・因果推論は引き続きHOLD。過去の試行履歴を保持するため本文は改変しない。

# A02 — 2019–2020 official daily outpatient baseline, source triangulation, and 2020 regional gate

Recorded 2026-12-05T00:22:34.812+09:00 (JST). This is a new comparison; prior 2021–2024 regional 524-row verification is not repeated.

## Primary report evidence and derived calculations

Official source: MHLW, **令和２年病院報告 概況**, section （2）/表2, https://www.mhlw.go.jp/toukei/saikin/hw/iryosd/20/dl/03byouin02.pdf#page=2 . PDF extracted text inspected using web open; web PDF screenshot request failed, so no independent visual page audit is claimed.

| Official reported 1-day average (persons; rounded) | 2019 | 2020 | Change/person per day | Published change | Direct calculated change |
|---|---:|---:|---:|---:|---:|
| 総数 | 1,324,829 | 1,193,205 | -131,624 | -9.9% | -9.935% |
| 一般病院 | 1,266,423 | 1,137,508 | -128,915 | -10.2% | -10.179% |
| 精神科病院 | 58,405 | 55,697 | -2,708 | -4.6% | -4.637% |

- For 2019, rounded psychiatric + general daily means = 1,324,828, **one less** than published rounded overall daily mean 1,324,829; summands are separately rounded and **must not** be forced to add by altering official source figures.
- For 2020, the two rounded subtype figures sum exactly to the reported total (1,193,205).
- 2020 official annual `外来患者延数` exact total from [Z5, ID 0004045387](https://www.e-stat.go.jp/dbview?sid=0004045387): **436,713,058**. The reported rounded daily mean 1,193,205 × 366 days = 436713030, differing by only **28**, consistent with rounding; original daily exact mean is 1193205.076503.
- 2019 exact annual count is **not** established by these rounded daily means. The 2024-edition Z5 covers 1984, 1987, 1990, 1993, 1996, 1999, 2002, 2005, 2008, 2011, 2014, 2017, 2020, 2023, 2024. Thus do NOT assert Z5 contains 2019 or implies continuous annual coverage.

## JPSRE reproducibility and statistical-data access gate

- JPSRE v20 `getStatsData` ID `0004045387`, filters `cdTab=240;cdCat01=100;cdArea=00000`: 15/15 complete, SHA256 `63aa737626a628a392c528438b9eb35fc6fa24ed57e35322f90c5288acb39aed` at 2026-12-05T00:20:05.461+09:00.
- JPSRE v19 same e-Stat table and filters: 15/15 complete, SHA256 `bc7068f458212a0c0c6eaee8f064f3e6df9af8dcf3bbecd3112fe162bf9859e3` at 2026-12-05T00:20:07.452+09:00. The 15 VALUE items match **exactly**; hashes differ because API envelopes / parameters differ. These are **two retrieval clients of the same government source, not independent underlying observations**.
- JPSRE v20 `getDataCatalog(resourceId=000032191427, limit=5)` produced upstream STATUS 1, zero matches, 2026-12-05T00:20:20.833+09:00. This filter result does **not** overturn the previously completed 2020 annual catalogue inventory, which located G4 file `statInfId=000032191427` at https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032191427&fileKind=1 . Direct web URL returned an internal tool error and local file download failed due DNS resolution. No source bytes available: **47-prefecture 2020 summation HOLD**.
- JPSRE v21 PDF Experiment supports a different fixed e-Stat PDF only; not an appropriate tool for this G4 CSV. No source-equivalence test possible from that PDF.

## Sider Scholar literature architecture: do not conflate measures

1. **Makiyama et al. (2021)**, *Trends in Healthcare Access in Japan during the First Wave of the COVID-19 Pandemic, up to June 2020*, DOI https://doi.org/10.3390/ijerph18063271 , PubMed/PMC https://pmc.ncbi.nlm.nih.gov/articles/PMC8004161/ ; Sider Scholar abstract inspected this session. Uses MHLW **Hospital Report monthly** aggregate data (Dec 2010–June 2020) and quasi-Poisson regression. The abstract reports decline in general hospital outpatient visits during the first wave and discusses changes in hospitalizations/psychiatric lengths of stay. **Same reporting source family** as A02; useful as methodological precedent and research interpretation, **not independent original-data replication**.
2. **Machida et al. (2023)**, *Research note: changes in the number of outpatient visits in Japan during the COVID-19 pandemic*, DOI https://doi.org/10.1186/s13104-023-06336-9 , PMC https://pmc.ncbi.nlm.nih.gov/articles/PMC10158698/ ; Sider Scholar PubMed abstract inspected this session. Uses **National Database of Health Insurance Claims**, not hospital-only Hospital Report: per-million-population outpatient claims decreased **9.98%** in 2020 vs 2019. Possible mechanisms named: less incident disease, lower visit frequency, or both. The numerical similarity of -9.98% with published Hospital Report -9.9% is **not** a direct estimate replication: numerator, denominator, population and measure are not harmonized.

## Ethical interpretation and quality gates

Observational source fact: hospital outpatient visits per reported day dropped in 2020 vs 2019. Hypotheses only: reduced access, unmet care, disadvantaged groups, COVID-specific causal contribution or geographic inequality. The report is not enough to resolve changes in incidence, need, capacity, clinical outcomes or equity. The 2020 MHLW footnote notes **June and July 2020**, Kumamoto 球磨医療圏 one hospital affected by July 2020 heavy rainfall and counted only reported patient volumes.

**Status:** `DAILY_BASELINE_2019_2020_CONFIRMED`; `Z5_NATIONAL_2020_CONFIRMED`; `2020_PREF_G4_SOURCE_NOT_CAPTURED`; `2019_ANNUAL_EXACT_NOT_CAPTURED`; `COMPARABILITY_HOLD`; `CAUSAL_INFERENCE_NOT_ESTABLISHED`.

Machine-readable audit: [A02_2019_2020_HOSPITAL_DAILY_BASELINE_AND_ROUNDOFF_AUDIT_20261205.json](../data/A02_2019_2020_HOSPITAL_DAILY_BASELINE_AND_ROUNDOFF_AUDIT_20261205.json). Previous 2021–2024 regional CSV: [A02_2021_2024_G4T4_524_RAW_API_ROWS_20261205.csv](../data/A02_2021_2024_G4T4_524_RAW_API_ROWS_20261205.csv).
