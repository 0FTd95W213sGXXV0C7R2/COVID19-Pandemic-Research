# C04 2017～2024年企業倒産月次：企業共済協会の公開原表の検証

記録日時（日本時間）：2026-12-01T12:40:38+09:00

一次資料：https://ri.bmaa.jp/home/tosan/datasheets
用語・調査設計：https://ri.bmaa.jp/home/tosan
e-Stat指標候補：https://dashboard.e-stat.go.jp/timeSeriesResult?indicatorCode=0701060100000010010

## 取得できた原本
- national_debt_band_counts: HTTP 200, bytes 42673, SHA256 69907636bf821bc349e591f2010453d60224ad601f310c75cabb4b5a094b63bb, error None
- annual_calendar_counts: HTTP 200, bytes 10408, SHA256 313e2c0da1c6312a8e15d6024ede1cc4947fcec69d8adfee5028cba7ff019e0b, error None

## 期間と出典照合
対象月次観測数：96
年別件数比較（TSRの年次表との**別系列比較**。同一性は確定しない）：
- 2017: 12か月、企業共済協会 8894件、TSR年次 8405件、判定 MISMATCH_SOURCE_DIFFERENT
- 2018: 12か月、企業共済協会 8756件、TSR年次 8235件、判定 MISMATCH_SOURCE_DIFFERENT
- 2019: 12か月、企業共済協会 8896件、TSR年次 8383件、判定 MISMATCH_SOURCE_DIFFERENT
- 2020: 12か月、企業共済協会 8403件、TSR年次 7773件、判定 MISMATCH_SOURCE_DIFFERENT
- 2021: 12か月、企業共済協会 6502件、TSR年次 6030件、判定 MISMATCH_SOURCE_DIFFERENT
- 2022: 12か月、企業共済協会 6838件、TSR年次 6428件、判定 MISMATCH_SOURCE_DIFFERENT
- 2023: 12か月、企業共済協会 9185件、TSR年次 8690件、判定 MISMATCH_SOURCE_DIFFERENT
- 2024: 12か月、企業共済協会 10542件、TSR年次 10006件、判定 MISMATCH_SOURCE_DIFFERENT

企業共済協会はTSRデータ由来だが独自の倒産定義・負債規模分類・月次集計条件がある。2017～2021年の空欄をこの系列で埋めることは、同値性が証明されるまで禁止。通常の年間対月次の換算も禁止。
休廃業・解散の月次原表はこのデータシートとは別であり、見つかったとは主張しない。
閲覧・取得した元Excelは公開リポジトリに複製せず、原本URL・SHA256・構造・確認用の小規模数値事実の台帳だけを残す。
統計分析・因果推定なし、行政機関への照会なし。

詳細：data/metadata/c04/c04_bmaa_2017_2024_source_audit_20261201.json
照合表：data/metadata/c04/c04_bmaa_2017_2024_monthly_source_comparison_20261201.csv（取得成功時のみ）
