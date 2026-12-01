# C01：2017～2021年市町村別原Excelの学年別設置者区分の厳格監査

記録日時（日本時間）：2026-12-01T22:18:25+09:00

旧表5の原Excel Index・学年別シート2枚と2021年表4/5の原Excelを再読込し、国公私立の対象範囲を調査。
2017～2020年度はSYT21550（全国計）とSYT21552（公立）の原セルのみが学年別児童生徒数として指定される。
2021年度は国立・私立の独立ブックでなく、計と公立の2ブック（各全国＋47都道府県）。
両者の差分を国立・私立の直接原セルとして採用することはできない。

| 年度 | 原本構造 | 学年別直接所有区分 | 国立・私立独立原表 |
|---|---|---|---|
| 2017 | 16_SHEETS__INDEX_PLUS_15_REPORTS | 計・公立 | HOLD |
| 2018 | 16_SHEETS__INDEX_PLUS_15_REPORTS | 計・公立 | HOLD |
| 2019 | 16_SHEETS__INDEX_PLUS_15_REPORTS | 計・公立 | HOLD |
| 2020 | 16_SHEETS__INDEX_PLUS_15_REPORTS | 計・公立 | HOLD |
| 2021 | 48_SHEETS_PER_OWNER_FILE | 計・公立 | HOLD |

原本検査：94件、不一致：0件。
照合ゲート44/64、保留20/64を維持。統計分析・不登校率計算は実施しない。
原本照合結果：data/metadata/c01/c01_fy2017_2021_municipality_original_grade_owner_scope_boundary_20261201.json
