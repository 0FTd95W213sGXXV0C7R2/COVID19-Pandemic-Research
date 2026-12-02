# P01・P02：原列名と一次資料の変数定義照合（分析前ゲート）

**記録日時（JST）：2026-12-02T15:17:48+09:00**。GitHubにある既存原本・原定義台帳を先に検査し、[OxCGRT公式コードブック](https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md)と[Watanabe & Yabu（2021）原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)をFirecrawlで照合した。**原CSV・XLSXは変更していない。補間・分析・相互結合・因果効果推定は一切未実施。**

## P01 — 全国政策4指数（原CSV 7列、1,155日）

| 元の列名 | 日本語説明 | コードブック構成項目 | 構成数 | 意味上の制約 |
|---|---|---|---:|---|
| `StringencyIndex` | 政策制限強度指数 | C1-C8/H1 | 9 | 0–100の政策コード合成指標。遵守・法的執行・効果ではない |
| `GovernmentResponseIndex` | 政府対応指数 | C1-C8/E1-E2/H1-H3/H6-H8 | 16 | 0–100の政策コード合成指標。遵守・法的執行・効果ではない |
| `ContainmentHealthIndex` | 封じ込め・保健指数 | C1-C8/H1-H3/H6-H8 | 14 | 0–100の政策コード合成指標。遵守・法的執行・効果ではない |
| `EconomicSupportIndex` | 経済支援指数 | E1-E2 | 2 | 0–100の政策コード合成指標。遵守・法的執行・効果ではない |

元データの補助列は `date`、`country_code=JPN`、`jurisdiction=NAT_TOTAL` の3列。**1,155日中1,096日は4指数に値が存在し、2023-01-01～2023-02-28の59日は4指数すべて空欄**。4指数のうち一部だけ空欄の日は0件。ゼロへの置換、補間、2023年以降への外挿禁止。

**新たに明文化する指数バージョン注意：** 公式コードブックによればcompact系列の4指数は `_Average` 系で、原則としてワクチン接種率による加重平均、計算不能なjurisdictionでは単純平均による代替がありうる。JPNの各日でどちらが用いられたかを根拠なく一律断定しない。既存のcompact原CSVでは**序数・V項目26列の値域チェックPASS、flag 12列の確認**があるが、法令・地理的対象の同定や分析採用は別ゲート。

特に `C6M_Stay at home requirements` は「外出を控えるよう求めた政策コード」であり、実際の住民行動を測定しない。`NAT_TOTAL` は一部地域の厳しい政策も含みうるため、47都道府県に同一強度の政策が適用された証拠ではない。

## P02 — Figshare v1原著付属Excelの20列（47県×175日）

既存原本：`data/behavior/raw/covid19_japan.xlsx`。2020-01-06～2020-06-28、8,225行、20列。**原本スキーマの20列と既存の原著変数定義台帳の20列は、原列名で完全一致**。ただし列名の存在は、列の数学的・法的意味を確定しない。

