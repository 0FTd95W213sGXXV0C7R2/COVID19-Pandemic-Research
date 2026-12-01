# C01：2017～2024年度在籍分母の学校段階別・設置者別一次資料監査

記録日時（日本時間）：2026-12-01T21:52:32+09:00

64組中の学校段階構成要素の独立原Excel直接照合：42組、未了22組。
整合性検査：199件、不一致：2件。

| 年度 | 直接原表照合 | 保留 |
|---|---:|---:|
| 2017 | 2/8 | 6/8 |
| 2018 | 4/8 | 4/8 |
| 2019 | 4/8 | 4/8 |
| 2020 | 4/8 | 4/8 |
| 2021 | 4/8 | 4/8 |
| 2022 | 8/8 | 0/8 |
| 2023 | 8/8 | 0/8 |
| 2024 | 8/8 | 0/8 |

2022～2024年度は国公私立・全国計×小中の構成成分を独立原表で確認。
2020・2021年度の小学校相当・全国計／公立の計4区分は、旧様式原Excelを含む7原本の直接照合で追加完了。
2017年度小学校相当の全国計・公立2区分は、旧様式の表48と新規保全の表102の原セル照合で完了。
2018年度の小・中学校相当の全国計・公立4区分を2018年表48・75・102・181の独立原Excelで照合完了。
2019年度の小・中学校相当の全国計・公立4区分を2019年表48・75・102・181の独立原Excelで照合完了。
2017年度の残り6区分、2018～2019年度の各残り4区分、2020～2021年度の各残り6区分は未照合。
2019年表102一次資料：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031893777
2019年表48・75・102・181直接検証：data/metadata/c01/c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json
2018年表102一次資料：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031776417
2018年表102原セル照合：data/metadata/c01/c01_fy2018_compulsory102_official_original_stage_qa_20261201.json
2017年表102の出典：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031656732
2017年表102原セル直接検証：data/metadata/c01/c01_fy2017_compulsory102_original_direct_owner_source_20261201.json
2020～2022年度の長期欠席判定定義は他年度と相違し、統計分析や因果推定の採用はHOLD。
出典：GitHubのC01原表PDF・e-Stat原Excel（それぞれSHA256を検証済み）。

監査JSON： data/metadata/c01/c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json
エラー：
- Expected 44/64 independent original stage matches
- 2017: invalid year-specific original source coverage
