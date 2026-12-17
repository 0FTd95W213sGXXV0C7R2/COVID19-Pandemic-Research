# 10仮説・検証過程・概念別変数対応記録

記録日時（JST）：2026-12-17T23:27:25.034+09:00

正式計画を変更しない参照記録。矢印は検証仮説であり因果の確定ではない。リンクは台帳登録URL（今回個別CSVの再取得なし）。対応なしは必要変数名のみ。補足・代理は直接測定と区別。本分析未許可。

## H01 感染抑制・救命

**正式仮説：** 対策強化・予防行動・接種は適切な時間差をおいて重症・死亡の減少と関連する。感染減少は作用経路。

- V：政策・予防行動・接種 → 接触/感染 → 重症・死亡（調整：先行感染、検査、年齢、変異株、免疫；比較：政策・地域時系列；転帰：重症化/死亡率）
- H：対策遅延・感染流行 → 医療負荷 → 重症化・死亡（調整：医療資源、流行規模、変異株；比較：流行前状況との比較；転帰：重症化/死亡率）

**基本ネットワーク：** 政策 → 予防行動；予防行動 → 感染規模；感染規模 → 重症化；ワクチン → 感染規模；ワクチン → 重症化；重症化 → 医療逼迫；重症化 → 死亡；医療逼迫 → 死亡

**概念・対応項目**

