# C01〜C03 社会的影響の証拠再利用・比較可能性監査

記録日時（日本時間）：2026-12-05T08:54:06+09:00

研究正本[README](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/README.md) 12月8日工程。既存監査を優先し、数値の新規因果推定・論文本文執筆は行わない。以下は19件の証拠・留保の台帳であり、19件の新規原本取得ではない。

## C01-1 教育パネル
- 記載値：11730行
- 制約：既存監査。旧照合77一致・274保留・4差異
- 判定：部分確認
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/audits/rebuild_2026/education_batch2_20261128/qa.json)

## C01-2 ICT
- 記載値：5616行
- 制約：5202数値・414原表記号。記号をゼロにしない
- 判定：部分確認
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/audits/rebuild_2026/education_batch2_20261128/qa.json)

## C01-3 長期欠席閾値
- 記載値：2017–19,2023–24 A>=30; 2020–22 A+S+P>=30
- 制約：A欠席、S出席停止等、P校長が出席扱いとした遠隔等。既存監査の解釈。個票重複不明、補正不能
- 判定：HOLD
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/c01/c01_fy2017_2024_30day_threshold_adjustability_identifiability_gate_20261202.json)

## C01-4 不登校要因
- 記載値：2022主因1＋他最大2、2023全該当、2024該当なし追加
- 制約：回答方式が異なる。割合比較不可
- 判定：HOLD
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/c01/c01_fy2017_2024_source_version_and_factor_comparability_gate_v2_20261202.json)

## C01-5 学校閉鎖と感染
- 記載値：Fukumoto et al. 2021
- 制約：国内2020年春の研究候補。タイトルは因果効果なしだが本文未再監査、全期間に一般化しない
- 判定：書誌候補
- [出典](https://doi.org/10.1038/s41591-021-01571-8)

## C01-6 オンライン学習
- 記載値：Ikeda & Yamaguchi
- 制約：学習機会とICT格差の研究候補。効果量未採録
- 判定：書誌候補
- [出典](https://doi.org/10.1007/s42973-021-00079-7)

## C01-7 学校基本調査
- 記載値：2024年5/35カタログ
- 制約：JPSRE v19 初回は高等教育。初等中等の分母原本取得とは区別
- 判定：CATALOG_ONLY
- [出典](https://www.e-stat.go.jp/stat-search/files?toukei=00400001)

## C02-8 労働力調査
- 記載値：2017–24 96月
- 制約：既存C14監査で69版間差、2020-03男女計差、15四半期未取得を保持
- 判定：HOLD
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/audits/rebuild_2026/employment_wage_c14/quality_audit.json)

## C02-9 労働力調査の母集団
- 記載値：2020国勢調査基準切替
- 制約：版・原数値・季節調整を分離、接続未承認
- 判定：HOLD
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/audits/rebuild_2026/employment_wage_c14/quality_audit.json)

## C02-10 賃金指数
- 記載値：2020平均=100
- 制約：名目実質・指数増減率・基準年を分離
- 判定：HOLD
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/audits/rebuild_2026/employment_wage_c14/quality_audit.json)

## C02-11 既婚女性の雇用
- 記載値：2020年4月 子あり約−3.5pp、子なし−0.3pp
- 制約：Fukai et al. 2023既存本文監査。モデル反実仮想との差、政策単独効果でない
- 判定：既存原著監査
- [出典](https://doi.org/10.1016/j.jjie.2023.101256)

## C02-12 労働力調査原表I-1
- 記載値：2024年1–10月の所在
- 制約：JPSRE v20 10/54カタログ、原本再取得なし
- 判定：CATALOG_ONLY
- [出典](https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040146240&fileKind=0)

## C03-13 雇調金支給決定
- 記載値：629万件、5兆9800億円
- 制約：2023-09-22厚労省議事録の概数。起点締日不明、人数・現金支払と異なる
- 判定：既存HTML確認
- [出典](https://www.mhlw.go.jp/stf/newpage_36560.html)

## C03-14 雇調金利用事業所
- 記載値：64.5%
- 制約：助成なしでは継続困難だったとの自己認識。JILPT速報引用、原分母未確認
- 判定：HOLD
- [出典](https://www.mhlw.go.jp/stf/newpage_36560.html)

## C03-15 完全失業率抑制
- 記載値：約2.6pp
- 制約：2020年4–10月政府モデル推計。実測値・雇調金単独の確定効果ではない
- 判定：モデル仮定HOLD
- [出典](https://www.mhlw.go.jp/stf/newpage_36560.html)

## C03-16 企業支援
- 記載値：4693社最大分析標本
- 制約：Honda et al. 2022 PSM-DID、雇調金利用企業の雇用変化推定−1.897人。選択性・平行トレンド等制約
- 判定：既存原著監査
- [出典](https://doi.org/10.1016/j.jjie.2022.101239)

## C03-17 生活福祉資金特例貸付
- 記載値：382万余件、1兆4431億3046万余円
- 制約：会計検査院HTML。決定件数は世帯数ではない
- 判定：既存HTML確認
- [出典](https://report.jbaudit.go.jp/org/r05/2023-r05-0232-0.htm)

## C03-18 特例貸付の別資料
- 記載値：382.3万件、1兆4434.3億円
- 制約：社協PDFテキストのみ、画像未確認。会計検査院との差の原因不明
- 判定：HOLD
- [出典](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/research_management/c03_social_welfare_loans_stall_and_divergence_gate_20261203.json)

## C03-19 特別定額給付金
- 記載値：3772回答者
- 制約：Yuktadatta et al. 2022 主観的充足度、受給率・貧困改善とは別
- 判定：既存原著監査
- [出典](https://doi.org/10.3390/su14063401)

## 研究上の論点と反証条件
C01：感染抑制の便益と学習・発達・家庭負担、ICT利用機会、障害児の教育保障を分ける。学校閉鎖の感染効果の研究候補は学習損失の証明ではない。学力調査中止年の欠測を補間しない。C02：雇用維持・感染予防と失業・休業・所得低下の分布、性別・子育て・非正規・業種別の差を評価対象とする。失業率は非労働力化を含まない。C03：給付・貸付・雇調金・支給決定・現金支払・債務免除を分離し、申請できない層や未受給、支給遅延、財政負担、過誤支給を比較する。受給者の自己認識、モデル推計、実測を混同しない。

## 追加検索の記録
JPSRE v19 学校基本調査2024年5/35（NEXT=6）、v20 労働力調査2024年10/54（NEXT=11）。いずれもカタログのみで原本未取得。v21は固定の人口動態PDF 306986バイト、対象外。Sider ScholarはC01 13、C02 10、C03 12の計35書誌候補を返却。重複版・外国研究・非査読候補を含む。新規全文精読なし。C01のFukumoto、Ikedaは優先候補。C02 Fukai、C03 Honda、Yuktadattaは既存全文監査を再利用。検索IDとSHAは[JSON台帳](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/research_management/C01_C03_EVIDENCE_REUSE_AND_COMPARABILITY_GATES_20261205.json)に保存。

## 残存HOLD
C01：欠席日数・出席停止等の個票重複、理由設問変更、年度別学力・休校日数・ICTの統合。C02：69版間差、2020-03男女計差、15四半期、基準人口切替。C03：PDF画像・原バイナリ確認、貸付集計差、支給締日、未受給・支給遅延・対象者分母。研究27領域を維持し、HOLDを解除したと宣言しない。
