# C01：2020～2022年度の長期欠席理由別原Excelを設置者×校種別に直接検証

監査日時（JST）：2026-12-02T12:50:25+09:00
判定：PASS_FY2020_2022_REASON_MARGINAL_36_ORIGINAL_CASES__BRIDGE_COUNT_HOLD。検証455件、エラー0件。

## 一次資料の分類
e-Stat表4-1-1原セル：F=病気、G=経済的理由、H=不登校、L=COVID感染回避、M=その他、N=長期欠席計。I/J/Kは不登校の内数であり、Nの足算に二重計上してはならない。
年ごと3校種（小学校、中学校、小中合計）×4設置者（国、公、私、計）を検証。各セルは政府XLSX SHA256原本から再読込。

## 全国小中合計（公表理由別集計）
| 年度 | 病気 | 経済的理由 | 不登校 | COVID感染回避 | その他 | 長期欠席計 |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 44427 | 33 | 196127 | 20905 | 26255 | 287747 |
| 2021 | 56959 | 19 | 244940 | 59316 | 52516 | 413750 |
| 2022 | 75597 | 36 | 299048 | 23660 | 62307 | 460648 |

## 誤用防止
COVID感染回避+その他は、両理由区分の公表上の合計であって、欠席30日未満・合算30日以上の実人数ではない。
2020～2022年度の学校配布原票は条件付きの理由分類ルールを持つが、年度横断で欠席日数Aの定義が同一とは証明できていない。
従って、単純にN-(L+M)を2023年度方式での長期欠席数と見なすことは禁止する。追加の同時クロス集計を要する。

## 原ExcelとSHA256
- 2020 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032126098&fileKind=0 ／SHA256 1f8fa189b6c246da0fbc82241123530e014dbc7ca3c6c8c8f2d5ec8d2f6cfafc ／data/raw/education/c01/estat_2020_2022_reason_4_1_1/FY2020_reason_4-1-1_original_000032126098.xlsx
- 2021 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032250568&fileKind=0 ／SHA256 d7b33814e634af4e72cb1dc0220efa74c9b776c1fd0b66d91fed7524950d10c3 ／data/raw/education/c01/estat_2020_2022_reason_4_1_1/FY2021_reason_4-1-1_original_000032250568.xlsx
- 2022 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040108345&fileKind=0 ／SHA256 90a710ec789000272ff8131121d22f2f7fa8c68d24d0246e635d85b1c0ebb504 ／data/raw/education/c01/estat_2020_2022_reason_4_1_1/FY2022_reason_4-1-1_original_000040108345.xlsx

## 研究採用ゲート
原本の理由別人数と足算はPASS。30日橋渡し群・2023年度方式に換算した2020～2022年度人数・不登校率比較・因果推定はHOLD。

## 検証エラー
