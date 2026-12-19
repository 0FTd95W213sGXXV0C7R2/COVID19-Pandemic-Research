# 10仮説・立証過程（第3.13節準拠）

記録日時JST：2026-12-17T23:46:49.571+09:00

[最上位計画第3.13節](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/RESEARCH_MASTER_PLAN_20261217.md)を最優先とする。旧135経路は履歴であり独立した優先検証対象ではない。矢印は未検証の関連方向。Type I/IIは同一ネットワーク内で評価する。本分析未許可。

## H01 感染抑制・救命

**正式仮説：** 対策強化・予防行動・接種は適切な時間差をおいて重症・死亡の減少と関連する。感染減少は作用経路。

主要ノード（7）：政策、予防行動、感染規模、ワクチン、重症化、医療逼迫、死亡。

関係：政策→予防行動；予防行動→感染規模；感染規模→重症化；ワクチン→感染規模；ワクチン→重症化；重症化→医療逼迫；重症化→死亡；医療逼迫→死亡。

調整・下位要素：変異株、先行流行、年齢、免疫、検査・報告定義、医療資源。

倫理的転帰：重症化・死亡・医療逼迫。後遺症は下位転帰。

**立証過程**

- 1. 政策→予防行動：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 予防行動→感染規模：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 感染規模→重症化：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. ワクチン→感染規模：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. ワクチン→重症化：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 重症化→医療逼迫：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 重症化→死亡：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 8. 医療逼迫→死亡：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **政策**：[Stringency Index（P01-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[緊急事態宣言の発出・適用・解除（P01-6）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[まん延防止等重点措置の発出・適用・解除（P01-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[学校閉鎖政策（P01-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[営業時間短縮要請（P01-10）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[外出自粛要請（P01-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[隔離政策（P01-18）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)；[政策対象地域及び対象人口（P01-20）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-20.csv)；[政策の法的拘束力（P01-22）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-22.csv)；[政策の例外規定（P01-23）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-23.csv)
- **予防行動**：接触頻度；外出頻度；マスク着用率；手洗い実施率
- **感染規模**：[新規陽性者数（E00-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)
- **ワクチン**：[ワクチン接種回数及び接種率（E00-13）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-13.csv)
- **重症化**：[重症者数（E00-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-7.csv)
- **医療逼迫**：[救急搬送困難事案件数（A01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)；[病床使用率（派生指標）（DERIVED-BED-OCCUPANCY）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv)
- **死亡**：[死亡者数及び死亡報告増分（E00-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-8.csv)

## H02 医療提供

**正式仮説：** 流行に伴う医療需要と供給の不均衡、診療制限・受診控えは、必要な医療を受けられない機会の増加と関連する。

主要ノード（7）：感染規模、医療需要、医療供給能力、医療逼迫、受診控え、診療機会喪失、診断・治療遅延。

関係：感染規模→医療需要；医療需要→医療逼迫；医療供給能力→医療逼迫；医療逼迫→診療機会喪失；受診控え→診療機会喪失；診療機会喪失→診断・治療遅延。

調整・下位要素：感染不安、疾病構成、施設、人口、資源確保策。

倫理的転帰：搬送困難、未受診、延期、診断進行度。

**立証過程**

- 1. 感染規模→医療需要：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 医療需要→医療逼迫：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 医療供給能力→医療逼迫：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 医療逼迫→診療機会喪失：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 受診控え→診療機会喪失：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 診療機会喪失→診断・治療遅延：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **感染規模**：[新規陽性者数（E00-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)
- **医療需要**：入院要請数；救急搬送要請数
- **医療供給能力**：[即応病床数（A04-3）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A04-3.csv)；[実際に稼働可能な医療資源（A05-13）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A05-13.csv)
- **医療逼迫**：[救急搬送困難事案件数（A01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)；[病床使用率（派生指標）（DERIVED-BED-OCCUPANCY）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv)
- **受診控え**：必要受診見送り率；受診見送り理由
- **診療機会喪失**：[救急搬送困難事案件数（A01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)；[医療を受けられなかった患者の割合（A02-14）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-14.csv)
- **診断・治療遅延**：[診断遅延（A03-14）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A03-14.csv)

## H03 健康

**正式仮説：** 受診・予防医療の中断、社会的孤立、経済困窮はCOVID以外の健康上の不利益と関連する。

主要ノード（7）：行動制限、医療中断、社会的孤立、経済困窮、社会・医療支援、身体健康、精神健康。

関係：行動制限→医療中断；行動制限→社会的孤立；経済困窮→社会的孤立；経済困窮→精神健康；医療中断→身体健康；社会的孤立→精神健康；社会的孤立→身体健康；社会・医療支援→医療中断；社会・医療支援→社会的孤立。

調整・下位要素：先行感染、年齢、基礎疾患、事前健康、所得、身体活動。

倫理的転帰：死亡、疾病負担、フレイル、抑うつ、自殺等は別転帰。

**立証過程**

- 1. 行動制限→医療中断：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 行動制限→社会的孤立：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 経済困窮→社会的孤立：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 経済困窮→精神健康：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 医療中断→身体健康：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 社会的孤立→精神健康：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 社会的孤立→身体健康：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 8. 社会・医療支援→医療中断：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 9. 社会・医療支援→社会的孤立：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **行動制限**：[Stringency Index（P01-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[緊急事態宣言の発出・適用・解除（P01-6）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[まん延防止等重点措置の発出・適用・解除（P01-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[学校閉鎖政策（P01-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[営業時間短縮要請（P01-10）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[外出自粛要請（P01-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[隔離政策（P01-18）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)
- **医療中断**：治療中断率；治療中断期間
- **社会的孤立**：対面交流頻度；社会的ネットワーク規模
- **経済困窮**：[貧困率（C05-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-8.csv)
- **社会・医療支援**：対象者支援利用率
- **身体健康**：[全死因死亡者数（H01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-1.csv)；[死因別死亡者数（H01-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-2.csv)；[年齢別・性別死亡率（H01-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-8.csv)；[疾病負担（H01-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/H01-12.csv)；[フレイルの発生及び進行（H04-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H04-1.csv)；[インフルエンザ患者報告数（H06-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H06-1.csv)；[RSウイルス感染症（H06-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H06-2.csv)
- **精神健康**：[抑うつ症状の有症率（H02-3）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-3.csv)；[自殺死亡数及び死亡率の公的集計（H02-11）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-11.csv)

## H04 経済

**正式仮説：** 行動制限および感染不安による消費・需要減少は実質経済活動・企業経営の悪化と関連し、接触集約産業ほど関連が強い可能性がある。

主要ノード（7）：行動制限、感染不安、消費需要、企業売上、経済維持策、資金繰り、企業存続。

関係：行動制限→消費需要；感染不安→消費需要；消費需要→企業売上；企業売上→資金繰り；経済維持策→企業売上；経済維持策→資金繰り；資金繰り→企業存続。

調整・下位要素：物価、供給制約、国際情勢、産業特性、事前景気。

倫理的転帰：実質消費・GDP、売上、倒産・休廃業を別評価。

**立証過程**

- 1. 行動制限→消費需要：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 感染不安→消費需要：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 消費需要→企業売上：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 企業売上→資金繰り：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 経済維持策→企業売上：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 経済維持策→資金繰り：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 資金繰り→企業存続：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **行動制限**：[Stringency Index（P01-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[緊急事態宣言の発出・適用・解除（P01-6）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[まん延防止等重点措置の発出・適用・解除（P01-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[学校閉鎖政策（P01-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[営業時間短縮要請（P01-10）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[外出自粛要請（P01-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[隔離政策（P01-18）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)
- **感染不安**：感染不安尺度
- **消費需要**：実質消費額；業種別需要
- **企業売上**：[飲食店売上高（C04-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-9.csv)
- **経済維持策**：[雇用調整助成金支給件数及び支給額（C03-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)
- **資金繰り**：資金繰り判断DI；資金不足企業割合
- **企業存続**：[全国企業倒産件数（C04-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-1.csv)；[業種別倒産件数（C04-4）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-4.csv)

## H05 雇用・家計

**正式仮説：** 経済活動の縮小は雇用・実質賃金・世帯所得の悪化や生活困窮と関連し、雇用形態・所得等によって負担が異なる。

主要ノード（7）：経済活動、雇用、労働時間、賃金、世帯所得、生活支援、生活困窮。

関係：経済活動→雇用；経済活動→労働時間；労働時間→賃金；雇用→世帯所得；賃金→世帯所得；生活支援→世帯所得；生活支援→生活困窮；世帯所得→生活困窮。

調整・下位要素：物価、雇用形態、事前所得、世帯構成、業種。

倫理的転帰：失業、実質賃金、所得、貧困・食料住宅困窮。

**立証過程**

- 1. 経済活動→雇用：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 経済活動→労働時間：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 労働時間→賃金：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 雇用→世帯所得：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 賃金→世帯所得：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 生活支援→世帯所得：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 生活支援→生活困窮：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 8. 世帯所得→生活困窮：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **経済活動**：[国内外の経済情勢（X01-19）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-19.csv)
- **雇用**：[完全失業率（C02-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-2.csv)；[非正規雇用者数（C02-6）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-6.csv)；[業種別雇用変化（C02-15）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-15.csv)
- **労働時間**：実労働時間；休業時間
- **賃金**：実質賃金指数
- **世帯所得**：[世帯所得（C05-4）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)；[所得格差（C05-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-9.csv)
- **生活支援**：世帯給付利用率；世帯貸付利用率
- **生活困窮**：[貧困率（C05-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-8.csv)

## H06 経済支援

**正式仮説：** 

主要ノード（6）：経済的損失、制度設計、支援アクセス、実受給、資金・所得維持、生活・企業転帰。

関係：経済的損失→支援アクセス；経済的損失→生活・企業転帰；制度設計→支援アクセス；支援アクセス→実受給；実受給→資金・所得維持；資金・所得維持→生活・企業転帰。

調整・下位要素：適格性、申請負担、支給時期、事前経営・家計、需要ショック。

倫理的転帰：未受給・倒産・失業・困窮を別評価。公的実支出は独立軸。

**立証過程**

- 1. 経済的損失→支援アクセス：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 経済的損失→生活・企業転帰：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 制度設計→支援アクセス：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 支援アクセス→実受給：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 実受給→資金・所得維持：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 資金・所得維持→生活・企業転帰：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **経済的損失**：同一企業売上変化；同一世帯所得変化
- **制度設計**：支援適格条件；支援額；支援手続；支援期限
- **支援アクセス**：制度認知率；適格者申請率
- **実受給**：[雇用調整助成金支給件数及び支給額（C03-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)
- **資金・所得維持**：支援前後資金残高；支援前後所得
- **生活・企業転帰**：[貧困率（C05-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-8.csv)；[全国企業倒産件数（C04-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-1.csv)；[業種別倒産件数（C04-4）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C04-4.csv)；[完全失業率（C02-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-2.csv)；[業種別雇用変化（C02-15）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C02-15.csv)

## H07 教育

**正式仮説：** 実休校・学習機会の減少は教育機会・発達・児童の健康上の不利益と関連し、家庭資源によって関係が異なる。

主要ノード（7）：実休校、代替学習支援、学習機会、生活・交流環境、家庭資源、学力・教育機会、児童健康・発達。

関係：実休校→学習機会；実休校→生活・交流環境；代替学習支援→学習機会；家庭資源→学習機会；家庭資源→生活・交流環境；学習機会→学力・教育機会；生活・交流環境→児童健康・発達；生活・交流環境→学力・教育機会。

調整・下位要素：事前学力、学年、学校、所得、地域、測定等価性。

倫理的転帰：不登校、学力、視力、発達、虐待相談を別評価。

**立証過程**

- 1. 実休校→学習機会：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 実休校→生活・交流環境：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 代替学習支援→学習機会：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 家庭資源→学習機会：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 家庭資源→生活・交流環境：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 学習機会→学力・教育機会：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 生活・交流環境→児童健康・発達：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 8. 生活・交流環境→学力・教育機会：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **実休校**：[休校日数（C01-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-9.csv)
- **代替学習支援**：オンライン授業実施率；補習利用率
- **学習機会**：授業時間；自宅学習時間；教材アクセス率
- **生活・交流環境**：[身体活動量（H03-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-7.csv)；[文化活動及びスポーツ活動への参加機会（C07-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C07-9.csv)
- **家庭資源**：[世帯所得（C05-4）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C05-4.csv)
- **学力・教育機会**：[全国学力・学習状況調査得点（C01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-1.csv)；[不登校児童生徒数（C01-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-12.csv)；[家庭環境及び所得別学力格差（C01-16）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C01-16.csv)
- **児童健康・発達**：[小学生の裸眼視力（H03-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-1.csv)；[社会性及び発達への影響（H03-16）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H03-16.csv)

## H08 社会構造

**正式仮説：** 感染不安・規範意識・非難への懸念と感染予防行動、差別・排除・社会的孤立の双方に関連があり得る。地域の結束・社会的信頼の関連方向は必ずしも一様でない。

主要ノード（8）：感染不安、社会規範、社会的信頼、予防協力、差別・排除、申告忌避、社会的孤立、健康・権利。

関係：感染不安→予防協力；感染不安→差別・排除；社会規範→予防協力；社会規範→差別・排除；社会的信頼→予防協力；社会的信頼→社会的孤立；予防協力→健康・権利；差別・排除→申告忌避；差別・排除→社会的孤立；差別・排除→健康・権利；申告忌避→健康・権利；社会的孤立→健康・権利。

調整・下位要素：感染経験、職業、地域、所得、事前関係。相互扶助、受診控えは下位経路。

倫理的転帰：差別・排除、申告忌避、孤立、健康・権利を別評価。

**立証過程**

- 1. 感染不安→予防協力：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 感染不安→差別・排除：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 社会規範→予防協力：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 社会規範→差別・排除：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 社会的信頼→予防協力：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 社会的信頼→社会的孤立：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 予防協力→健康・権利：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 8. 差別・排除→申告忌避：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 9. 差別・排除→社会的孤立：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 10. 差別・排除→健康・権利：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 11. 申告忌避→健康・権利：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 12. 社会的孤立→健康・権利：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **感染不安**：感染不安尺度
- **社会規範**：規範認識尺度；同調圧力尺度
- **社会的信頼**：対人信頼尺度；政府信頼尺度；医療機関信頼尺度
- **予防協力**：予防対策遵守率；協力意識尺度
- **差別・排除**：[感染者及び関係者への差別（B02-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-9.csv)
- **申告忌避**：感染申告回避経験率；感染申告回避理由
- **社会的孤立**：対面交流頻度；社会的ネットワーク規模
- **健康・権利**：[医療を受けられなかった患者の割合（A02-14）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A02-14.csv)；[全死因死亡者数（H01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H01-1.csv)；[抑うつ症状の有症率（H02-3）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-3.csv)；[自殺死亡数及び死亡率の公的集計（H02-11）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/H02-11.csv)；[感染者及び関係者への差別（B02-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-9.csv)；[インフォームド・コンセントへの影響（B02-6）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-6.csv)；[年齢・地域・所得・障害等による医療アクセスの差（B03-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-9.csv)

## H09 人権・医療倫理

**正式仮説：** 面会・隔離等の制限と患者・市民の自己決定・家族交流・医療者の安全保障に関連があり、例外・意思決定支援が不利益を軽減する可能性がある。

主要ノード（8）：感染状況、面会・隔離制限、医療逼迫、例外・支援措置、交流・参加機会、資源配分、自己決定・権利、医療者安全・健康。

関係：感染状況→面会・隔離制限；感染状況→医療逼迫；面会・隔離制限→交流・参加機会；例外・支援措置→交流・参加機会；例外・支援措置→自己決定・権利；例外・支援措置→医療者安全・健康；交流・参加機会→自己決定・権利；医療逼迫→資源配分；資源配分→自己決定・権利；医療逼迫→医療者安全・健康。

調整・下位要素：病状、施設、事前資源、制度と運用。情報管理→プライバシーは独立補助経路。

倫理的転帰：面会、同意、治療機会、プライバシー、医療者負担を別評価。

**立証過程**

- 1. 感染状況→面会・隔離制限：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 感染状況→医療逼迫：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 面会・隔離制限→交流・参加機会：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 例外・支援措置→交流・参加機会：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 例外・支援措置→自己決定・権利：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 例外・支援措置→医療者安全・健康：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 交流・参加機会→自己決定・権利：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 8. 医療逼迫→資源配分：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 9. 資源配分→自己決定・権利：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 10. 医療逼迫→医療者安全・健康：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **感染状況**：[新規陽性者数（E00-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)
- **面会・隔離制限**：[隔離政策（P01-18）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)；[面会制限実施率（B02-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-1.csv)；[隔離等による権利制限（B02-11）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-11.csv)
- **医療逼迫**：[救急搬送困難事案件数（A01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A01-1.csv)；[病床使用率（派生指標）（DERIVED-BED-OCCUPANCY）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv)
- **例外・支援措置**：[政策の例外規定（P01-23）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-23.csv)；[終末期患者への面会例外（B02-4）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-4.csv)；[人権保障のための例外措置（B02-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-12.csv)；[医療従事者の安全確保状況（B01-11）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-11.csv)
- **交流・参加機会**：[文化活動及びスポーツ活動への参加機会（C07-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C07-9.csv)
- **資源配分**：[トリアージ指針（B03-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-1.csv)；[配分指針の実際の運用状況（B03-10）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-10.csv)
- **自己決定・権利**：[インフォームド・コンセントへの影響（B02-6）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-6.csv)；[年齢・地域・所得・障害等による医療アクセスの差（B03-9）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B03-9.csv)
- **医療者安全・健康**：[心理的負担（B01-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B01-7.csv)

## H10 格差・代替

**正式仮説：** 

主要ノード（7）：事前流行、政策選択、支援・例外、集団属性、H01–09便益、H01–09損失、持続・回復。

関係：事前流行→政策選択；事前流行→H01–09便益；事前流行→H01–09損失；政策選択→H01–09便益；政策選択→H01–09損失；支援・例外→H01–09便益；支援・例外→H01–09損失；集団属性→H01–09便益；集団属性→H01–09損失；H01–09損失→持続・回復。

調整・下位要素：事前格差、比較可能性、共通支持、交互作用、重複検定ID。

倫理的転帰：既存アウトカムを再利用。新規総合得点なし。

**立証過程**

- 1. 事前流行→政策選択：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 2. 事前流行→H01–09便益：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 3. 事前流行→H01–09損失：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 4. 政策選択→H01–09便益：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 5. 政策選択→H01–09損失：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 6. 支援・例外→H01–09便益：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 7. 支援・例外→H01–09損失：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 8. 集団属性→H01–09便益：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 9. 集団属性→H01–09損失：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。
- 10. H01–09損失→持続・回復：同一観測単位・期間・定義で対応を確認し、方向・時間差・反証を検討する。

**概念別の対応変数**

- **事前流行**：[新規陽性者数（E00-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-1.csv)；[重症者数（E00-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-7.csv)
- **政策選択**：[Stringency Index（P01-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-2.csv)；[緊急事態宣言の発出・適用・解除（P01-6）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-6.csv)；[まん延防止等重点措置の発出・適用・解除（P01-7）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-7.csv)；[学校閉鎖政策（P01-8）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-8.csv)；[営業時間短縮要請（P01-10）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-10.csv)；[外出自粛要請（P01-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-12.csv)；[隔離政策（P01-18）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-18.csv)；[政策対象地域及び対象人口（P01-20）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-20.csv)；[政策の法的拘束力（P01-22）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-22.csv)
- **支援・例外**：[政策の例外規定（P01-23）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/P01-23.csv)；[雇用調整助成金支給件数及び支給額（C03-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/C03-1.csv)；[終末期患者への面会例外（B02-4）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-4.csv)；[人権保障のための例外措置（B02-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/B02-12.csv)
- **集団属性**：[全国及び都道府県別人口（A05-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/A05-1.csv)；[年齢階級別人口（A05-2）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_items/A05-2.csv)；[全国・都道府県・市区町村（X01-1）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-1.csv)；[年齢（X01-3）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-3.csv)；[性別（X01-4）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-4.csv)；[所得（X01-5）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-5.csv)；[障害の有無（X01-12）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-12.csv)；[基礎疾患（X01-13）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/X01-13.csv)
- **H01–09便益**：既存H01～H09転帰を再利用
- **H01–09損失**：既存H01～H09転帰を再利用
- **持続・回復**：政策解除後転帰回復指標

## 仮説間接続

**仮説間ネットワーク・時間順序及び実行順序（2026-12-19T13:41:59.107+09:00 JST、ユーザー指示に基づく改訂）**

仮説は原因そのものではなく検証対象の集合である。既存10仮説・仮説内84関係のIDと定義を維持する。以下の接続は共有概念・時間分割による検証設計で、立証済み因果でも新規正式関係数でもない。

起点：事前感染状況、年齢・人口・免疫・変異株・季節、医療供給・家計・企業・教育・社会関係の事前条件。感染状況(t-1)→政策(t)と自発的予防行動(t)、政策(t)・予防行動(t)・接種/免疫(t)→後続感染(t+k)→重症・医療逼迫・死亡(t+k+l)。H10の事前流行・集団属性は初期設計から使用し、横断的評価は最後に実施する。検査・報告は実感染から観測報告への測定過程として区別する。政策は流行だけで決定されるとは仮定しない。

主要接続（同じ時点の循環ではなく先行→後続、対象集団・定義一致が条件）：
- 流行・政策→H08不安・予防協力→H01予防行動；流行・政策→H08差別・孤立・権利。H08申告忌避は検査/報告・受診の下位候補。
- H01感染・重症→H02医療需要・逼迫；H01/H02の逼迫→H09資源配分・医療者負担；政策/流行→H02受診控え・診療制限、H09面会・隔離制限。H08不安→H02受診控え、H04消費需要。
- 政策/流行・供給制約→H04需要・売上・企業転帰→H05雇用・賃金・所得。H04/H05支援前損失→H06制度設計・アクセス/受給→後続H04/H05企業・家計転帰。予防的支援もあり、損失の発生は全受給の必要条件ではない。支援前後を区別し交絡・選択を評価する。
- 政策→H07実休校・代替学習支援→学習/交流環境→教育・児童健康転帰。H05後続所得→H07家庭資源（事前資源と区別）。
- H02診療機会喪失→H03医療中断、H05生活困窮→H03経済困窮、H08孤立→H03孤立、H09交流制限→H03孤立は対象・定義が一致する経路のみ。H07児童健康とH03は重複転帰を区別。感染自体の健康影響を対策起因の影響と分離する。
- 全H01～H09の個別便益・損失→H10属性別・政策別・持続/回復の評価。H03経由を強制せず総合得点は新設しない。

**実行順序（単一の作業優先列）**：①H01（H08予防協力とH10事前流行・属性の必要入力のみ先行補完）→②H08→③H02→④H09→⑤H04支援前経済影響→⑥H05支援前雇用・家計影響→⑦H06支援効果→H04/H05の支援込み最終評価→⑧H07→⑨H03→⑩H10。H07など独立枝は時間的には同時進行し得るため、この順は因果上の全順序ではなく実行管理上の優先列。H01の必要入力補完は他仮説全体の補完を意味しない。上流が不支持・判定不能でも独立経路は検証できるが、未確認の連鎖成立を主張しない。

各段階で必要データ・共同観測・適用可能なM01～M12・効果量と不確実性・支持/不支持/判定不能を区別して確定し、既存管理正本に保存・読戻し照合する。正式分析は従来の明示許可条件を維持。異なる母集団・期間の効果量を連結して因果を主張しない。旧26組は探索履歴。現行の正式84関係を無断で追加・削除・昇格しない。

## 変数管理

[既存変数一覧CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_REQUIRED_VARIABLE_REGISTER_20261217.csv)。調整・下位要素は主要ノードに追加せず別管理する。H09情報管理・プライバシーは独立補助経路。未取得・限定候補の名称は取得確定を意味しない。

方法論改定（JST 2026-12-19T20:37:39.291+09:00）：[正式分析方法論v1.3](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/METHODOLOGY_V1_3_FINAL_20261219.md)を適用。仮説順序・正式84関係・分析許可は維持。追加手法の個別適格性は未確定。
