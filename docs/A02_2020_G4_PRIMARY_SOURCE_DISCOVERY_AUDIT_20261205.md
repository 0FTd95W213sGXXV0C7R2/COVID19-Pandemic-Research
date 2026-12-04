> **後続監査による状態更新（2026-12-05T00:42:09+09:00 JST）**：この文書の2019/2020年G4「原CSV未取得」「47都道府県合計HOLD」は当時の履歴であり、後にGitHub Actionsで原本が回収され、両年の47都道府県加算が全国総数と完全一致することを確認済み。2019–2024年の6年・47地域の算術検証も全年度PASS。詳細： [A02 6年・47都道府県一次資料監査](A02_2019_2024_SIX_YEAR_PREFECTURE_PANEL_VERIFICATION_20261205.md)。ただし、経年の定義同等性・報告完全性・因果推論は引き続きHOLD。過去の試行履歴を保持するため本文は改変しない。

# A02 2020 Hospital Report G4 primary-source discovery and access audit

Recorded at: 2026-12-05T00:12:44.508+09:00 (JST)

## Official primary evidence

- Statistics: 厚生労働省「令和2年病院報告」, government statistics code `00450023`.
- e-Stat official data catalog getDataCatalog with `statsCode=00450023; surveyYears=2020; limit=100`: 13/13 dataset collections, 103/103 file resource entries; pagination complete; JPSRE v20 API response and SHA-256 recorded in manifest.
- Target: category 都道府県編／都道府県・指定都市・特別区・中核市; dataset ID `000001291648`; table `G4` 外来患者延数，病院の種類・都道府県－指定都市・特別区・中核市（再掲）別.
- Original official **CSV** (`fileKind=1`), file `statInfId=000032191427`, issued `2022-04-27`: https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032191427&fileKind=1
- Full 13-catalog/103-resource manifest: [A02_2020_OFFICIAL_CSV_CATALOG_MANIFEST_20261205.json](../data/A02_2020_OFFICIAL_CSV_CATALOG_MANIFEST_20261205.json).
- e-Stat authoritative 2020 file collection: https://www.e-stat.go.jp/stat-search/files?cycle=7&layout=datalist&tclass1=000001165066&tclass2=000001165074&tclass3=000001165075&toukei=00450023&tstat=000001030749.

## Distinguish data availability from download ability

JPSRE v19 getStatsList `statsCode=00450023; surveyYears=2020` returned no matching database table; JPSRE v20 `statsCode=00450023; searchWord=外来患者延数` found later-year DB tables only. This is **not** a claim that 2020 data do not exist. Data are demonstrably catalogued as files in getDataCatalog. CSV bytes could not be accessed in this session: web and container retrieval failed; Firecrawl attempt failed for lack of connected credits. Therefore no 2020 prefecture-level numbers have been transcribed, downloaded, or summation-checked. Status: SOURCE_AND_CATALOG_CONFIRMED / ORIGINAL_BYTES_NOT_CAPTURED / PREFECTURAL_SUM_HOLD.

## 2020 national cross-evidence and reporting caveat

- 2024 national confirmed year-series Z5 API `0004045387` includes 2020 hospital outpatient patient-visit count `436,713,058`; see https://www.e-stat.go.jp/dbview?sid=0004045387 .
- 2020 MHLW report overview reports 2020 average daily outpatient count `1,193,205` (rounded integer) in https://www.mhlw.go.jp/toukei/saikin/hw/iryosd/20/dl/03byouin02.pdf#page=2 . Since 2020 has 366 days, `1,193,205×366=436,713,030`, 28 fewer than the separate official year total, which is compatible with rounding of the daily mean. This is a consistency check of aggregates, NOT an independent complete 47-prefecture validation.
- Crucial primary-source note: 2020 June/July Kumamoto (球磨医療圏) hospital 1 facility was aggregated using only patients actually reported owing to July heavy rain; review regional longitudinal interpretation accordingly. Source as above, PDF page 2.
- In 2024 official survey, another reporting change involving 介護療養病床 should not be assumed irrelevant or comparable without detailed explanatory notes: https://www.mhlw.go.jp/toukei/saikin/hw/iryosd/24/dl/11gaikyou06.pdf#page=3

## Sider Scholar discovery (bibliographic only; methods and effect sizes not inspected)

- Makiyama et al. 2021, Trends in Healthcare Access in Japan during the First Wave of the COVID-19 Pandemic, up to June 2020, https://openalex.org/W3137806580
- Machida et al. 2023, Research note changes in the number of outpatient visits in Japan during the COVID-19 pandemic, https://openalex.org/W4372330515
- Kumagai 2021, The Impact of the COVID-19 Pandemic on Physician Visits in Japan, https://openalex.org/W3208612178
- Scholar search result ID `758be341-4897-49ab-a710-804df49d143c`; these are candidates, not evidence of effects in the 2020 Hospital Report.

## Connector-specific limitations

- v21 PDF Experiment prepared fixed e-Stat PDF `statInfId=000040156095` only (306986 bytes SHA-256 `b43b9664442e6435c2244088b62b84a6c7f3036dd63aae94c2230ded992738bb`); it did not retrieve the 2020 G4 CSV.
- Failed download is a tooling limitation in this session; it does not invalidate the official catalogue.
- No hypothesis testing, causal inference, longitudinal effect estimate, or drafted article prose. Current research adoption decision: HOLD until original bytes/column definitions and exact region row arithmetic have been independently checked.
