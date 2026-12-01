# C01 2018・2019年度義務教育学校・都道府県別学校数 表95原本監査

記録日時（日本時間）：2026-12-01T21:40:34+09:00

e-Statの各年度「義務教育学校」分類で表95「都道府県別学校数」の個別IDを直接確認し、原Excelを取得・SHA256検査する。
表95の学校数は前・後期課程別の在籍者数ではない。直接照合済み分母を増やさない。
元表102は全国計と公立の2シートで、国立・私立の学年別独立シートが存在しない。
監査検査：217件。エラー：0件。

### 2018年
- 元表：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031776410
- SHA256：a2684864cb71149ce43582ff311cd05f4f5e2ce8d60d179d19a6fce7780a3c53
- 元表シート：95
- 状態：ORIGINAL_XLSX_ARCHIVED_SOURCE_ONLY__OWNER_STAGE_HOLD
### 2019年
- 元表：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031893770
- SHA256：b695b108eaef4cf9c39831e3ffe29a32add2909755fa8a5b954a23cdfd515943
- 元表シート：95
- 状態：ORIGINAL_XLSX_ARCHIVED_SOURCE_ONLY__OWNER_STAGE_HOLD

表95の国立学校数は2018年2校・2019年3校、公立は80校・91校、私立0校。47都道府県の設置者学校数を全国合計と照合した。
私立0校という独立原本証拠と学年別人数の直接原セルは異なるため、2018・2019年度の国立・私立分母計8区分は学年別独立資料が確認されるまでHOLD。
2017～2024年度C01の独立照合38/64、残26/64を維持。
統計分析・不登校率・因果推定は実施していない。
結果JSON：data/metadata/c01/c01_fy2018_2019_compulsory95_prefecture_schoolcount_source_audit_20261201.json
