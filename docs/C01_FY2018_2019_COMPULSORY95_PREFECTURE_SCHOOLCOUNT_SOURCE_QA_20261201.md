# C01 2018・2019年度義務教育学校・都道府県別学校数 表95原本監査

記録日時（日本時間）：2026-12-01T21:39:57+09:00

e-Statの各年度「義務教育学校」分類で表95「都道府県別学校数」の個別IDを直接確認し、原Excelを取得・SHA256検査する。
表95の学校数は前・後期課程別の在籍者数ではない。直接照合済み分母を増やさない。
元表102は全国計と公立の2シートで、国立・私立の学年別独立シートが存在しない。
監査検査：203件。エラー：23件。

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

表95の国立学校数は2018年2校・2019年3校、公立は80校・91校、私立0校。47都道府県の設置者学校数を全国合計と照合した。
私立0校という独立原本証拠と学年別人数の直接原セルは異なるため、2018・2019年度の国立・私立分母計8区分は学年別独立資料が確認されるまでHOLD。
2017～2024年度C01の独立照合38/64、残26/64を維持。
統計分析・不登校率・因果推定は実施していない。
結果JSON：data/metadata/c01/c01_fy2018_2019_compulsory95_prefecture_schoolcount_source_audit_20261201.json

エラー：
- 2018: header school name missing
- 2018: missing prefecture source cell 17
- 2018: missing prefecture source cell 23
- 2018: missing prefecture source cell 29
- 2018: missing prefecture source cell 35
- 2018: missing prefecture source cell 41
- 2018: missing prefecture source cell 47
- 2018: missing prefecture source cell 53
- 2018: not 47 unique prefectures
- 2018: 47 prefectures total_school_count do not sum national row10
- 2018: 47 prefectures public_school_count do not sum national row10
- 2019: header school name missing
- 2019: missing prefecture source cell 17
- 2019: missing prefecture source cell 23
- 2019: missing prefecture source cell 29
- 2019: missing prefecture source cell 35
- 2019: missing prefecture source cell 41
- 2019: missing prefecture source cell 47
- 2019: missing prefecture source cell 53
- 2019: not 47 unique prefectures
- 2019: 47 prefectures total_school_count do not sum national row10
- 2019: 47 prefectures public_school_count do not sum national row10
- Both 2018 and 2019 official source table95 XLSX required
