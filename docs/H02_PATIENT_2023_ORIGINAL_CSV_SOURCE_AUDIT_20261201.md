# H02：患者調査2023年版の公表CSV原本2表の取得・構造監査

記録日時（日本時間）：2026-12-01T13:13:44+09:00

厚生労働省・e-Stat患者調査（コード00450022）の2023年報から原CSVを公式配布経路で取得・SHA256記録。

| 表 | 原資料の対象 | HTTP | 保存結果 |
|---|---|---|---|
| [Z3-2](https://www.e-stat.go.jp/stat-search/files?layout=dataset&stat_infid=000040234247&tclass1=000001224322&toukei=00450022&tstat=000001224321) | 1996–2023 longitudinal estimates, inpatient versus outpatient, disease classification | 200 | data/raw/mental_health/h02/patient_survey/mhlw_2023_z3_2_000040234247.csv |
| [Z146](https://www.e-stat.go.jp/stat-search/files?layout=dataset&stat_infid=000040234413&tclass1=000001224322&toukei=00450022&tstat=000001224321) | Psychiatric hospitals ONLY; by mental disorder, sex, age and inpatient/outpatient | 200 | data/raw/mental_health/h02/patient_survey/mhlw_2023_z146_000040234413.csv |

**Z3-2**は医療施設を対象とした推計患者数の長期推移（入院・外来／傷病分類別）。2017・2020・2023各列の実値と分類名称・単位は原表を改めて検証するまで**まだ転記していない**。
**Z146**は精神科病院に限定。一般病院・一般診療所を含めた全国の全精神疾患受療人数の代用品にしない。
単日推計患者数と、一定期間に継続受療する総患者数は別の指標。医療機関を利用した患者数を精神疾患の新規発症数と解釈しない。
表間の2017・2020・2023の分類変更とCOVID下での受診制限を検証する前に率・増減・政策効果を計算しない。
公表元一覧：https://www.e-stat.go.jp/stat-search/files?layout=dataset&toukei=00450022&tstat=000001224321
詳細：data/metadata/h02/h02_patient_survey_2023_official_z3_2_z146_source_audit_20261201.json
行政への照会なし、統計分析なし。