| 原列名 | 既存定義の構成概念 | 今回の判定 |
|---|---|---|
| `date` | `DATE_CALENDAR` | 原表構造確認のみ |
| `prefectural name` | `PREFECTURE_NAME` | 原表構造確認のみ |
| `id` | `PREFECTURE_IDENTIFIER` | 正確な列対応・加工方法を保留 |
| `time` | `SEQUENCE_INDEX_CANDIDATE` | 正確な列対応・加工方法を保留 |
| `stayhome` | `NEGATIVE_PERCENT_DEVIATION_OF_OUTINGS_FROM_JAN_BASELINE` | 原著で概念確認・数値尺度保留 |
| `infections` | `INFECTION_MEASURE_TRANSFORM_UNKNOWN` | 正確な列対応・加工方法を保留 |
| `infectons_total` | `POSSIBLE_NATIONAL_INFECTION_DATA` | 正確な列対応・加工方法を保留 |
| `rain` | `RAINFALL_AMOUNT_OR_DUMMY_UNRESOLVED` | 正確な列対応・加工方法を保留 |
| `weekend` | `WEEKEND_HOLIDAY_CANDIDATE` | 正確な列対応・加工方法を保留 |
| `emerg_start` | `EMERGENCY_DUMMY_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `emerg_end` | `EMERGENCY_DUMMY_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `close_start` | `SCHOOL_DUMMY_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `close_starta` | `SCHOOL_DUMMY_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `close_end` | `SCHOOL_DUMMY_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `emerg_start1` | `EMERGENCY_ANNOUNCEMENT_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `emerg_start2` | `EMERGENCY_ANNOUNCEMENT_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `emerg_end1` | `EMERGENCY_ANNOUNCEMENT_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `emerg_end2` | `EMERGENCY_ANNOUNCEMENT_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `emerg_end3` | `EMERGENCY_ANNOUNCEMENT_UNMAPPED` | 正確な列対応・加工方法を保留 |
| `mobilephones` | `SMARTPHONE_POPULATION_WEIGHT_CANDIDATE` | 正確な列対応・加工方法を保留 |

**`stayhome`**：原著§4.1が定義するスマホ位置情報による住宅地メッシュでの「通常時の外出人数に対する変化率（符号を反転）」であり、プラス方向は通常時より外出が減ったことを表す。比較基準は2020-01-06～01-31。**「在宅者率」「政策遵守率」「Google residentialの自宅滞在時間」ではない**。Excel値の単位・%の数値表現を原著文言だけで再スケーリングすることはしない。

**定義保留の重点：** `infections` / `infectons_total` の変換段階不明（`infectons_total` の綴りは原本保持）。`rain` には1.5のような非2値が存在し、原著のRain dummyと自動同定できない。`emerg_start`・`emerg_end`・`emerg_start1/2`・`emerg_end1/2/3`・`close_start`・`close_starta`・`close_end` の政策実施・発表イベントとの厳密な列対応は未確定。その他、`mobilephones` の重み単位、`time` の起点、`weekend` の祝日処理、`id` の行政コード対応も未確定。

## 異領域照合の禁止条件

- OxCGRT `C6M` ≠ Figshare `stayhome`：前者は施策の分類、後者は個人行動に由来する集計指標。
- P01 `JPN NAT_TOTAL` とP02都道府県×日を、同一の政策適用単位として結合しない。
- 人流低下が政策によって生じたと主張しない。政策遵守・健康効果・法的強制力は別の検証対象。
- P02の2020年175日を2021～2024年に拡張しない。P01の2023年59日欠測も補完しない。

## QA結果と次に必要な一次資料

| QA項目 | 結果 |
|---|---|
| P01指数列 | **4列・構成数9/16/14/2を公式コードブックと照合** |
| P01日付・欠測 | **1,155行・全4指数欠測59行・部分欠測0行** |
| P01既存政策原コード監査 | **26列値域PASS、flag 12列（既存記録）** |
| P02列名の原本スキーマ照合 | **20/20一致・差異0** |
| P02意味が未確定または部分的な列 | **17列を定義HOLD**。2列は原表スキーマのみ確認、`stayhome` の構成概念のみ原著定義を確認 |
| 原データ改変・分析実行 | **0件** |

次工程の必要条件は、P01の政策時点・県ごとの法令根拠／例外と、P02の実際の回帰用データ作成コードまたは原列定義説明（存在が確かめられる場合に限る）。**原著本文のみからイベント列名の番号を推定しない**。

## 一次資料・追跡先

- [OxCGRT公式コードブック：Calculation of policy indices](https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md#calculation-of-policy-indices)
- [OxCGRT：Subnational data / jurisdiction](https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md#subnational-data-and-the-jurisdiction-variable)
- [Watanabe & Yabu 2021, PLOS ONE, §4.1–4.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)
- [Figshare v1原本](https://doi.org/10.6084/m9.figshare.14658618.v1)
- [既存P01変数境界台帳](P01_OXCGRT_CODEBOOK_SEMANTIC_BOUNDARY_20261201.md)
- [既存P02原著対応台帳](P02_FIGSHARE_V1_PAPER_VARIABLE_DICTIONARY_20261201.md)
- [この監査の機械可読JSON](../data/metadata/research_management/p01_p02_source_column_definition_gate_20261202.json)

最終データ分析採用ゲート：**HOLD**（source-structure PASS only）。
