# A02 annual hospital outpatient use: audited source series and 2020 original-file gate

Recorded at: 2026-12-05T00:17:12.040+09:00 (Japan Standard Time)

## Research scope
Source: e-Stat/Ministry of Health, Labour and Welfare, official **病院報告**, code `00450023`. Target measure is **外来患者延数**, total for all hospital types, units officially recorded as `人`, classification `tab=240; cat01=100`. This is **hospital-reported cumulative outpatient visits**, not unique individuals, not an estimate of healthcare needs or delayed care, and not all outpatient claims from clinics.

## Completed primary-source extraction and persistent archive (2021–2024)

Four JPSRE v20 `getStatsData` requests were each complete and returned 131 original rows. For each year, 1 national + 47 prefecture + 83 city/special ward/reprint entries (excluded from prefecture summation). All 524 original number strings and region codes have been archived, with request parameters, response SHA-256, retrieval JST and table IDs.

| Year | e-Stat annual ID | National total | 47-prefecture sum | Difference |
|---|---|---:|---:|---:|
| 2021 | [0004019978](https://www.e-stat.go.jp/dbview?sid=0004019978) | 453,695,018 | 453,695,018 | 0 |
| 2022 | [0004024166](https://www.e-stat.go.jp/dbview?sid=0004024166) | 459,008,572 | 459,008,572 | 0 |
| 2023 | [0004029026](https://www.e-stat.go.jp/dbview?sid=0004029026) | 450,301,521 | 450,301,521 | 0 |
| 2024 | [0004045407](https://www.e-stat.go.jp/dbview?sid=0004045407) | 443,680,839 | 443,680,839 | 0 |

- [All 524 API source records](../data/A02_2021_2024_G4T4_524_RAW_API_ROWS_20261205.csv) (GitHub blob verified, SHA `7804709a6d56ef558c8dd38e82fb75012dc34f4c`; 525 lines with header).
- [Year-specific audit and API SHA-256](../data/A02_2021_2024_G4T4_47_PREFECTURE_SUM_AUDIT_20261205.json) (GitHub blob verified, SHA `00feae20049256527c654a2a4cd84390b0db1e4f`; 4/4 sum passes).

## 2020: national evidence available, prefectural source unacquired

2024 edition official nationwide annual trend table `Z5`, [e-Stat ID 0004045387](https://www.e-stat.go.jp/dbview?sid=0004045387), was queried directly using JPSRE v20 at `2026-12-05T00:16:50.062+09:00`; raw returned `@time=2020000000, @area=00000, @cat01=100, @tab=240, @unit=人, value=436713058`. Response SHA-256 `d0751e34c22a9264103a5b5645f7c1703654181859f0cb45359a5302ccba1e5f`. The Z5 response contains more than 25 rows, so this one read is NOT a complete Z5 archive; it is only an independently located 2020 national cell.

2020 prefecture G4 original `statInfId=000032191427` was confirmed in JPSRE v20 `getDataCatalog` as a CSV resource, dataset `000001291648`, released `2022-04-27`. Source: https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032191427&fileKind=1 . Original CSV **not** downloaded: direct webpage tool returned internal error, container host DNS failed; JPSRE v19 `getDataCatalog` constrained by resourceId did not match; v21 PDF Experiment handles a different fixed e-Stat PDF. Hence **47-prefecture 2020 sum remains HOLD**. Previous 13 catalog / 103 resource inventory is [here](../data/A02_2020_OFFICIAL_CSV_CATALOG_MANIFEST_20261205.json). No 2020 regional estimates substituted.

## Metadata consistency vs statistical equivalence

JPSRE v20 `compare_statistical_tables` compared 2021 G4 vs 2024 T4 at `2026-12-05T00:16:24.444+09:00`. Equal: title, survey, agency, survey code, period classification dimensions; category (`cat01`), area and item (`tab`) classification-code diffs were 0. Changes include table number G4 to T4 and annual time code for the different year. **The plugin explicitly marks `statisticalEquivalence`, target, methods, reporting notes and revision history unconfirmed**, quality state HOLD. These metadata observations alone never authorize an equivalent-measure claim for 2020–24 or causal interpretation.

JPSRE v19 independently read 2021 metadata (`getMetaInfo` SHA `9dbb692b3dcaeee49cb0fa5c793608f0a1893d980fb8f73c6091099048949103`, `2026-12-05T00:16:26.643+09:00`): official `cat01=100` 総数; `tab=240` 外来患者延数; prefecture names mapped by 01000–47000. This cross-check covers metadata, **not** independent source numerals.

## External research: distinct outcome definitions

Sider Scholar `pubmed_work_info` retrieved *Research note: Changes in the number of outpatient visits in Japan during the COVID-19 pandemic*, BMC Research Notes (2023-05-04), DOI [10.1186/s13104-023-06336-9](https://doi.org/10.1186/s13104-023-06336-9), open full text https://pmc.ncbi.nlm.nih.gov/articles/PMC10158698/ . Its abstract reports **9.98% fewer outpatient visits per million people in 2020 vs 2019** using Japan's National Database of health insurance claims. The study explicitly states possible decrease in disease incidence or frequency of patient visits (or both); the abstract does **not** distinguish these explanations. The NDB measure is **not** a replacement for the hospital-only annual 病院報告 aggregate and must not be concatenated as though it shared numerator, denominator or coverage. This paper is contextual observational evidence only, not a causal estimate for the A02 hospital report.

## Ethical interpretation: evidence tier and permitted statements

| Tier | Claim | Decision |
|---|---|---|
| Source value | Annual hospital outpatient visits 2021–2024 as above | ACCEPT as descriptive source values |
| Arithmetic | Four 47-prefecture sums reproduce 4 national rows | PASS within identical API table |
| 2020 national | Hospital outpatient visits 436,713,058 (Z5) | ACCEPT national-only source value |
| 2020 regions | G4 prefecture rows and sum | HOLD: original CSV bytes unavailable |
| Comparability | Same measurement scope and definitions across years | HOLD pending reporting-method notes and revisions |
| Attribution | COVID policy caused visit-number changes or unequal access | NOT ESTABLISHED from current series |
| Ethics hypothesis | Autonomy, equity, access restrictions, unmet care | Hypotheses/research questions only, not quantified outcomes |

## Status and non-duplication

`SOURCE_ARCHIVED_2021_2024 / PREFECTURE_ARITHMETIC_PASS_2021_2024 / NATIONAL_2020_VERIFIED / CSV_2020_PREFECTURES_HOLD / SEMANTIC_COMPARABILITY_HOLD / CAUSAL_INFERENCE_NOT_PERFORMED`.

Sources: linked e-Stat 2020 G4 and 2021–24 annual pages, 2024 Z5, and DOI above. The 2020 Kumamoto 球磨医療圏 hospital reporting caveat established in the preceding audit remains relevant. No new statistical modelling or paper body drafting was performed.
