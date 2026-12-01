# C01 2018・2019年度義務教育学校・都道府県別学校数 表95原本監査

記録日時（日本時間）：2026-12-01T21:38:20+09:00

e-Statの各年度「義務教育学校」分類で表95「都道府県別学校数」の個別IDを直接確認し、原Excelを取得・SHA256検査する。
表95の学校数は前・後期課程別の在籍者数ではない。直接照合済み分母を増やさない。
元表102は全国計と公立の2シートで、国立・私立の学年別独立シートが存在しない。
監査検査：9件。エラー：3件。

### 2018年
- 元表：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031776410
- SHA256：未確認
- 元表シート：95
- 状態：HOLD_ORIGINAL_NOT_VERIFIED
### 2019年
- 元表：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031893770
- SHA256：未確認
- 元表シート：95
- 状態：HOLD_ORIGINAL_NOT_VERIFIED

2018・2019年度の国立・私立の在籍分母4区分ずつは、設置者別の学年別独立資料が確認されるまでHOLD。
2017～2024年度C01の独立照合38/64、残26/64を維持。
統計分析・不登校率・因果推定は実施していない。
結果JSON：data/metadata/c01/c01_fy2018_2019_compulsory95_prefecture_schoolcount_source_audit_20261201.json

エラー：
- 2018 original 95 expected numbered worksheet naming
- 2019 original 95 expected numbered worksheet naming
- Both 2018 and 2019 official source table95 XLSX required
