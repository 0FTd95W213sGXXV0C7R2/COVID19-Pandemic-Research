# 27研究領域・根拠付き進捗管理台帳（再構築）

記録日時：2026-12-02T14:47:29+09:00（日本時間）

## 採否と情報源の区別

GitHub main の全2780ファイル（Git tree c7850aea4e294fde7be08e2fbd5169505f264c15、truncated=false）を棚卸し。最上位規程は [README.md](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/README.md)（2026年11月29日承認）。27管理領域を一つも削除していない。各領域の出典アンカーはファイルの存在を確認した。選択した品質文書の本文も読んだが、全2780ファイルの内容・原バイトの独立再監査は実施していない。

| 証拠状態 | 領域数 | 判定範囲 |
|---|---:|---|
| DATA_QA（原数値・監査等が存在） | 15 | 全期間取得完了でも分析許可でもない |
| EVIDENCE_ONLY（原著・倫理証拠中心） | 4 | 実地運用の全国代表性は未証明 |
| CROSS_DOMAIN（他領域の資料） | 2 | 専用データの取得完了は未検証 |
| NO_DIRECT_VERIFIED（専用資料未特定） | 6 | 外部に不存在という意味ではない |
| **合計** | **27** | **取得完了の領域数とは異なる** |

## 領域別台帳

| 管理ID | 研究領域 | 根拠分類 | 優先群 | 原資料・監査根拠 |
|---|---|---|---:|---|
| P01 | 政策強度 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/policy/verified/oxcgrt_jpn_daily_indices_v1.csv) |
| P02 | 行動変容・政策遵守 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/behavior/raw/covid19_japan.xlsx) |
| P03 | 政策効果 | EVIDENCE_ONLY | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/P03_PRIMARY_STUDY_EVIDENCE_REGISTER_20261201.md) |
| E00 | 感染状況・疫学 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/MASTER_01_Epidemiology/README.md) |
| A01 | 救急医療 | DATA_QA | 2 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/processed/fdma/emergency_transport/weekly_long.csv) |
| A02 | 一般診療 | DATA_QA | 2 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/processed/mhlw/hospital_report/integrated_v1/national_monthly_core_2017_2024.csv) |
| A03 | 疾患別診療 | DATA_QA | 2 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/processed/cancer/national_registry_verified_summary.csv) |
| A04 | 重症医療 | DATA_QA | 2 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/a04/source_cell_verification_audit.json) |
| A05 | 医療資源・地域格差 | DATA_QA | 2 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/a05/workforce_independent_regeneration_audit.json) |
| H01 | 死亡・疾病負担 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/h01/h01_estat_confirmed_allcause_2017_2024_monthly_20261201.csv) |
| H02 | 精神保健・心理的影響 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/h02/h02_npa_confirmed_monthly_suicides_2017_2024_20261201.csv) |
| H03 | 児童・生徒の身体的健康 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/h03/h03_mext_2017_2024_vision_original_cells_20261201.csv) |
| H04 | 高齢者・障害者への影響 | NO_DIRECT_VERIFIED | 3 | 専用原資料未特定 |
| H05 | 母子保健・予防医療 | NO_DIRECT_VERIFIED | 3 | 専用原資料未特定 |
| H06 | その他感染症への波及効果 | NO_DIRECT_VERIFIED | 3 | 専用原資料未特定 |
| B01 | 医療従事者への影響 | EVIDENCE_ONLY | 3 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/processed/rebuild_2026/healthcare_workers/eolc_nursing_experience_evidence_extract_20261125.csv) |
| B02 | 患者の自己決定・人権 | EVIDENCE_ONLY | 3 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/processed/rebuild_2026/patient_family/visitation_restrictions_evidence_extract_20261125.csv) |
| B03 | 医療資源配分 | EVIDENCE_ONLY | 3 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/ethics/RESOURCE_ALLOCATION_EVIDENCE_20261129.md) |
| C01 | 教育・学力 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/c01/c01_2024_national_prefecture_source_cell_reconciliation_20261201.json) |
| C02 | 雇用・労働 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/audits/C02_LFS_STRUCTURE_GATE.md) |
| C03 | 経済・生活支援 | NO_DIRECT_VERIFIED | 4 | 専用原資料未特定 |
| C04 | 企業活動・倒産・産業別影響 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/c04/c04_bmaa_2017_2024_96month_debt_threshold_source_cells_20261201.csv) |
| C05 | 家計・貧困・マクロ経済 | DATA_QA | 1 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/kakei_dictionary.csv) |
| C06 | 家庭・社会関係 | NO_DIRECT_VERIFIED | 4 | 専用原資料未特定 |
| C07 | 文化・スポーツ・地域生活 | NO_DIRECT_VERIFIED | 4 | 専用原資料未特定 |
| G01 | 政策決定・行政の説明責任 | CROSS_DOMAIN | 4 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/policy/verified/government_chronology.csv) |
| X01 | 影響の分布・格差・交絡要因 | CROSS_DOMAIN | 4 | [根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/processed/demography/prefecture_population_2021_2024.csv) |

## 研究上の禁止事項と注意点

- A01救急搬送困難の分母と名称の未承認、A04の週次様式/法定病床の非同値、A05の看護職人口分母と訂正などは解消済みと扱わない。
- P01の政策強度、P02の行動、P03の先行研究推定値は異なる指標。2023年政策転換と単一の年次病床を原因と結果として安易に結合しない。
- H01全死因死亡を直ちに超過死亡・政策による死亡とは呼ばない。H03裸眼視力は近視診断ではない。C04の2019年公表値間の1件差を改変しない。
- B01〜B03は倫理規範・実際の実施状況・原著の一部対象集団を区別する。
- 分野別の最小資料と追加希望資料を分離し、公開されない情報は未確認と明記し、他分野の作業を停止しない。
- 行政機関への問い合わせは作業キューに追加しない。原本・既存の計画・27領域は不変更。欠測補完・新規統計解析は禁止。

## 成果物の参照

- [機械可読台帳](../data/metadata/research_management/area_progress_27_20261202.json)
- [領域別未解決課題・代替指標CSV](../data/metadata/research_management/area_gaps_27_20261202.csv)
- [工程表](RESEARCH_27_AREAS_RECONSTRUCTED_ROADMAP_20261202.md)
- [最上位計画](../README.md)

全27領域とも「取得完了」「正式分析採用」を今回宣言していない。記録したのは資料と監査の存在、現時点の課題、次の非分析工程である。