- **政策**：対策種類別の実施日・対象・強度（制度と遵守を分離）
  - 対応：[P01-2 Stringency Index](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[P01-6 緊急事態宣言の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[P01-7 まん延防止等重点措置の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[P01-8 学校閉鎖政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[P01-10 営業時間短縮要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[P01-12 外出自粛要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[P01-18 隔離政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)；[P01-20 政策対象地域及び対象人口](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-20.csv)；[P01-22 政策の法的拘束力](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-22.csv)；[P01-23 政策の例外規定](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-23.csv)
- **予防行動**：接触回数、外出頻度、マスク着用率を別測定
  - 人流は移動の代理、接触数・マスク・手洗いの直接実施率が不足。
  - 関連・代理（直接測定ではない）：[P02-1 人流](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P02-1.csv)；[P02-13 自発的な行動変容](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P02-13.csv)
  - 限定補足：[LIT8:S01/S02/S08](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)
- **感染規模**：報告陽性数・人口当たり率・推定感染数を区別
  - 対応：[E00-1 新規陽性者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)
  - 関連・代理（直接測定ではない）：[E00-4 検査陽性率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-4.csv)
- **ワクチン**：接種回数別・年齢別接種率
  - 対応：[E00-13 ワクチン接種回数及び接種率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-13.csv)
- **重症化**：重症者数・感染者当たり重症化率を区別
  - 対応：[E00-7 重症者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-7.csv)
- **医療逼迫**：病床使用率・受入困難率を別測定
  - 対応：[A01-1 救急搬送困難事案件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)；[DERIVED-BED-OCCUPANCY 病床使用率（派生指標）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv)
  - 関連・代理（直接測定ではない）：[A01-6 病院収容所要時間](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A01-6.csv)；[A04-1 COVID-19実入院患者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-1.csv)；[A04-3 即応病床数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-3.csv)；[A05-13 実際に稼働可能な医療資源](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A05-13.csv)
- **死亡**：COVID死亡数・人口当たり死亡率・致死率を区別
  - 対応：[E00-8 死亡者数及び死亡報告増分](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-8.csv)
  - 関連・代理（直接測定ではない）：[H01-1 全死因死亡者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-1.csv)；[H01-2 死因別死亡者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-2.csv)；[H01-3 超過死亡](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-3.csv)；[H01-8 年齢別・性別死亡率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-8.csv)

**検証経路候補**

- H01-P001：政策 → 予防行動 → 感染規模 → 重症化
- H01-P002：政策 → 予防行動 → 感染規模 → 重症化 → 医療逼迫
- H01-P003：政策 → 予防行動 → 感染規模 → 重症化 → 医療逼迫 → 死亡
- H01-P004：政策 → 予防行動 → 感染規模 → 重症化 → 死亡
- H01-P005：予防行動 → 感染規模 → 重症化
- H01-P006：予防行動 → 感染規模 → 重症化 → 医療逼迫
- H01-P007：予防行動 → 感染規模 → 重症化 → 医療逼迫 → 死亡
- H01-P008：予防行動 → 感染規模 → 重症化 → 死亡
- H01-P009：感染規模 → 重症化
- H01-P010：感染規模 → 重症化 → 医療逼迫
- H01-P011：感染規模 → 重症化 → 医療逼迫 → 死亡
- H01-P012：感染規模 → 重症化 → 死亡
- H01-P013：ワクチン → 感染規模 → 重症化
- H01-P014：ワクチン → 感染規模 → 重症化 → 医療逼迫
- H01-P015：ワクチン → 感染規模 → 重症化 → 医療逼迫 → 死亡
- H01-P016：ワクチン → 感染規模 → 重症化 → 死亡
- H01-P017：ワクチン → 重症化
- H01-P018：ワクチン → 重症化 → 医療逼迫
- H01-P019：ワクチン → 重症化 → 医療逼迫 → 死亡
- H01-P020：ワクチン → 重症化 → 死亡
- H01-P021：重症化 → 医療逼迫
- H01-P022：重症化 → 医療逼迫 → 死亡
- H01-P023：重症化 → 死亡
- H01-P024：医療逼迫 → 死亡
- H01-J01（同時モデル）：政策 × 予防行動 × ワクチン × 感染規模 × 重症化；policy and vaccine pathways; separate total and conditional associations

## H02 医療提供

**正式仮説：** 流行に伴う医療需要と供給の不均衡、診療制限・受診控えは、必要な医療を受けられない機会の増加と関連する。

- V：医療資源確保 → 受入能力 → 治療機会喪失の軽減（調整：感染需要、人口、病院特性；比較：施設・地域時系列；転帰：搬送困難/治療延期）
- H：感染需要 → 病床逼迫・受診控え → 救急困難・診断遅延（調整：診療科、年齢、医療資源；比較：同一分母・対象地域；転帰：搬送困難率/進行度）

**基本ネットワーク：** 感染規模 → 医療需要；医療需要 → 医療逼迫；医療供給能力 → 医療逼迫；医療逼迫 → 診療機会喪失；受診控え → 診療機会喪失；診療機会喪失 → 診断・治療遅延

**概念・対応項目**

- **感染規模**：報告陽性数・人口当たり率・推定感染数を区別
  - 対応：[E00-1 新規陽性者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)
  - 関連・代理（直接測定ではない）：[E00-4 検査陽性率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-4.csv)
- **医療需要**：入院・救急・外来の需要件数
  - 実搬送・受診・入院は利用実績で未充足需要を含まない。入院要請・搬送要請数が必要。
  - 関連・代理（直接測定ではない）：[A01-3 救急搬送人員](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A01-3.csv)；[A02-1 外来患者数及び延数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-1.csv)；[A02-2 新入院患者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-2.csv)；[A04-1 COVID-19実入院患者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-1.csv)
- **医療供給能力**：稼働病床・人員・受入可能数
  - 対応：[A04-3 即応病床数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-3.csv)；[A05-13 実際に稼働可能な医療資源](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A05-13.csv)
- **医療逼迫**：病床使用率・受入困難率を別測定
  - 対応：[A01-1 救急搬送困難事案件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)；[DERIVED-BED-OCCUPANCY 病床使用率（派生指標）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv)
  - 関連・代理（直接測定ではない）：[A01-6 病院収容所要時間](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A01-6.csv)；[A04-1 COVID-19実入院患者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-1.csv)；[A04-3 即応病床数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-3.csv)；[A05-13 実際に稼働可能な医療資源](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A05-13.csv)
- **受診控え**：必要な受診を見送った人の割合・理由
  - 受診不能と自ら延期を区別。必要受診の見送り理由、率。
  - 関連・代理（直接測定ではない）：[A02-14 医療を受けられなかった患者の割合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-14.csv)；[A02-1 外来患者数及び延数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-1.csv)
  - 限定補足：[LIT8:S07](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)
- **診療機会喪失**：未受診・搬送困難・延期の件数又は割合
  - 対応：[A02-14 医療を受けられなかった患者の割合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-14.csv)；[A01-1 救急搬送困難事案件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)
  - 関連・代理（直接測定ではない）：[A02-1 外来患者数及び延数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-1.csv)；[A02-2 新入院患者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-2.csv)；[A03-4 がん検診受診者数及び受診率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A03-4.csv)；[A01-6 病院収容所要時間](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A01-6.csv)；[B03-9 年齢・地域・所得・障害等による医療アクセスの差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-9.csv)
- **診断・治療遅延**：診断・治療までの日数、診断時病期
  - 対応：[A03-14 診断遅延](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A03-14.csv)
  - 関連・代理（直接測定ではない）：[A03-6 がん診断時の進行度](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A03-6.csv)

**検証経路候補**

- H02-P001：感染規模 → 医療需要 → 医療逼迫 → 診療機会喪失
- H02-P002：感染規模 → 医療需要 → 医療逼迫 → 診療機会喪失 → 診断・治療遅延
- H02-P003：医療需要 → 医療逼迫 → 診療機会喪失
- H02-P004：医療需要 → 医療逼迫 → 診療機会喪失 → 診断・治療遅延
- H02-P005：医療供給能力 → 医療逼迫 → 診療機会喪失
- H02-P006：医療供給能力 → 医療逼迫 → 診療機会喪失 → 診断・治療遅延
- H02-P007：医療逼迫 → 診療機会喪失
- H02-P008：医療逼迫 → 診療機会喪失 → 診断・治療遅延
- H02-P009：受診控え → 診療機会喪失
- H02-P010：受診控え → 診療機会喪失 → 診断・治療遅延
- H02-P011：診療機会喪失 → 診断・治療遅延
- H02-J01（同時モデル）：医療需要 × 医療供給能力 × 医療逼迫 × 診療機会喪失；demand and supply jointly

## H03 健康

**正式仮説：** 受診・予防医療の中断、社会的孤立、経済困窮はCOVID以外の健康上の不利益と関連する。

- V：健診・介護継続/社会支援 → 早期受診・孤立緩和 → 健康維持（調整：事前疾患、年齢、所得；比較：比較可能な支援・非支援群；転帰：健康/疾病負担）
- H：制限・感染不安・失業 → 受診中断・孤立・困窮 → 非COVID健康被害（調整：流行、人口構成、事前傾向；比較：パンデミック前基準；転帰：精神健康/死亡等）

**基本ネットワーク：** 行動制限 → 医療中断；行動制限 → 社会的孤立；経済困窮 → 社会的孤立；経済困窮 → 精神健康；医療中断 → 身体健康；社会的孤立 → 精神健康；社会的孤立 → 身体健康；社会・医療支援 → 医療中断；社会・医療支援 → 社会的孤立

**概念・対応項目**

- **行動制限**：外出・営業・集会等の制限日数・対象・強度
  - 対応：[P01-2 Stringency Index](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[P01-6 緊急事態宣言の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[P01-7 まん延防止等重点措置の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[P01-8 学校閉鎖政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[P01-10 営業時間短縮要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[P01-12 外出自粛要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[P01-18 隔離政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)
- **医療中断**：必要な診療・健診・介護の中断割合
  - 受診・健診・介護利用減は中断の代理。必要者の継続・中断の直接追跡が必要。
  - 関連・代理（直接測定ではない）：[A02-14 医療を受けられなかった患者の割合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-14.csv)；[A02-1 外来患者数及び延数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-1.csv)；[A02-2 新入院患者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-2.csv)；[A03-4 がん検診受診者数及び受診率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A03-4.csv)；[H04-5 介護サービス利用者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H04-5.csv)；[H04-9 障害福祉サービス利用状況](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H04-9.csv)；[H05-5 乳幼児健診受診率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H05-5.csv)；[H05-6 小児定期予防接種率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H05-6.csv)
  - 限定補足：[LIT8:S07](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)
- **社会的孤立**：交流頻度・孤立尺度・孤独尺度を区別
  - 孤独感と社会的孤立は別。対面交流頻度、ネットワーク規模、客観的孤立測定不足。
  - 関連・代理（直接測定ではない）：[H02-8 孤独感](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-8.csv)；[C07-9 文化活動及びスポーツ活動への参加機会](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C07-9.csv)
  - 限定補足：[ST3:volunteering_192.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/volunteering_192.csv)
- **経済困窮**：所得不足・食料住宅困窮等の実測割合
  - 対応：[C05-8 貧困率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-8.csv)
  - 関連・代理（直接測定ではない）：[C03-6 生活保護申請件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-6.csv)；[C05-4 世帯所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)
  - 限定補足：[ST3:support_application_12.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/support_application_12.csv)
- **社会・医療支援**：支援種類別の利用・提供実績
  - サービス提供・給付に限った代理。孤立軽減・受診継続支援の実利用、対象者母数を要する。
  - 関連・代理（直接測定ではない）：[H04-5 介護サービス利用者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H04-5.csv)；[H04-9 障害福祉サービス利用状況](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H04-9.csv)；[C03-1 雇用調整助成金支給件数及び支給額](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)；[B02-12 人権保障のための例外措置](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-12.csv)
- **身体健康**：疾患別死亡・罹患・身体機能等を別測定
  - 対応：[H01-1 全死因死亡者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-1.csv)；[H01-2 死因別死亡者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-2.csv)；[H01-8 年齢別・性別死亡率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-8.csv)；[H01-12 疾病負担](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/H01-12.csv)；[H04-1 フレイルの発生及び進行](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H04-1.csv)；[H06-1 インフルエンザ患者報告数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H06-1.csv)；[H06-2 RSウイルス感染症](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H06-2.csv)
  - 関連・代理（直接測定ではない）：[H01-3 超過死亡](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-3.csv)；[H03-7 身体活動量](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-7.csv)；[H05-5 乳幼児健診受診率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H05-5.csv)；[H05-6 小児定期予防接種率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H05-6.csv)
- **精神健康**：抑うつ・不安尺度、自殺死亡等を別測定
  - 対応：[H02-3 抑うつ症状の有症率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-3.csv)；[H02-11 自殺死亡数及び死亡率の公的集計](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-11.csv)
  - 関連・代理（直接測定ではない）：[H02-8 孤独感](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-8.csv)；[B01-7 心理的負担](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-7.csv)

**検証経路候補**

- H03-P001：行動制限 → 医療中断 → 身体健康
- H03-P002：行動制限 → 社会的孤立 → 精神健康
- H03-P003：行動制限 → 社会的孤立 → 身体健康
- H03-P004：医療中断 → 身体健康
- H03-P005：社会的孤立 → 精神健康
- H03-P006：社会的孤立 → 身体健康
- H03-P007：経済困窮 → 社会的孤立 → 精神健康
- H03-P008：経済困窮 → 社会的孤立 → 身体健康
- H03-P009：経済困窮 → 精神健康
- H03-P010：社会・医療支援 → 医療中断 → 身体健康
- H03-P011：社会・医療支援 → 社会的孤立 → 精神健康
- H03-P012：社会・医療支援 → 社会的孤立 → 身体健康
- H03-J01（同時モデル）：医療中断 × 社会的孤立 × 経済困窮 × 精神健康；multiple exposure candidates; no automatic mediator adjustment

## H04 経済

**正式仮説：** 行動制限および感染不安による消費・需要減少は実質経済活動・企業経営の悪化と関連し、接触集約産業ほど関連が強い可能性がある。

- V：経済活動継続支援・非接触化 → 売上維持 → 倒産抑制（調整：産業、需要、供給制約；比較：業種・地域時系列；転帰：企業存続/売上）
- H：制限・感染不安 → 人流・需要減少 → 売上減少 → 倒産・休廃業（調整：流行、国際情勢、物価；比較：産業差・季節性；転帰：経済生活/企業存続）

**基本ネットワーク：** 行動制限 → 消費需要；感染不安 → 消費需要；消費需要 → 企業売上；企業売上 → 資金繰り；経済維持策 → 企業売上；経済維持策 → 資金繰り；資金繰り → 企業存続

**概念・対応項目**

- **行動制限**：外出・営業・集会等の制限日数・対象・強度
  - 対応：[P01-2 Stringency Index](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[P01-6 緊急事態宣言の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[P01-7 まん延防止等重点措置の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[P01-8 学校閉鎖政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[P01-10 営業時間短縮要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[P01-12 外出自粛要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[P01-18 隔離政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)
- **感染不安**：調査による感染への不安尺度
  - 感染への不安の直接調査、反復時点・地域。受診減調査は単一調査に限定。
  - 限定補足：[LIT8:S07](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)
- **消費需要**：実質消費支出・需要量
  - 実質家計消費・業種別需要量。名目売上・名目消費と実質消費を混同しない。月次実質系列不足。
  - 限定補足：[ST3:real_consumption_yearly_33.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/real_consumption_yearly_33.csv)；[ST2:economy_baseline_72.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/economy_baseline_72.csv)
- **企業売上**：業種別実質売上・売上変化
  - 対応：[C04-9 飲食店売上高](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-9.csv)
- **経済維持策**：営業継続策・給付等の実施又は利用
  - 対応：[C03-1 雇用調整助成金支給件数及び支給額](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)
  - 関連・代理（直接測定ではない）：[P01-23 政策の例外規定](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-23.csv)
- **資金繰り**：資金不足・資金繰り判断指数
  - 企業の資金不足率、資金繰り判断DI、企業レベル流動性。資金繰りを売上で置換しない。
- **企業存続**：倒産・休廃業率、存続割合
  - 対応：[C04-1 全国企業倒産件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-1.csv)；[C04-4 業種別倒産件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-4.csv)

**検証経路候補**

- H04-P001：行動制限 → 消費需要
- H04-P002：行動制限 → 消費需要 → 企業売上
- H04-P003：行動制限 → 消費需要 → 企業売上 → 資金繰り → 企業存続
- H04-P004：感染不安 → 消費需要
- H04-P005：感染不安 → 消費需要 → 企業売上
- H04-P006：感染不安 → 消費需要 → 企業売上 → 資金繰り → 企業存続
- H04-P007：消費需要 → 企業売上
- H04-P008：消費需要 → 企業売上 → 資金繰り → 企業存続
- H04-P009：企業売上 → 資金繰り → 企業存続
- H04-P010：経済維持策 → 企業売上
- H04-P011：経済維持策 → 企業売上 → 資金繰り → 企業存続
- H04-P012：経済維持策 → 資金繰り → 企業存続
- H04-P013：資金繰り → 企業存続
- H04-J01（同時モデル）：行動制限 × 感染不安 × 消費需要 × 企業売上；separate voluntary and policy associations

## H05 雇用・家計

**正式仮説：** 経済活動の縮小は雇用・実質賃金・世帯所得の悪化や生活困窮と関連し、雇用形態・所得等によって負担が異なる。

- V：雇用・家計支援 → 休業補償・所得維持 → 貧困・失業緩和（調整：受給資格、事前所得、産業；比較：受給選択バイアス；転帰：失業/生活困窮）
- H：需要減少 → 売上・労働時間減少 → 失業・所得減少 → 困窮（調整：価格、雇用形態、世帯；比較：同一母集団；転帰：困窮/失業）

**基本ネットワーク：** 経済活動 → 雇用；経済活動 → 労働時間；労働時間 → 賃金；雇用 → 世帯所得；賃金 → 世帯所得；生活支援 → 世帯所得；生活支援 → 生活困窮；世帯所得 → 生活困窮

**概念・対応項目**

- **経済活動**：実質GDP・産業別生産活動
  - 対応：[X01-19 国内外の経済情勢](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-19.csv)
- **雇用**：就業・失業・離職率
  - 対応：[C02-2 完全失業率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-2.csv)；[C02-6 非正規雇用者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-6.csv)；[C02-15 業種別雇用変化](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-15.csv)
- **労働時間**：実労働時間・休業時間
  - 休業者数は時間ではない。実労働時間、休業時間の産業・雇用形態別系列が必要。
  - 関連・代理（直接測定ではない）：[C02-4 休業者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-4.csv)
- **賃金**：名目・実質賃金を区別
  - 名目賃金と実質賃金指数を区別。既存正式109外の実質賃金CSVあり、対象事業所・季節性検証。
  - 限定補足：[PATH:data/curated/c02/c02_real_wage_index_2017_2024_6b3c6cf3dc54_run21.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/curated/c02/c02_real_wage_index_2017_2024_6b3c6cf3dc54_run21.csv)；[ST2:economy_baseline_72.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/economy_baseline_72.csv)
- **世帯所得**：世帯可処分所得・等価所得
  - 対応：[C05-4 世帯所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)；[C05-9 所得格差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-9.csv)
- **生活支援**：給付・貸付・相談等の実利用
  - 雇用調整助成金は企業向け、世帯向け実受給と区別。世帯への給付・貸付・相談の実利用数不足。
  - 関連・代理（直接測定ではない）：[C03-1 雇用調整助成金支給件数及び支給額](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)；[C03-13 支援を受けられなかった人の割合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-13.csv)；[C03-6 生活保護申請件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-6.csv)
  - 限定補足：[ST3:support_application_12.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/support_application_12.csv)
- **生活困窮**：貧困・食料住宅困窮・生活保護申請を別測定
  - 対応：[C05-8 貧困率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-8.csv)
  - 関連・代理（直接測定ではない）：[C03-6 生活保護申請件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-6.csv)；[C05-4 世帯所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)

**検証経路候補**

- H05-P001：経済活動 → 雇用
- H05-P002：経済活動 → 雇用 → 世帯所得
- H05-P003：経済活動 → 雇用 → 世帯所得 → 生活困窮
- H05-P004：経済活動 → 労働時間 → 賃金
- H05-P005：経済活動 → 労働時間 → 賃金 → 世帯所得
- H05-P006：経済活動 → 労働時間 → 賃金 → 世帯所得 → 生活困窮
- H05-P007：雇用 → 世帯所得
- H05-P008：雇用 → 世帯所得 → 生活困窮
- H05-P009：労働時間 → 賃金
- H05-P010：労働時間 → 賃金 → 世帯所得
- H05-P011：労働時間 → 賃金 → 世帯所得 → 生活困窮
- H05-P012：賃金 → 世帯所得
- H05-P013：賃金 → 世帯所得 → 生活困窮
- H05-P014：世帯所得 → 生活困窮
- H05-P015：生活支援 → 世帯所得
- H05-P016：生活支援 → 世帯所得 → 生活困窮
- H05-P017：生活支援 → 生活困窮
- H05-J01（同時モデル）：雇用 × 賃金 × 世帯所得 × 生活困窮；parallel income channels

## H06 経済支援

**正式仮説：** 需要減少・休業等が同程度の比較可能な集団で、経済支援へのアクセスが良い場合、雇用・企業・家計の不利益は小さい可能性がある。支援から漏れた集団にも注目する。

- V：支援アクセス → 申請・受給 → 雇用・企業・家計損失の軽減（調整：需要ショック、適格性；比較：実受給と申請の区別；転帰：倒産/失業/困窮）
- H：支援要件・事務負担 → 受給漏れ・遅延 → 生活/企業損失（調整：事前所得、企業規模；比較：制度記録と経験実測；転帰：未支援による困窮）

**基本ネットワーク：** 経済的損失 → 支援アクセス；経済的損失 → 生活・企業転帰；制度設計 → 支援アクセス；支援アクセス → 実受給；実受給 → 資金・所得維持；資金・所得維持 → 生活・企業転帰

**概念・対応項目**

- **経済的損失**：支援前の売上・所得・雇用の減少
  - 介入前後差の単なる時系列と反実仮想損失を区別。支援前の個体別売上・雇用・所得が必要。
  - 関連・代理（直接測定ではない）：[C04-9 飲食店売上高](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-9.csv)；[C02-2 完全失業率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-2.csv)；[C02-15 業種別雇用変化](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-15.csv)；[C05-4 世帯所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)
- **制度設計**：適格条件・給付額・申請手続・期限
  - 適格条件・支援額・手続・期限を制度ごとにコード化。支給累計だけでは制度設計を測れない。
  - 関連・代理（直接測定ではない）：[C03-1 雇用調整助成金支給件数及び支給額](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)；[G01-4 政策決定の科学的根拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/G01-4.csv)；[G01-8 政策の事後検証資料](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/G01-8.csv)
- **支援アクセス**：適格者の認知・申請可能性・申請率
  - 認知・申請可能性・適格者申請率。相談件数は受給率ではない。
  - 関連・代理（直接測定ではない）：[C03-13 支援を受けられなかった人の割合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-13.csv)
  - 限定補足：[ST3:support_application_12.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/support_application_12.csv)
- **実受給**：適格者中の受給率・受給額・時期
  - 対応：[C03-1 雇用調整助成金支給件数及び支給額](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)
- **資金・所得維持**：支援後の資金残高・所得変化を別測定
  - 支援前後の同一個体資金残高・所得変化。全国平均や売上のみから維持を推定しない。
  - 関連・代理（直接測定ではない）：[C05-4 世帯所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)；[C04-9 飲食店売上高](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-9.csv)
- **生活・企業転帰**：困窮・雇用・倒産を個別に測定
  - 対応：[C05-8 貧困率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-8.csv)；[C02-2 完全失業率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-2.csv)；[C02-15 業種別雇用変化](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-15.csv)；[C04-1 全国企業倒産件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-1.csv)；[C04-4 業種別倒産件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-4.csv)
  - 関連・代理（直接測定ではない）：[C03-6 生活保護申請件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-6.csv)

**検証経路候補**

- H06-P001：経済的損失 → 支援アクセス → 実受給
- H06-P002：経済的損失 → 支援アクセス → 実受給 → 資金・所得維持 → 生活・企業転帰
- H06-P003：経済的損失 → 生活・企業転帰
- H06-P004：制度設計 → 支援アクセス → 実受給
- H06-P005：制度設計 → 支援アクセス → 実受給 → 資金・所得維持 → 生活・企業転帰
- H06-P006：支援アクセス → 実受給
- H06-P007：支援アクセス → 実受給 → 資金・所得維持 → 生活・企業転帰
- H06-P008：実受給 → 資金・所得維持 → 生活・企業転帰
- H06-P009：資金・所得維持 → 生活・企業転帰
- H06-J01（同時モデル）：経済的損失 × 制度設計 × 支援アクセス × 実受給 × 生活・企業転帰；selection and pre-support loss

## H07 教育

**正式仮説：** 実休校・学習機会の減少は教育機会・発達・児童の健康上の不利益と関連し、家庭資源によって関係が異なる。

- V：ICT・補習・代替授業 → 学習継続 → 学力/発達維持（調整：家庭資源、事前学力；比較：学力年度等価性；転帰：学力/児童健康）
- H：実休校 → 学習時間・運動・画面時間 → 学力・健康損失（調整：所得、学年、地域；比較：休校実績と政策を区別；転帰：学力/視力/健康）

**基本ネットワーク：** 実休校 → 学習機会；実休校 → 生活・交流環境；代替学習支援 → 学習機会；家庭資源 → 学習機会；家庭資源 → 生活・交流環境；学習機会 → 学力・教育機会；生活・交流環境 → 児童健康・発達；生活・交流環境 → 学力・教育機会

**概念・対応項目**

- **実休校**：学校別の実際の休校日数
  - 対応：[C01-9 休校日数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-9.csv)
  - 関連・代理（直接測定ではない）：[P01-8 学校閉鎖政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)
- **代替学習支援**：オンライン授業・補習・端末利用実績
  - オンライン授業実施、端末・補習・利用時間。ICT集計は整備状況と実利用を区別。
  - 限定補足：CSVなし
- **学習機会**：授業・学習時間・教材アクセス
  - 授業時間・自宅学習時間・教材アクセス。欠席・学力格差は代理のみ。
  - 関連・代理（直接測定ではない）：[C01-12 不登校児童生徒数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-12.csv)；[C01-16 家庭環境及び所得別学力格差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-16.csv)
- **生活・交流環境**：運動・画面時間・交流頻度を別測定
  - 対応：[H03-7 身体活動量](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-7.csv)；[C07-9 文化活動及びスポーツ活動への参加機会](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C07-9.csv)
  - 関連・代理（直接測定ではない）：[H02-8 孤独感](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-8.csv)
- **家庭資源**：所得・端末・保護者支援を別測定
  - 対応：[C05-4 世帯所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)
  - 関連・代理（直接測定ではない）：[C01-16 家庭環境及び所得別学力格差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-16.csv)；[X01-5 所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-5.csv)
- **学力・教育機会**：比較可能な得点・出席・進学等
  - 対応：[C01-1 全国学力・学習状況調査得点](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-1.csv)；[C01-12 不登校児童生徒数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-12.csv)；[C01-16 家庭環境及び所得別学力格差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-16.csv)
- **児童健康・発達**：視力・体力・睡眠・心理・発達指標
  - 対応：[H03-1 小学生の裸眼視力](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-1.csv)；[H03-16 社会性及び発達への影響](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-16.csv)
  - 関連・代理（直接測定ではない）：[H03-7 身体活動量](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-7.csv)；[H05-5 乳幼児健診受診率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H05-5.csv)；[H05-6 小児定期予防接種率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H05-6.csv)

**検証経路候補**

- H07-P001：実休校 → 学習機会 → 学力・教育機会
- H07-P002：実休校 → 生活・交流環境 → 児童健康・発達
- H07-P003：実休校 → 生活・交流環境 → 学力・教育機会
- H07-P004：代替学習支援 → 学習機会 → 学力・教育機会
- H07-P005：学習機会 → 学力・教育機会
- H07-P006：生活・交流環境 → 児童健康・発達
- H07-P007：生活・交流環境 → 学力・教育機会
- H07-P008：家庭資源 → 学習機会 → 学力・教育機会
- H07-P009：家庭資源 → 生活・交流環境 → 児童健康・発達
- H07-P010：家庭資源 → 生活・交流環境 → 学力・教育機会
- H07-J01（同時モデル）：実休校 × 代替学習支援 × 家庭資源 × 学習機会 × 学力・教育機会；effect modification by household resources

## H08 社会構造

**正式仮説：** 感染不安・規範意識・非難への懸念と感染予防行動、差別・排除・社会的孤立の双方に関連があり得る。地域の結束・社会的信頼の関連方向は必ずしも一様でない。

- V：社会的信頼・相互扶助 → 協力・孤立軽減 → 健康/社会生活（調整：感染不安、所得、選択；比較：直接実測と定性資料；転帰：健康/社会参加）
- H：規範圧力・非難懸念 → 差別・申告忌避・孤立 → 受診/精神健康損失（調整：職業、感染経験、地域；比較：5W1H・コードブック；転帰：受診機会/健康/権利）

**基本ネットワーク：** 感染不安 → 予防協力；感染不安 → 差別・排除；社会規範 → 予防協力；社会規範 → 差別・排除；社会的信頼 → 予防協力；社会的信頼 → 社会的孤立；予防協力 → 健康・権利；差別・排除 → 申告忌避；差別・排除 → 社会的孤立；差別・排除 → 健康・権利；申告忌避 → 健康・権利；社会的孤立 → 健康・権利

**概念・対応項目**

- **感染不安**：調査による感染への不安尺度
  - 感染への不安の直接調査、反復時点・地域。受診減調査は単一調査に限定。
  - 限定補足：[LIT8:S07](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)
- **社会規範**：規範認識・同調圧力の直接調査
  - 規範の認識・同調圧力の直接尺度、行為者/他者規範を区別。原著集計のみ、個票・反復地域値不足。
  - 限定補足：[LIT8:S01/S02/S03/S08](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)
- **社会的信頼**：対人・制度信頼の調査尺度
  - 対人・政府・医療機関信頼尺度。地域参加は信頼の代理に過ぎない。
  - 限定補足：[LIT8:S06](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)；[ST3:volunteering_192.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/volunteering_192.csv)；[ST3:source_access_register.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/source_access_register.csv)
- **予防協力**：予防行動の実施率・協力意識を区別
  - 自己申告予防行動率、協力意識、集団の遵守。人流は移動のみ。
  - 関連・代理（直接測定ではない）：[P02-1 人流](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P02-1.csv)；[P02-13 自発的な行動変容](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P02-13.csv)
  - 限定補足：[LIT8:S01/S02](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)
- **差別・排除**：差別経験・排除経験・態度を別測定
  - 対応：[B02-9 感染者及び関係者への差別](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-9.csv)
  - 限定補足：[LIT8:S03/S04/S05](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv)；[ST2:jna_stratified_30.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/jna_stratified_30.csv)；[ST2:cao_q19_stratified_135.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/cao_q19_stratified_135.csv)；[ST2:moj_case_5w1h_6.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage2_20261217/moj_case_5w1h_6.csv)
- **申告忌避**：感染申告を避けた経験・意向
  - 感染申告を避けた経験・意向と理由。感染不安や予期差別から申告忌避を推定しない。
- **社会的孤立**：交流頻度・孤立尺度・孤独尺度を区別
  - 孤独感と社会的孤立は別。対面交流頻度、ネットワーク規模、客観的孤立測定不足。
  - 関連・代理（直接測定ではない）：[H02-8 孤独感](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-8.csv)；[C07-9 文化活動及びスポーツ活動への参加機会](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C07-9.csv)
  - 限定補足：[ST3:volunteering_192.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/volunteering_192.csv)
- **健康・権利**：健康転帰・医療機会・尊厳侵害を個別測定
  - 対応：[H01-1 全死因死亡者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-1.csv)；[H02-3 抑うつ症状の有症率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-3.csv)；[H02-11 自殺死亡数及び死亡率の公的集計](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-11.csv)；[A02-14 医療を受けられなかった患者の割合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-14.csv)；[B02-6 インフォームド・コンセントへの影響](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-6.csv)；[B02-9 感染者及び関係者への差別](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-9.csv)；[B03-9 年齢・地域・所得・障害等による医療アクセスの差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-9.csv)

**検証経路候補**

- H08-P001：感染不安 → 予防協力 → 健康・権利
- H08-P002：感染不安 → 差別・排除
- H08-P003：感染不安 → 差別・排除 → 申告忌避
- H08-P004：感染不安 → 差別・排除 → 申告忌避 → 健康・権利
- H08-P005：感染不安 → 差別・排除 → 社会的孤立
- H08-P006：感染不安 → 差別・排除 → 社会的孤立 → 健康・権利
- H08-P007：感染不安 → 差別・排除 → 健康・権利
- H08-P008：社会規範 → 予防協力 → 健康・権利
- H08-P009：社会規範 → 差別・排除
- H08-P010：社会規範 → 差別・排除 → 申告忌避
- H08-P011：社会規範 → 差別・排除 → 申告忌避 → 健康・権利
- H08-P012：社会規範 → 差別・排除 → 社会的孤立
- H08-P013：社会規範 → 差別・排除 → 社会的孤立 → 健康・権利
- H08-P014：社会規範 → 差別・排除 → 健康・権利
- H08-P015：社会的信頼 → 予防協力 → 健康・権利
- H08-P016：社会的信頼 → 社会的孤立
- H08-P017：社会的信頼 → 社会的孤立 → 健康・権利
- H08-P018：予防協力 → 健康・権利
- H08-P019：差別・排除 → 申告忌避
- H08-P020：差別・排除 → 申告忌避 → 健康・権利
- H08-P021：差別・排除 → 社会的孤立
- H08-P022：差別・排除 → 社会的孤立 → 健康・権利
- H08-P023：差別・排除 → 健康・権利
- H08-P024：申告忌避 → 健康・権利
- H08-P025：社会的孤立 → 健康・権利
- H08-J01（同時モデル）：感染不安 × 社会規範 × 社会的信頼 × 差別・排除 × 健康・権利；direct measurement and separate outcomes

## H09 人権・医療倫理

**正式仮説：** 面会・隔離等の制限と患者・市民の自己決定・家族交流・医療者の安全保障に関連があり、例外・意思決定支援が不利益を軽減する可能性がある。

- V：面会例外・意思決定支援・PPE → 交流・同意・安全 → 権利と健康維持（調整：施設、病状、感染状況；比較：制度規定と運用区別；転帰：交流/自己決定/安全）
- H：面会・隔離制限・資源配分 → 家族交流/意思決定制約 → 権利・健康損失（調整：施設、病状、逼迫；比較：経験と規範評価区別；転帰：自己決定/治療機会）

**基本ネットワーク：** 感染状況 → 面会・隔離制限；感染状況 → 医療逼迫；面会・隔離制限 → 交流・参加機会；例外・支援措置 → 交流・参加機会；例外・支援措置 → 自己決定・権利；例外・支援措置 → 医療者安全・健康；交流・参加機会 → 自己決定・権利；医療逼迫 → 資源配分；資源配分 → 自己決定・権利；医療逼迫 → 医療者安全・健康

**概念・対応項目**

- **感染状況**：感染規模と同定義の場合のみ共有
  - 対応：[E00-1 新規陽性者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)
  - 関連・代理（直接測定ではない）：[E00-4 検査陽性率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-4.csv)；[E00-7 重症者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-7.csv)
- **面会・隔離制限**：施設別面会条件・隔離期間
  - 対応：[B02-1 面会制限実施率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-1.csv)；[B02-11 隔離等による権利制限](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-11.csv)；[P01-18 隔離政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)
- **医療逼迫**：病床使用率・受入困難率を別測定
  - 対応：[A01-1 救急搬送困難事案件数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)；[DERIVED-BED-OCCUPANCY 病床使用率（派生指標）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv)
  - 関連・代理（直接測定ではない）：[A01-6 病院収容所要時間](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A01-6.csv)；[A04-1 COVID-19実入院患者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-1.csv)；[A04-3 即応病床数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-3.csv)；[A05-13 実際に稼働可能な医療資源](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A05-13.csv)
- **例外・支援措置**：面会例外・意思決定支援・PPE等を別測定
  - 対応：[P01-23 政策の例外規定](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-23.csv)；[B02-4 終末期患者への面会例外](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-4.csv)；[B02-12 人権保障のための例外措置](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-12.csv)；[B01-11 医療従事者の安全確保状況](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-11.csv)
  - 関連・代理（直接測定ではない）：[NEW-SUPPLY-01 一般感染対策用品の需給バランス及び配分格差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/NEW-SUPPLY-01.csv)
- **交流・参加機会**：面会実績・社会参加頻度
  - 対応：[C07-9 文化活動及びスポーツ活動への参加機会](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C07-9.csv)
  - 関連・代理（直接測定ではない）：[B02-1 面会制限実施率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-1.csv)；[B02-4 終末期患者への面会例外](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-4.csv)
- **資源配分**：治療資源の配分基準・実際の受入
  - 対応：[B03-1 トリアージ指針](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-1.csv)；[B03-10 配分指針の実際の運用状況](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-10.csv)
  - 関連・代理（直接測定ではない）：[A04-3 即応病床数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-3.csv)；[NEW-SUPPLY-01 一般感染対策用品の需給バランス及び配分格差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/NEW-SUPPLY-01.csv)
- **自己決定・権利**：意思確認・同意・治療機会・権利侵害を別測定
  - 対応：[B02-6 インフォームド・コンセントへの影響](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-6.csv)；[B03-9 年齢・地域・所得・障害等による医療アクセスの差](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-9.csv)
  - 関連・代理（直接測定ではない）：[B02-11 隔離等による権利制限](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-11.csv)；[B02-4 終末期患者への面会例外](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-4.csv)；[B03-10 配分指針の実際の運用状況](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-10.csv)
- **医療者安全・健康**：職業感染・労働負担・精神健康を別測定
  - 対応：[B01-7 心理的負担](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-7.csv)
  - 関連・代理（直接測定ではない）：[B01-11 医療従事者の安全確保状況](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-11.csv)；[B01-5 時間外労働](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-5.csv)

**検証経路候補**

- H09-P001：感染状況 → 面会・隔離制限 → 交流・参加機会
- H09-P002：感染状況 → 面会・隔離制限 → 交流・参加機会 → 自己決定・権利
- H09-P003：感染状況 → 医療逼迫 → 資源配分 → 自己決定・権利
- H09-P004：感染状況 → 医療逼迫 → 医療者安全・健康
- H09-P005：面会・隔離制限 → 交流・参加機会
- H09-P006：面会・隔離制限 → 交流・参加機会 → 自己決定・権利
- H09-P007：医療逼迫 → 資源配分 → 自己決定・権利
- H09-P008：医療逼迫 → 医療者安全・健康
- H09-P009：例外・支援措置 → 交流・参加機会
- H09-P010：例外・支援措置 → 交流・参加機会 → 自己決定・権利
- H09-P011：例外・支援措置 → 自己決定・権利
- H09-P012：例外・支援措置 → 医療者安全・健康
- H09-P013：交流・参加機会 → 自己決定・権利
- H09-P014：資源配分 → 自己決定・権利
- H09-J01（同時モデル）：感染状況 × 面会・隔離制限 × 例外・支援措置 × 交流・参加機会 × 自己決定・権利；exceptions and baseline severity

## H10 格差・代替

**正式仮説：** 同程度の事前流行状態でも、便益と損失の分布・持続・回復は年齢・所得・障害・性別・地域・産業・政策組合せによって異なる。より負担の少ない代替対策の候補を比較する。

- V：同等の事前流行 × 代替対策・支援 → H01–09最終結果の差（調整：事前格差、地域・時点；比較：独立得点・重複検定禁止；転帰：H01–09の倫理アウトカム）
- H：政策/流行 × 年齢・所得・障害・産業・地域 → 損失・回復の偏り（調整：事前格差、標本選択；比較：交互作用・支持領域確認；転帰：H01–09の倫理アウトカム）

**基本ネットワーク：** 事前流行 → 政策選択；事前流行 → H01–09便益；事前流行 → H01–09損失；政策選択 → H01–09便益；政策選択 → H01–09損失；支援・例外 → H01–09便益；支援・例外 → H01–09損失；集団属性 → H01–09便益；集団属性 → H01–09損失；H01–09損失 → 持続・回復

**概念・対応項目**

- **事前流行**：政策開始前の感染規模・重症状況
  - 対応：[E00-1 新規陽性者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)；[E00-7 重症者数](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-7.csv)
  - 関連・代理（直接測定ではない）：[E00-4 検査陽性率](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-4.csv)；[E00-12 変異株構成比](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-12.csv)
- **政策選択**：政策種類・強度・期間
  - 対応：[P01-2 Stringency Index](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[P01-6 緊急事態宣言の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[P01-7 まん延防止等重点措置の発出・適用・解除](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[P01-8 学校閉鎖政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[P01-10 営業時間短縮要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[P01-12 外出自粛要請](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[P01-18 隔離政策](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)；[P01-20 政策対象地域及び対象人口](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-20.csv)；[P01-22 政策の法的拘束力](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-22.csv)
- **支援・例外**：支援制度・例外措置の実施・利用
  - 対応：[C03-1 雇用調整助成金支給件数及び支給額](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)；[P01-23 政策の例外規定](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-23.csv)；[B02-4 終末期患者への面会例外](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-4.csv)；[B02-12 人権保障のための例外措置](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-12.csv)
  - 関連・代理（直接測定ではない）：[B01-11 医療従事者の安全確保状況](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-11.csv)
- **集団属性**：年齢・性別・所得・地域等を別分類
  - 対応：[A05-1 全国及び都道府県別人口](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A05-1.csv)；[A05-2 年齢階級別人口](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A05-2.csv)；[X01-1 全国・都道府県・市区町村](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-1.csv)；[X01-3 年齢](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-3.csv)；[X01-4 性別](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-4.csv)；[X01-5 所得](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-5.csv)；[X01-12 障害の有無](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-12.csv)；[X01-13 基礎疾患](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-13.csv)
- **H01–09便益**：各仮説の有益な転帰を個別参照
  - H01–H09の転帰を再利用
- **H01–09損失**：各仮説の不利益転帰を個別参照
  - H01–H09の転帰を再利用
- **持続・回復**：転帰の持続期間・基準水準への回復
  - 政策解除後効果の公表推定と転帰の回復を区別。後遺症追跡は疾患別回復の限定的候補。
  - 関連・代理（直接測定ではない）：[P03-9 政策解除後の効果持続期間](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P03-9.csv)；[H01-11 COVID-19後遺症](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-11.csv)；[X01-20 パンデミック以前からの長期的傾向](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-20.csv)

**検証経路候補**

- 属性：年齢、性別、所得、障害、地域、産業、雇用形態；比較：政策種類、強度、期間、支援、例外；既存転帰再利用、独立得点なし。

## 追加概念（基本ネットワーク外）

- **後遺症**：感染経験者の3/12/24か月自己申告症状率、地域・年齢別、人口全体の長期症状発生率ではない
  - 対応：[H01-11 COVID-19後遺症](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-11.csv)
- **実質GDP**：暦年/年度、基準年・改定版を固定
  - 対応：[X01-19 国内外の経済情勢](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-19.csv)
- **申請負担**：手続時間・書類数・申請困難理由、制度別
  - 手続時間・書類数・申請困難理由、制度別。申請割合から負担推定不可。
- **未受給**：適格者の未受給率（分子・分母）なし
  - 適格者の未受給率（分子・分母）なし。申請予定/未予定は未受給ではない。
  - 限定補足：[ST3:support_application_12.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/support_application_12.csv)
- **公的実支出**：実支給額は特定支援制度のみ、行政全体の実支出・予算・執行を分離
  - 対応：[C03-1 雇用調整助成金支給件数及び支給額](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)
- **感染情報管理**：情報の収集目的、共有範囲、公開・匿名化・不正アクセス実績
  - 情報の収集目的、共有範囲、公開・匿名化・不正アクセス実績。行政事例は管理体制の時系列ではない。
  - 限定補足：[ST3:case_evidence_rule_6.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/case_evidence_rule_6.csv)
- **プライバシー侵害**：認定された個別事例、調査判断・措置を区別
  - 認定された個別事例、調査判断・措置を区別。全国有病率の分母なし。
  - 限定補足：[ST3:case_evidence_rule_6.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/ethics_redesign_stage3_20261217/case_evidence_rule_6.csv)
- **労働負担**：時間外労働の分布、公表上位境界値
  - 対応：[B01-5 時間外労働](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-5.csv)
- **医療者健康**：心理負担、職業感染、健康状態別
  - 対応：[B01-7 心理的負担](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-7.csv)

## 仮説横断経路

- CROSS-1：行動制限 → 消費需要 → 企業売上 → 経済活動 → 雇用 → 世帯所得 → 生活困窮 → 精神健康
- CROSS-2：政策 → 予防行動 → 感染規模 → 医療需要 → 医療逼迫 → 診療機会喪失 → 医療中断 → 身体健康
- CROSS-3：社会規範 → 差別・排除 → 申告忌避 → 受診控え → 診療機会喪失 → 医療中断 → 身体健康
- CROSS-4：制度設計 → 支援アクセス → 実受給 → 生活支援 → 世帯所得 → 生活困窮 → 精神健康
- CROSS-5：消費需要 → 企業売上 → 経済活動 → 雇用 → 世帯所得 → 家庭資源 → 学習機会 → 学力・教育機会

## 正本出典

- [management/ETHICS_HYPOTHESIS_CONCEPT_NETWORKS_20261217.json](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_CONCEPT_NETWORKS_20261217.json)（Blob b2fa47f1a2a5c177c1dbafecd7e772c757a8eb4f）
- [management/ETHICS_HYPOTHESIS_NETWORK_PATHS_20261217.json](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_NETWORK_PATHS_20261217.json)（Blob c1e09bb63c95dc9d23e353daa9bb1c15dc4412eb）
- [management/MASTER_DATA_CATALOG.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/MASTER_DATA_CATALOG.csv)（Blob 24831164cc744a0642917946e6e651da170529fb）
- [management/ETHICS_HYPOTHESIS_MEASUREMENT_EVIDENCE_20261217.json](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_MEASUREMENT_EVIDENCE_20261217.json)（Blob 3440fe36c34a4944500cdff45bf67d164254d0bc）
- [docs/RESEARCH_MASTER_PLAN_20261217.md](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/RESEARCH_MASTER_PLAN_20261217.md)（Blob 79d4458b1b8a1a9f00296128cd4affc9ed4c82f8）
