# 研究実行計画・引継ぎ

更新日時 JST：2026-12-19T19:31:23.943+09:00

## 目的・優先順位
日本のCOVID-19対応の有効性と悪影響の5W1Hを実証的に検討し、倫理的課題と将来の政策改善につなげる。最上位計画を変更しない。Type Iは有効性、Type IIは悪影響・実態。結果を先取りしない。H01感染抑制、H02医療提供、H03健康、H04経済、H05雇用家計、H06支援、H07教育、H08社会構造、H09人権医療倫理、H10格差・代替（横断評価）。3変数以上も最終倫理アウトカムを明示する。

## 再開時に読む正本
- [最上位計画](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/RESEARCH_MASTER_PLAN_20261217.md)
- [方法論v1.2](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/METHODOLOGY_V1_2_FINAL_20261215.md)
- [測定・証拠・125候補](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_MEASUREMENT_EVIDENCE_20261217.json)
- [統一CSV台帳](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/MASTER_DATA_CATALOG.csv)
- [進捗チェックポイント](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_PROGRESS_CHECKPOINT_20261217.json)
- [概念ネットワーク](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_CONCEPT_NETWORKS_20261217.json)
- [経路設計](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_NETWORK_PATHS_20261217.json)

## 現在地
125候補＝主要103＋追加8＋同時モデル9＋横断5。補助32は別保持。74概念、100関係の予備評価、正式109項目中93対応。48候補に測定指標あり（43台帳＋5補足）、77不足。これは結合可能性や科学的立証ではない。H10は再利用。分析許可0。
H01の陽性・重症・死亡報告増分の全国日次結合は1095行、完全数値1094、2020-05-09～2023-05-08、保存・全文照合済み。[結合CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_EPI_DAILY_STRUCTURAL_JOIN_20261217.csv)。E00-13は694行の2024年時点集計で対象期と重ならない。報告制度変更前870日、移行3日、後222日という区分は作業上の区分で、原典定義の再確認が必要。重症者ストックと新規重症化を区別。

## 実行進捗：H01接種日次系列（2026-12-17T18:22:11.900+09:00 JST）

- 公式VRS [日次CSV](https://www.mhlw.go.jp/content/001243481.csv) 本体73,860バイトを取得（HTTP 200、ブラウザで公開ページ・リンク確認、ブラウザのダウンロード通知はタイムアウト；Firecrawlの原本バイナリ取得に成功）。取得は2026-12-17 JST、正確な取得秒は未記録、整備記録 2026-12-17T18:20:05.895+09:00。集計基準2024-03-31、接種日2021-04-12～2024-03-31の1085日、14系列15190値、重複日0・欠測日0・非数値0。全数値を27列へ変換（回数別7分割、死亡者を除く系列と含む系列を明確に分離）。1・2回目は一般接種者、3～7回目は全接種者。[仕様書](https://www.mhlw.go.jp/content/001238245.pdf)。年齢別・分母・接種率は日次CSVに存在しない。死亡者除外系列は最終集計時点の条件であり接種時の生存群ではない。率・全回数合計・因果を推定しない。取得基準日12/15は維持、正式採用・分析許可変更なし。
- [保存原本](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/vrs/001243481_20240331.csv)／[統一27列・7分割](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/tree/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-13_daily_vrs_20240331)／[再現コード](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/scripts/prepare_h01_vrs_daily_20261217.py)（コード保存照合済、別環境実行未検証）。既存E00-13の694行スナップショットは変更なし。
- [接種×陽性×重症ストック×死亡報告増分](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_EPI_DAILY_STRUCTURAL_JOIN_20261217.csv)：全国日次757行、2021-04-12～2023-05-08、接種・疫学数値完備757、政策は期間外128行空欄。
- [接種×疫学×政策厳格度の実測内部結合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_EPI_POLICY_DAILY_STRUCTURAL_JOIN_20261217.csv)：629行、2021-04-12～2022-12-31、全数値完備629。地域コード00000・日付で結合。先行流行・変異株・検査等の交絡、報告制度変更、重症ストックと発生率の違い、死亡報告日と死亡日の差は未解消。接種率/年齢別接種率や個人の接種効果ではない。接種定義の範囲、再配布利用条件の詳細、原典品質・採用・分析許可は未確定。
- GitHub原本・結合2・統一7・コードの11ファイル全文読み戻し一致。最終データコミット eab119f9e4157ab341eeab48141ede5ab42b0048、コードコミット cbab3b4ee35941939143fd14eae2b3d7bb741689。本分析・統計推定は行っていない。
- 残課題：年齢別・接種率分母（1・2回目の医療従事者を含む範囲）を原本で補足、病床逼迫・変異株の共通キー結合、候補別の充足確認。H01-P013/P016/P017/P020・SUP-1/2等の限定的構造結合に利用可能だが確定候補数は変更しない。125候補の指標確保48、測定不足77、正式分析許可0を維持。

## 実行進捗：H01年齢別接種・人口分母・病床結合（2026-12-17T18:30:19.325+09:00 JST）

- 公式[年齢階級別接種実績Excel](https://www.mhlw.go.jp/content/nenreikaikyubetsu-vaccination_data.xlsx)を取得。ブラウザからのZIP・XLSX直接ダウンロードはERR_BLOCKED_BY_CLIENT、FirecrawlでXLSX原本89,697バイト（HTTP 200）取得、[原本保存](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/vrs/nenreikaikyubetsu-vaccination_data_20250701.xlsx)・バイナリ読戻し一致。7シート、Excel日付45839＝2025-07-01掲載版。VRS接種時の年齢でなく公表日前日時点の年齢。令和5年住基人口を使用し、5～11・12～19歳区分は原典の按分を保持。職域接種・VRS未入力先行接種・年齢不明を含まない。独立した総務省原表との全数照合は未実施。実取得・整備日2026-12-17 JST、管理基準日12/15不変。
- [27列統一CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/tree/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-13_age_snapshot_20250701)：人口576行（全国＋47都道府県×12区分）、接種数2403行＋公表率2403行＝計5382行、9ファイル。 [接種数×公表率×分母の実数結合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_AGE_POPULATION_SNAPSHOT_JOIN_20261217.csv) 2403行（一般年齢区分1587、令和5年秋開始528、小児用製品288）、地域・年齢・接種系列・回数で一意結合。2025年掲載版のスナップショットであり2021～2023年接種日次とは結合しない。原率が1超347行を保持。数÷人口との微差7行（うち6行は全国年少2区分の丸め水準、1行は秋開始全国12～19歳で差約1.58e-8、未解決）。小児用製品と年齢別接種者を混同しない。公表率は比率単位、丸め・上限補正なし。小児用総回数は原本保持、統一変換は回数別に限定。
- [既存VRS×疫学×政策×G-MIS報告施設の構造結合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_EPI_POLICY_GMIS_REPORTED_SNAPSHOT_JOIN_20261217.csv)：2021-12-01～2022-03-16の7実績日、各47県計329既存県時点の報告患者・報告即応病床を合計し、同日全国VRS・疫学・政策に結合。比は報告施設の合計患者÷合計報告即応病床、全国全施設占有率ではない。115県時点は報告率1未満、原典施設範囲・定義未検証、HOLD保持。日次補間なし。実測入力の範囲限定結合であり本分析ではない。
- E00-12既存43行は2024年4週集計検査標本、対象期間と不一致かつ週定義・地域コード未確定。実測共通キーなし。年齢別日次詳細ZIP（https://www.mhlw.go.jp/content/001244169.zip）はブラウザ取得遮断・Firecrawlはapplication/zip非対応で未取得。年齢別時系列×疫学×政策×病床×変異株の完全結合は未達。次はZIP原本取得・2021～2023年の変異株週次公表原本確保、分母の年次・対象人口の照合。
- 原本1、統一9、結合2の計12ファイルを保存・全文（原本はBase64復号相当のバイト）読み戻し一致。コミット 286fd1a36eea11962398cc96d4651f4c94705ffa。全ファイルHOLD/NOT_AUTHORIZED、既存の採用・125候補の測定確保48/不足77・分析許可0は変更しない。計画再作成・本分析なし。

## 実行進捗：H01年齢別日次VRS実数結合（2026-12-17T18:43:53+09:00 JST）

- 添付の[厚労省公式VRS詳細ZIP](https://www.mhlw.go.jp/content/001244169.zip) を使用（初回取得時刻不明、今回読み込み・照合日時 2026-12-17T18:43:53+09:00）。[原本保存](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/vrs/001244169.zip) 4,791,183バイト、ZIP CRC全件正常、NDJSON 830,350行。medical_worker=false、性別集約、年齢 -64/65-/UNK、接種1～7回、死亡者フラグを保持。原本から集約し直した496,928キーが添付都道府県集計および27列統一CSVと全件一致、全国集計13,984キーも一致。総数423,899,226（接種回数の集約照合用であり人数ではない）、2021-04-12～2024-03-30の1,084日。
- [統一CSV・原本照合マニフェスト](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/collection_v1/E00-13_age_daily_vrs_20240409/MANIFEST.json)：27列496,928行のgzip（23,963,520バイト）は転送上限のため原バイトを7分割保存、順番に連結で元gzip復元可。各パート・原本・全国CSV・都道府県gzip・結合2本・マニフェスト計13ファイル、GitHub読み戻し完全一致。データコミット a08709a244f1d38fe0cefd65a816eb8a080b17ec。
- [年齢別接種×既存疫学×政策629日](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_AGE_EPI_POLICY_DAILY_STRUCTURAL_JOIN_20261217.csv)：2021-04-12～2022-12-31、共通日付629/629、年齢×回数×死亡者区分の観測値5,834セル、未収録20,584セルは空欄保持。[年齢別接種×既存疫学757日](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_AGE_EPI_DAILY_STRUCTURAL_JOIN_20261217.csv)：2021-04-12～2023-05-08、共通日付757/757、観測7,742セル、未収録24,052セルは空欄。全国コード00000・日付の一意結合、既存全列・実数を保持、政策の既存128日欠測を維持。旧日次VRSと詳細ZIPは対象範囲・集計版が異なるため上書き・合算しない。
- 2023住基人口（2025掲載Excel）と詳細VRSの年齢定義、対象人口・参照日時が一致しないため人口分母・接種率は空欄（推定・補間なし）。残課題は同定義分母、医療従事者範囲・原典仕様確認、病床および変異株の共通キー結合、候補別充足の確認。前回「詳細ZIP未取得」は今回解消。HOLD/NOT_AUTHORIZED、125候補の測定確保48/不足77・分析許可0、不変。本分析・計画変更なし。

## 実行順序と完了条件
1. H01の2021～2023年接種時系列を既存原本から探索し、不足時のみ公式資料を追加取得。接種回数別・年齢別・分母・日/週粒度を確認。政策厳格度、病床逼迫、変異株等も実測共通キーで結合。既存結合を再利用する。
2. 48候補を順次実数値結合。H02～H09も並行可能。各候補の具体的な系列、単位、母集団、期間、地域、属性、定義版を選択し、重複・欠測・共通キー・有効行数を確認。2変数だけでなく3変数以上を実際に結合。同じファイルを再利用できる場合は参照のみ。結合不能なら理由と不足を記録し他候補へ進む。
3. 77不足候補を解消。優先は社会的孤立16候補、感染不安9、予防行動8、社会規範8、医療中断・資金繰り・支援アクセス・学習機会・申告忌避各6（重複あり）。既存資料→JPSRE v20等の公的統計→必要時Consensus/Undermind等の原著。代理指標を直接測定とみなさない。追加取得は検証に必要なものに限定し、原典URL・取得日時JST・定義・原本・抽出・照合・許可を既存台帳へ反映。
4. 全125候補の測定指標・結合・不足・科学的根拠・時間順序・交絡・比較条件を確定。個別アウトカムに分解し、重複検定IDを付す。方法論v1.2のM01記述、M02基準比較、M03 Pearson、M04 Spearman、M05時間差相関、M06偏相関、M07重回帰、M08 DID、M09固定効果パネルの適用可否を全候補で判定。適用不能な手法を強制しない。全候補の結合完成または根拠ある検証不能判定を報告し、未解決はユーザー判断を求める。
5. 全組み合わせの準備完了後、ユーザーの明示許可と正式データ分析許可を得て初めて本分析。95%CI、BH-FDR、必要なHAC/クラスタ標準誤差等は方法論に従う。結果は支持・反証・不明を区別し、因果を過大主張しない。
6. 結果から倫理的評価と政策提言を構成。便益と損失を対にし、必要性・比例性・公平性・代替可能性等を評価。総合点の恣意的作成なし。論文本文はユーザーの指示に従う。

## 固定運用ルール
- GitHubが正本。main最上位計画、作業ブランチ research/acquisition-qa-r142。Notionは本ページを継続更新し、新しい引継ぎページを乱立させない。
- 毎ターン最新の該当台帳・成果物を読み、既に終わった監査や設計を繰り返さず、実取得・実結合を優先。Codex不使用。
- 統一27列CSVを使用。欠測をゼロ化・年次を月次補間・全国値を地域差として複製しない。政策非指定ゼロは確認済みの場合のみ。異なる母集団の相関を連結して因果を主張しない。
- 取得・品質・採用・分析許可を分離。原典と保存物を照合し、JST実記録日時、URL、コミット、行数、欠測、残課題を残す。12月15日は管理上の取得基準日で実取得日時とは別。
- 本ページの進捗欄と既存台帳を更新し、同じ目的の新規管理表を増やさない。新チャットは本ページと正本を読み、次の未完了作業から開始。方針変更はユーザー承認を要する。

## 次のチャットへの指示
「研究実行計画・引継ぎページとリンク先の最新版を読み、未完了の最優先作業を実行してください。計画の再作成ではなく実データ取得・結合・保存を進め、完了した内容と残課題を同じページに記録してください。本分析は明示許可まで開始しないでください。」

## H01 年齢別VRS・病床結合

2026-12-17T18:47:16.979+09:00 JST：年齢別VRS・疫学・政策・報告施設G-MISを全国同日7/7日で結合、91列、既存共通列一致、保存読み戻し完全一致。https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_AGE_EPI_POLICY_GMIS_REPORTED_SNAPSHOT_JOIN_20261217.csv。コミット fabd5c6c8416d1a3a6d275edd1f3cd51a4e68607。HOLD/NOT_AUTHORIZED維持。変異株の公式過去資料一覧 https://id-info.jihs.go.jp/relevant-information/covid-19/past-variants/index.html を特定、原本未取得・未結合。人口分母未解決。本分析なし。

## H01 変異株週次整備

2026-12-17T18:55:22.254+09:00 JST：E00-12公式原本651系統176週、494662件。暫定週次結合89週・108週はGitHub保存済み。108週対応70308系統週セルの原本数値一致、453455件、週総数108/108一致。週定義未確定HOLD、NOT_AUTHORIZED。系統別直接結合・原本永続保存未完了。出典 https://id-info.jihs.go.jp/relevant-information/covid-19/past-variants/index.html 。


## H01 変異株系統別週次直接結合・永続保存

2026-12-17T19:01:31+09:00 JST：H01歴史的変異株の原本・27列229152行・176週系統キー・89/108週系統別既存CSVと週次疫学/VRS/政策の直接結合を保存し、10/10バイト完全一致。89週57939行、108週70308行（22列、651系統、週はISO仮定）。既存週次実数全列保持、標本数・系統数・構成比照合一致。108週の政策欠測19週12369行維持。週定義HOLD_WEEK_CONVENTION_UNVERIFIED、NOT_AUTHORIZED。週次疫学値は既存結合入力を使用し、日次からの再集計は本工程対象外。標本構成比は人口有病割合でなく、週内の疫学値反復は独立観測ではない。人口分母は未使用。出典 https://id-info.jihs.go.jp/relevant-information/covid-19/past-variants/20230511_genome_weekly_lineageJAPAN.csv 。保存・照合コミット 1298d0f8ce7ac81023bf3cd636a5a56004d6cad3。マニフェスト https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_LINEAGE_DIRECT_JOIN_MANIFEST_20261217.json。本分析なし、既存採用・候補数・計画変更なし。残課題：原典週定義・末尾週の完全性、同定義人口分母、候補別充足判定。

- [89週結合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_LINEAGE_EPI_VRS_89WEEK_DIRECT_JOIN_20261217.csv.gz)／[108週結合](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_LINEAGE_EPI_VRS_108WEEK_DIRECT_JOIN_20261217.csv.gz)／[原本・成果物マニフェスト](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_LINEAGE_DIRECT_JOIN_MANIFEST_20261217.json)

## H02 病床追加整備

2026-12-17T19:09:12.960+09:00：H02病床2022-04-06追加47件、累計376件・8実績日。報告入院10449、即応病床37023。保存コミット5062208949358dbb635d2445c28b2c611733c1d6。原典 https://www.mhlw.go.jp/content/10900000/000936093.csv 。HOLD/NOT_AUTHORIZED。残34実績日、原本永続保存、救急結合未完了。原本との独立再照合は未実施。


## H02 G-MIS 残34実績日の取得・統一CSV追加

2026-12-17T19:35:18.750+09:00 JST：H02 G-MIS 公式一覧の2022-04-20～2024-02-07の34実績日原本を取得（9,042,381 bytes、原バイトZIP保存、34ファイルのSHA-256・ZIP CRC照合）。既存8日376行はバイト単位で維持し、34×47=1,598キー追加、累計42日1,974行・27列（新規実数割合1,557、欠測41＝茨城県掲載なし4、分母ゼロ37；旧376行の割合あり）。新規施設時点95,195、報告済92,381、未報告2,814を除外、報告済の分子分母片欠測57もペアから除外、完全ペア92,324。同日・県別の報告済完全ペアの入院中÷即応病床×100、全施設稼働率ではない。未掲載県・分母ゼロは空欄、補間・0補完なし、独立した列名抽出による1598キー再照合一致。原本ZIP・統一CSV・マニフェスト・再現コード4/4バイト完全一致。データコミット 4b3a8a99731ae7b23be2b8673e6b40e2be4f2723。HOLD/NOT_AUTHORIZED維持、計画・候補数・採用・分析許可を変更せず、本分析なし。残課題：救急等との定義一致共通キー結合、報告施設範囲・制度変化の比較可能性、旧8日の全期間原本独立照合の残り。4/6は並行DOT-AUD-20261217-277で原本・47県照合済。

- [原本ZIP（34 CSV）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/gmis/GMIS_20220420_20240207_originals.zip)
- [統一27列CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv)
- [取得日時・照合マニフェスト](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/gmis/GMIS_20220420_20240207_manifest.json)
- [再現コード](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/scripts/prepare_h02_gmis_34_snapshots_20261217.py)

## 125候補の到達段階管理

2026-12-17T19:45:59.733+09:00：125候補の保守的な最低到達段階を登録。L0=77、L1=41、L2=7、L3～L5=0（未確認は未達と断定しない）。測定証拠ファイルのコミット9768c83702d7a72acbd76a27497b5fb50d4af4a5。次は既存結合の候補別照合、定義確認、全変数結合、統計条件確認。H02病床42実績日取得済み。分析禁止維持。


## MASTER_DATA_CATALOG 全110統一CSV実バイト監査

実記録日時：2026-12-17T19:55:10.230+09:00 JST。監査完了日時：2026-12-17T19:54:18.554739+09:00 JST。固定元コミット 5e8b0581f9fb1f99db7ca9082ad855013327ec3f、台帳Blob 95742a48d8b34aec13e86020d46413b50ce08c59。通常CSV105・gzip5をGitHub Actionsで実取得、20項目単位の累積保存（20/40/60/80/100/110）と各読戻し。実在110/110、Git Blob再計算一致110/110、収録行数台帳一致110/110（410,419行）、正規27列108/110、全行幅異常0、読取エラー0。B02-11・B03-1はいずれも20列2行、value/missing_reason列なしのため欠測判定不能。残108ファイルのvalue空欄7,539、missing_reason記載7,539、別途X01-5の非標準値記号26件（意味未確定）。台帳SHA-256記載73件は全一致、未記載37件（不一致ではない）。拡張ファイル・分割パート98件はパス・Blob SHAのみ特定し母数に加えない。採用・分析許可・研究計画を変更せず、本分析なし。残課題：20列2件の証拠型の27列への対応、欠測記号の定義確認、未記載SHA-256の台帳反映、拡張データの個別本体照合。

- [110項目詳細監査](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/MASTER_DATA_CATALOG_UNIFIED_BYTE_AUDIT_20261217.json)
- [既存チェックポイント](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_PROGRESS_CHECKPOINT_20261217.json)
- [実行ワークフロー](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50036026711)

## 定性証拠CSVの27列化

2026-12-17T20:08:14.252+09:00：B02-11/B03-1の定性証拠各2行を20→27列に変換、全旧列をnotes JSONに保持、原本は data/analysis_unified/rh10/evidence_original/ に保存し読戻し一致。新Blob B02-11 ba5851bc0f7f03e733ddfeea273dc9ffceed35e7、B03-1 57edbad85ea822e6d9de589e75cf7bb25e79c571。最終データコミット b323bd9f7536625dc09046ec6673a92ea281c497。数値観測なし4行、HOLD/NOT_AUTHORIZED維持。前回108件＋今回2件、全件再監査未実施。台帳SHA256更新・37件補完・X01-5・拡張98件監査は残。Copilot/Codex不使用、本分析なし。

## 統一CSVハッシュ照合

2026-12-17T20:10:53.349+09:00：MASTER_DATA_CATALOGの全110項目SHA256記載済み（37件補完済みを確認）。gzip5件は展開CSVハッシュと一致。B02-11/B03-1の原本旧ハッシュ照合後、新27列CSVハッシュを更新し読戻し一致。台帳コミット5eacf7d5a35619ccd640d4d1fe7fabba7750d83f。X01-5の非数値26件は2019年の「…」、原典定義未確認、原値保持。拡張98件本体監査未完了。本分析なし。

## 拡張98ファイル実バイト監査

2026-12-17T20:16:38.652915+09:00 JST：{"checked": 98, "exists": 98, "blob_match": 98, "prior_blob_match": 98, "parts": 7, "tables": 91, "structure_pass": 91, "columns_27": 39, "errors": 0, "physical_table_rows_nonunique": 1209297, "formal_mapping_explicit": 75, "formal_path_overlap": 0}。固定元 1cf8a5b38d3fd802a90add860a7cdb9c322efa8e。詳細 management/MASTER_DATA_CATALOG_EXTENSION_BYTE_AUDIT_20261217.json。分割gzip復元 True。物理ファイル行数は重複版を含み固有観測数ではない。正式項目・採否・研究計画・分析許可変更なし。本分析なし。X01-5原典確認は別途記録。

## 拡張監査の正式項目対応・X01-5原典定義

2026-12-17T20:18:25.909+09:00 JST：拡張98物理ファイル実バイト監査（Actions run 50040012839、固定元 1cf8a5b38d3fd802a90add860a7cdb9c322efa8e、報告Blob e248185dcccc0dafe0881d6b104928f531ba37b7）。実在・Blob再計算・旧インベントリSHA一致98/98、CSV/gzip本体91/91構造正常、27列39、その他52（結合・旧証拠等の固有構造）、実行エラー0。物理表の行数合計1,209,297（重複系列を含み固有件数ではない）、value列のある38表の空欄2,605、理由記載2,605、非標準値0。7パート23,963,520バイトを復元、元gzip SHA256・Blob・マニフェスト全項目一致、27列496,928行、value欠測0。対応付け98件：明示ID82（7パート含む）、既存記録・列による関連15、別定義の関連候補1（H01-3の超過死亡とCOVID死因死亡を区別）。X01-5：e-Stat API表0002137113の2019所得・相対度数26/26で「…」が保存原値と一致。公式NOTEおよび表注6で調査中止を確認、欠測（ゼロでない）。原値保持、補間なし。既存110項目の再監査なし。HOLD/NOT_AUTHORIZED、週定義HOLD、計画・採否・本分析なし。詳細 management/MASTER_DATA_CATALOG_EXTENSION_MAPPING_X01_5_EVIDENCE_20261217.json。

- [実バイト監査](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/MASTER_DATA_CATALOG_EXTENSION_BYTE_AUDIT_20261217.json)
- [対応・原典照合証拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/MASTER_DATA_CATALOG_EXTENSION_MAPPING_X01_5_EVIDENCE_20261217.json)
- [e-Stat原典](https://www.e-stat.go.jp/dbview?sid=0002137113)

## 候補別実数値結合 第1バッチ

2026-12-17T20:24:11.882051+09:00 JST：H01 42実績日G-MIS×VRS×疫学の実構造結合 {"all_dates": 42, "first": "2021-12-01", "last": "2024-02-07", "common_epi_dates": 34, "common_policy_epi_dates": 25, "new_common_epi_dates_vs_prior7": 27, "all_dates_vrs_numeric": 42, "age_observation_cells": 564, "epi_missing_dates": 8, "old_prior_seven_bed_sum_ratio_match": 7, "new_34_manifest_total_match": 34, "existing_vrs_age_values_match": 1904, "age_blank_cells": 42, "all_age_slots_blank_count": 1200, "policy_blank_dates": 17, "common_dates_by_regime": {"PRE": 19, "POST": 15}, "new_dates": ["2022-04-06", "2022-04-20", "2022-05-04", "2022-05-18", "2022-06-01", "2022-06-15", "2022-07-06", "2022-07-20", "2022-08-03", "2022-08-17", "2022-09-07", "2022-09-21", "2022-10-05", "2022-10-19", "2022-11-02", "2022-11-16", "2022-12-07", "2022-12-21", "2023-01-04", "2023-01-18", "2023-02-01", "2023-02-15", "2023-03-01", "2023-03-15", "2023-04-05", "2023-04-19", "2023-05-03", "2023-06-07", "2023-07-05", "2023-08-02", "2023-09-06", "2023-11-01", "2023-12-06", "2024-01-03", "2024-02-07"]}。H05-P007全国年次雇用・世帯所得 {"common_year_keys": 7, "all_three_numeric": 6, "income_missing_years": ["2019"]}。management/ETHICS_CANDIDATE_STRUCTURAL_JOIN_BATCH01_20261217.json。L2限定候補 ['H01-P019', 'H01-P021', 'H01-P024', 'H05-P007']、到達段階 {'L0': 77, 'L2': 11, 'L1': 37, 'L3': 0, 'L4': 0, 'L5': 0}。定義同等・分析適格性・個人連結は未確認、HOLD/NOT_AUTHORIZED維持、週定義HOLD。本分析なし。


### 所得年定義を原典確認した追加結合

2026-12-17T20:26:11.454+09:00 JST：H05-P014 C05-4×C05-8、2018・2021所得年2行（新基準2/2、旧基準1/2）、旧新定義を別列化、2021旧基準欠測維持。厚労省2022年国民生活基礎調査表11で貧困率3値・所得年を確認。CSV data/analysis_ready/H05_INCOME_POVERTY_INCOME_YEAR_STRUCTURAL_JOIN_20261217.csv、Blob 24c5bdce5f3a63dad3a8635617ee94a6b7de7a3b、コミット 66bb6b439a3f71e61acc649986370213e7b0e9c0、読み戻し完全一致。L2限定に追加、全125候補 {"L0":77,"L1":36,"L2":12,"L3":0,"L4":0,"L5":0}。個人・世帯連結や分析適格性を保証しない。HOLD／NOT_AUTHORIZED維持、本分析なし。次はH02救急搬送の週定義とG-MIS実績日の整合、H05-P003/J01等必要変数の共通年・定義を確認する。

## 候補別実数値結合 第2バッチ

2026-12-17T20:37:18.229733+09:00 JST：H02 {"snapshot_dates": 42, "prefecture_snapshot_rows": 1974, "common_numeric_rows": 1933, "dates_with_joint_numeric": 42, "fdma_missing_prefecture_rows": 0, "gmis_missing_ratio_rows": 41, "selected_hq_detail_rows": 2184, "source_value_matches": 2184, "source_mismatches": 0, "complete_52hq_dates": 42, "excluded_invalid_week_rows_all_input": 0}；H05 {"year_rows": 7, "all_six_numeric": 2, "common_years": ["2018", "2021"], "wage_income_numeric": 6, "gdp_employment_numeric": 7, "poverty_missing_rows": 5}；H04 {"year_rows": 3, "common_years": ["2020", "2021", "2022"], "consumption_numeric": 3, "gdp_numeric": 3}。L2限定追加 ['H02-P005', 'H02-P007', 'H04-P001', 'H05-P001', 'H05-P003', 'H05-P012', 'SUP-4', 'H05-J01']、全125候補 {'L0': 77, 'L2': 20, 'L1': 28, 'L3': 0, 'L4': 0, 'L5': 0}。management/ETHICS_CANDIDATE_STRUCTURAL_JOIN_BATCH02_20261217.json。選定消防本部と県全体の区別、G-MIS報告施設限定、所得年・暦年・実質指数と名目所得区別、欠測未補完。HOLD/NOT_AUTHORIZED維持。本分析なし。残課題 ['H02-P006/P011 diagnosis/treatment delay not joined; G-MIS and FDMA comparison population and source definition HOLD', 'P003/J01 only two poverty-complete years; more comparable observed years needed before analysis', 'H04-P002/P010 company revenue different scope/period; other L1 remain', 'HOLD_WEEK_CONVENTION_UNVERIFIED for variants unchanged; no analysis authorization']

## 候補別実数値結合 第3バッチ

2026-12-17T20:53:12.606980+09:00 JST：残L1 28件を判定、L2限定追加 ['H04-P002', 'H03-P009', 'CROSS-1']、到達段階 {'L0': 77, 'L2': 23, 'L1': 25, 'L3': 0, 'L4': 0, 'L5': 0}。H04 3年、H03 2所得年、CROSS 3年・完全キー ['2021']。25件は共通キー不成立等のためL1維持。H05の貧困率は既存2所得年以外を補完しない。management/ETHICS_CANDIDATE_STRUCTURAL_JOIN_BATCH03_20261217.json。欠測補完・重複作成・本分析なし。HOLD/NOT_AUTHORIZED維持。

## 第4バッチ H07追加原典

2026-12-17T20:58:32.695+09:00：第4バッチH07追加原典。JPSRE v20検索（全国学力 学習状況調査 保護者）0件、2026-12-17T20:57:20.907+09:00。文科省委託福岡教育大学報告書 https://www.mext.go.jp/content/20230601-mxt_chousa02-000029720-1.pdf PDF10頁表1.3から18行を抽出、data/analysis_ready/H07_PARENT_EDUCATION_SCORE_PUBLISHED_CROSSTAB_20261217.csv 保存・読戻し一致、commit 95d59535b8945cf94abd3ccc3c103bdfe3b96401。年度内標準化得点、休校共同観測なし、候補昇格なし、独立原典再照合未実施。本分析なし。

2026-12-17T20:59:52.049+09:00 H07追加取得：文科省 https://www.mext.go.jp/content/20230601-mxt_chousa02-000029720-1.pdf 表1.3の既存36数値を原典再確認。表1.4/1.6/1.7の66行を data/analysis_ready/H07_PARENT_SES_SCORE_CROSSTAB_EXTENSION_20261217.csv に保存、読戻し一致、commit c1657c3f5d4d7b4ea65d74359fdd87bd6482b3ab。累計84行。学歴別・所得別は別クロス表であり三変数共同観測ではない。休校キーなし、L0=77 L1=25 L2=23、分析未許可。正式台帳登録未完。

2026-12-17T21:00:58.827+09:00 H07第4バッチ追加：文科省 https://www.mext.go.jp/content/20230601-mxt_chousa02-000029720-1.pdf 表5.2/5.5/5.6の84行を data/analysis_ready/H07_POVERTY_HOUSEHOLD_STUDYTIME_CROSSTABS_20261217.csv に保存・読戻し一致。commit e34582bc40adb6162c73cefe36d1160dc9de4d68。累計168行。別クロス集計で三変数共同観測ではない。表5.6見出し中学校6年生は本文中3と不一致、学校段階のみ記録。表5.5本文と表の不一致は表値採用。教育支出未抽出、正式台帳未登録、L0=77 L1=25 L2=23、本分析なし。

2026-12-17T21:01:47.320+09:00 H07教育支出別学力84行追加、原典 https://www.mext.go.jp/content/20230601-mxt_chousa02-000029720-1.pdf 表1.9/1.10、data/analysis_ready/H07_EDUCATION_SPENDING_SCORE_CROSSTAB_20261217.csv 保存読戻し一致、commit 671b67d4a8e93a6d4f43be181e5d4db2cd90edf0。累計252行。別クロス集計、休校キーなし、分析未許可。

2026-12-17T21:50:02.063+09:00 H07補足252行→27列420行（平均168・標準誤差168・割合84）。data/analysis_unified/rh10/collection_v1/SUP-H07-SES.csv、commit 40faef173cb98c8ab2ffd4f0ee01d5e6774cb6f7、保存読戻し一致。MASTER_DATA_CATALOGに補足ID登録、正式109項目の変更なし。SHA256未計算、原典全数独立照合未完、HOLD/NOT_AUTHORIZED、L0=77 L1=25 L2=23、本分析なし。

2026-12-17T21:51:35.163+09:00 H02 JACSIS原著表1 https://pmc.ncbi.nlm.nih.gov/articles/PMC9037356/ 4指標（受診回避1367/17.7%、入院手術延期161/2.1%、薬不足379/4.9%、疾患悪化414/5.3%、分母7747）を data/analysis_unified/rh10/collection_v1/SUP-H02-JACSIS.csv に保存・読戻し一致、Blob 939a42cae2288f3526bca443da51d98974d148e6。B03-9既存同一論文ORと重複なし。周辺集計のみ、H02-P006/P011昇格なし、HOLD/NOT_AUTHORIZED、正式台帳未登録。本分析なし。

2026-12-17T21:53:43.698+09:00 H02 Terada2025 Table2 https://www.jmaj.jp/table.php?cid=table1&id=10.31662%2Fjmaj.2024-0226 96行（32カテゴリ×3性別）、data/analysis_unified/rh10/collection_v1/SUP-H02-TERADA.csv 保存読戻し一致 Blob 60716c39b650c4d5faa611b4dc71bec2c2a160ef。公表割合と分子分母丸め照合差異 []。調査2021-04～2022-03、SOE2020-04～05、解除後厳密期間不明。条件付き分母保持、個票なし、HOLD/NOT_AUTHORIZED、L0=77 L1=25 L2=23、本分析なし。

2026-12-17T21:54:32.622+09:00 H02 Takakubo2021 https://pmc.ncbi.nlm.nih.gov/articles/PMC8250737/ Table2 4行（249/37.8%,45/6.8%,37/5.6%,60/9.1%; n=659）を data/analysis_unified/rh10/collection_v1/SUP-H02-TAKAKUBO.csv に保存読戻し一致 Blob 4ec29e9345655fe34f012e935a52885e9dca3b62。関東標本、2020年5月調査、観測開始終了日不明。縦断追跡原著 https://pmc.ncbi.nlm.nih.gov/articles/PMC11239260/ を特定、未抽出。周辺集計のみ、HOLD/NOT_AUTHORIZED、L0=77 L1=25 L2=23、本分析なし。

2026-12-17T21:55:56.529+09:00 H02 Takakubo2024 DOI 10.2169/internalmedicine.2697-23 表3 https://pmc.ncbi.nlm.nih.gov/articles/PMC11239260/pdf/#page=6 初回2020年5月・追跡2021年2月、514人。受診低下・服薬不能・遠隔診療の既報OR/CI/p 2モデル計6行 data/analysis_ready/H02_TAKAKUBO_LONGITUDINAL_PUBLISHED_ESTIMATES_20261217.csv 保存読戻し一致=true Blob d4c9a7460f80520a3a0a2c43a8cb0eea2a7505f3。個票・アウトカム別人数未取得、モデル調整詳細未確認、診断遅延とは別、候補昇格なし、HOLD/NOT_AUTHORIZED、本分析なし。

2026-12-17T21:57:04.995+09:00 H02 HBCR Okuyama2022 https://academic.oup.com/jjco/article/52/10/1215/6652558 表1全24区分、表2全12区分、計36区分×4指標=144行を data/analysis_unified/rh10/collection_v1/SUP-H02-HBCR.csv 保存読戻し一致=true Blob b991f175144f1f5135273cba9b118486defb89cc。差・割合整合例外=[]。735継続施設の初回治療例を診断年で集計。2016–19平均は年別値でない。全がんと部位重複、診断遅延日数ではない。病期・月・地域未取得。HOLD/NOT_AUTHORIZED、候補昇格なし、本分析なし。

2026-12-17T21:58:17.185+09:00 H02 HBCR Table3 https://doi.org/10.1093/jjco/hyac129 18がん種 82病期区分 328行 data/analysis_unified/rh10/collection_v1/SUP-H02-HBCR-STAGE.csv 保存読戻し一致=true Blob b06465944efae03d03b7b4889bd58a6b739a65d7。公表数値丸め照合例外 []。2018–19平均、UICC8 summary stage、病期不明は表にない。本文の胆嚢癌stage II >10%記述と表-9.7%は不一致、表採用。HOLD/NOT_AUTHORIZED、本分析なし、候補昇格なし。

2026-12-17T21:59:13.569+09:00 NCC公式PDF https://www.ncc.go.jp/jp/information/pr_release/2021/1126/2020_innaigantouroku_zenkokusyukei.pdf 図2年次120行・図3月次比24行、計144行 data/analysis_unified/rh10/collection_v1/SUP-H02-HBCR-NCC.csv 保存読戻し一致=true Blob 3f03686e6f668959b2a2c13fc3a2b61ae20a8591。年次は拠点病院等、月次は735継続施設。月次実件数・地域別未取得。HOLD/NOT_AUTHORIZED、本分析なし。

2026-12-17T22:00:58.601+09:00 H02補足7ファイル726行をMASTER_DATA_CATALOGに登録（追加7）。月次構造結合 data/analysis_ready/H02_HBCR_POLICY_EPI_MONTHLY_STRUCTURAL_JOIN_20261217.csv commit 53710bb70281b24fb117dd0567de5c832808f397、12月キー、政策12/12、疫学完全月7/12（6–12月）、5月23日分のみで月値欠測。人流は県別のため除外。NCC公式PDF再取得。SHA256・原典独立全数照合・縦断27列未完。HOLD/NOT_AUTHORIZED、候補昇格なし、本分析なし。

第46段階成果記録（2026-12-18T09:05:10.894+09:00）：H01-E01/E02、P01-6×P02-1（外出頻度の代理）×E00-1、2020-01-16～06-28、47県×165日=7755組、0/0=6253、1/1=1455、0/1=47、期間外470、重複・数値異常0。X01-1と政策名称コード47/47一致、陽性原本列名と人流名称直接対応。入力Blob=3d56c83a911b0d4f3495b1dc840b6ba3a0b99fa8/c7cf1ac73e5029c6bbb7d9e90396e12f50976cea/0c5cc6b9c407230a5a2530bb784ddaaeda8e3de6/77693821bfe0802ba2f5cc896fefa10721c093e8。保存 data/analysis_ready/H01_EMERGENCY_STAYHOME_CASES_PREF_DAY_CANDIDATE_20261218.csv Blob=c4ddc71e268a24bd5e1636d22efc7859cf753152 commit=2e8f0233168310834205ad748c6f8cdd41628136、全行読戻し一致。HOLD/NOT_AUTHORIZED維持、因果未検証、84関係中24確認済（代理含む）、4範囲定義不足、11母集団不一致、45候補不足。
次工程：重症・死亡・医療逼迫の地域別同期間データを確認。Notion同期は別途確認。

第48段階（2026-12-18T09:06:51.451+09:00）：既存7755県日を47県等重みstayhome平均・陽性県合計・宣言適用県数上下限へ全国日次集約、E00-7主要系列・E00-8報告増分と2020-05-10～06-28の50日共通結合。data/analysis_ready/H01_EMERGENCY_STAYHOME_EPI_NATIONAL_DAY_CANDIDATE_20261218.csv Blob=f9bf4142cb307865428c707327478562af9b9ac3 commit=7df37290a5489472f8cc0d808c517c3c5106e19d、全行読戻し一致。入力Blob=c4ddc71e268a24bd5e1636d22efc7859cf753152/2ceffdc980418926c01246d2630d01c1728ba976/e52572e0e334d03fe923e82f91259551f73c142e。全国値の県別反復なし、死亡は報告日、重症はストック、因果未検証、HOLD/NOT_AUTHORIZED。A04-1/3・病床使用率はカタログ上期間不一致、A01-1週次消防本部は未結合。84関係中24確認済のまま。

第49段階（2026-12-18T09:08:06.388+09:00 JST）：第48段階全国日次5変数を完全週へ集約しA01-1の同一52消防本部current_overallのみ364行を結合、2020-05-11～06-28の7週・6変数・12列。週次陽性・死亡増分合計、重症・宣言適用県数・外出抑制平均、救急52本部合計1196/903/929/994/850/868/889。全国全消防本部ではない、標本7週、重複欠測0、因果未検証、NOT_AUTHORIZED維持。入力Blob=f9bf4142cb307865428c707327478562af9b9ac3/854718a4e2049f828d9c6078931a961fd20809f4（先頭5000行取得範囲内の対象系列）。保存 data/analysis_ready/H01_EMERGENCY_STAYHOME_EPI_EMERGENCY_TRANSPORT_WEEK_CANDIDATE_20261218.csv Blob=5824c3a03fd3db0843a85c3612e8791f18fd427b commit=111e7fba94aeea032fa3a2f6cb44c8fc58ce8f93、読戻し一致。84関係の再分類未実施、24確認済維持。

第50段階（2026-12-18T09:08:52.355+09:00 JST）：P02-1個別CSV全8225行再取得、2020-01-06～06-28の175日×47県、入力Blob=3d56c83a911b0d4f3495b1dc840b6ba3a0b99fa8。既存系列では6/29以降延長不可。P01-2/P01-12は政策であり実行動の代替不可。第49段階6変数7週維持、追加取得候補は別定義人流系列として管理し連結しない。HOLD/NOT_AUTHORIZED維持。

第51段階（2026-12-18T09:09:35.979+09:00 JST）：Google Community Mobility Reports公式公開ページ https://www.google.com/covid19/mobility/ と定義 https://www.google.com/covid19/mobility/data_documentation.html?hl=ja を確認。2022-10-15更新終了、住宅滞在時間の基準比変化をREQ-002の独立代理候補とする。訪問回数とは異なる。位置履歴同意者標本、欠測・長期比較・地域比較に注意。原CSV候補 https://www.gstatic.com/covid19/mobility/Global_Mobility_Report.csv 、実数未取得・未結合、P02-1と接続しない。HOLD/NOT_AUTHORIZED維持。

第53段階 JST=2026-12-18T09:13:45.102+09:00。Google Community Mobility Reportsの第三者保存版datawookie/mobility masterを取得、2020/2021/2022年の原本3件を同一Git Blobで保存・読戻しPASS、研究用年別14列3件を保存・読戻しPASS。総46752行（全国974、県別45778=47県×974日）、期間2020-02-15～2022-10-15、重複キー0、地域名称コード既存P02-1と47/47一致。6指標欠測(retail=0,grocery=0,parks=369,transit=15,workplaces=0,residential=0)。住宅は曜日別基準滞在時間変化率、旧P02-1 stayhomeとは非同一定義。公式配信ファイルとの原本バイト同一性未照合、再配布版・原典品質HOLD、NOT_AUTHORIZED維持、正式109項目の追加なし。上流Blob 2020=7da303eec22c15370c21973dcd498d19937c6a3b/2021=bc49c1f6cde98ff4717e3f185b293e60b929fb54/2022=6cf325bb119763d3237a84a1afcb663897cdb298。研究用Blob 2020=41b359e828d938e16838ee35b7d39ad84465d384/2021=8c846565bb5f348445a882a5f910a97dd8edbcfc/2022=7c2dc90057bc462e98efe68f873af822784d6dc1。
原本：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/google_mobility/2020_JP_Region_Mobility_Report.csv；https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/google_mobility/2021_JP_Region_Mobility_Report.csv；https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/raw/google_mobility/2022_JP_Region_Mobility_Report.csv
研究用：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/SUP_P02_GOOGLE_MOBILITY_JP_2020.csv；https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/SUP_P02_GOOGLE_MOBILITY_JP_2021.csv；https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/SUP_P02_GOOGLE_MOBILITY_JP_2022.csv

第53段階・長期実数値結合 2026-12-18T09:17:31.025+09:00 JST：P01-2全国政策厳格度×SUP-P02-GOOGLE全国住宅滞在変化率（独立代理）×E00-1全国新規陽性報告×E00-7全国重症ストック×E00-8死亡報告増分、2020-05-10～2022-10-15で889日共同観測、2022-09-26前869日・後20日を明示。data/analysis_ready/H01_POLICY_GOOGLE_MOBILITY_EPI_NATIONAL_DAILY_20200510_20221015_CANDIDATE.csv Blob=44b3f60efe95f500f13fb3891a8e985a304e60b3 commit=671007f210c0c7fad278e9ca6d3056ab25d939f0、読戻し一致。さらにA01-1救急搬送困難current_overall 52消防本部×126週=6552消防本部週を全44308原行から検査、2020-05-11～2022-10-09の126週同一消防本部構成（数値全完備125週）。2022-03-07～03-13の秋田市消防本部1件欠測→同週搬送合計を欠測として保持、ゼロ補完しない。data/analysis_ready/H01_POLICY_GOOGLE_MOBILITY_EPI_FDMA_WEEKLY_20200511_20221009_CANDIDATE.csv Blob=e66bf6adf9cd79140220bb7d412f30673a91eb67 commit=949ac48323e2a92f81c82fd3edc778d2243529ee、読戻し一致。全国値と52消防本部部分集計は母集団相違、Google公式配信バイト未照合、比較・因果判断・分析許可不可。第49段階旧7週とは外出抑制・政策変数の定義が異なる。HOLD/NOT_AUTHORIZED維持、84関係の昇格・正式109項目変更なし。
成果：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_POLICY_GOOGLE_MOBILITY_EPI_NATIONAL_DAILY_20200510_20221015_CANDIDATE.csv；https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_POLICY_GOOGLE_MOBILITY_EPI_FDMA_WEEKLY_20200511_20221009_CANDIDATE.csv

第54段階 JST=2026-12-18T09:24:03.078+09:00、正式方法論v1.2に従うH01長期6変数週次QA：126週、全6変数完備125週、陽性報告制度変更前124週（完備123）、変更後2週。週7日整合・52消防本部構成一致、2022-03-07～13秋田市消防本部欠測保持。週次lag1自己相関＝政策0.964812、住宅0.430869、陽性0.961547、重症0.953921、死亡0.946379、搬送困難0.956535。制度変更前15ペアのPearsonレベル/1階差分を計算し既存進捗チェックポイントlatest_h01_method_v12_stage54に格納（例：陽性×搬送困難 r=0.866869、差分r=0.627826；政策×重症 r=0.571732、差分r=0.207327）。これらは推論・因果・論文採用不可の記述診断値。M01条件付き記述、M03/M04探索的、M02/M05/M06/M07は推論条件不足、M08/M09不適用。時系列HAC・事前ラグ・BH-FDR・交絡定義・比較母集団未整備、原典第三者保存版未照合、NOT_AUTHORIZED維持。根拠：management/METHODOLOGY_V1_2_FINAL_20261215.md。チェックポイントコミット1c600714d65a9e1c258b4a13164f83a170658b79。

## 第55段階：地域整合した人流→感染→救急搬送困難の候補ネットワーク（2026-12-18T09:27:46.926+09:00 JST）

- 目的：最上位研究計画のH01/H02/H09に対し、政策・行動→感染→医療機会の経路で倫理的な到達アウトカムを設定。**この矢印は仮説のみ**で、因果関係・政策効果は立証していない。
- 日本47都道府県×126完全週（2020-05-11～2022-10-09）＝**5,922県週**。Google Mobility公式公開データの第三者保存版（datawookie/mobility）6指標、厚労省新規陽性報告47県、FDMA救急搬送困難52指定消防本部をX01-1都道府県コードで結合。各県の消防本部は1～3で、県全域を代表しない。
- 住宅滞在時間変化・県別陽性報告5,922/5,922、救急搬送の実数5,921/5,922、Google 6指標完全5,850/5,922、両者完全5,849/5,922。Googleの日別原値欠測は公園369、交通15、他4指標0。7日未満の指標平均は空欄を保持。秋田市消防本部2022-03-07週の数値欠測は0補完せず、当該県週の搬送合計を空欄にした。
- 厚労省公表県別日次CSV原本Blob `0c5cc6b9c407230a5a2530bb784ddaaeda8e3de6` の1209日×47県について、県値の和＝ALL全国値 **1209/1209日一致**。県週を合算した全国新規陽性報告数も既存全国日次結合からの週合計と **126/126週一致**。原典 https://www.mhlw.go.jp/stf/covid-19/open-data.html 。2022-09-26以降の報告制度変更は週次フラグで区別する。
- 原本3年46,752行の年間変換照合は2020年15,408/15,408、2021年17,520/17,520、2022年13,824/13,824、差異0。公式Google配信ファイルとの独立同一性照合は未完了。Watanabe/Yabu P02-1との系列同一視を禁止。
- **成果正本**：[都道府県週次候補CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_GOOGLE_MOBILITY_FDMA_PREFECTURE_WEEK_CANDIDATE_20261218.csv)（5,922行・24列、Blob `6a0e4939062bf79d8f9232d288e9530131242754`、保存読戻し完全一致、commit `cde9156d0f23adbccee50b1d378fb899ea33a560`）。比較資料：[全国889日・11系列](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_GOOGLE_MOBILITY_POLICY_EPI_NATIONAL_DAY_CANDIDATE_20261218.csv)／[全国126週・52本部](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_GOOGLE_MOBILITY_POLICY_EPI_TRANSPORT_WEEK_CANDIDATE_20261218.csv)。先行第53・54段階の既存候補も履歴として保持。
- 正本登録：`management/ETHICS_PROGRESS_CHECKPOINT_20261217.json` キー `latest_h01_regional_panel_stage55`（commit `bd81c81dfe32a430c62ad2bd415ca69a44bf43b8`）、`management/ETHICS_REQUIRED_VARIABLE_REGISTER_20261217.csv` の4行（commit `2b9db271aed234ad61d299cc2ce98455b7b9a64b`）、`management/MASTER_DATA_CATALOG.csv` の4行（commit `de414a47f7f6cb18d6fc22a4ff629843f936d17c`）。新規管理台帳は作成していない。
- **未解決**：各県の対象消防本部は部分集計で人口分母・全事案母数が不明、全国的政策と県別活動の交絡、週内変動と感染までのラグ、季節性・ワクチン接種率・変異株、経時自己相関、Google居住指標の位置情報同意標本、報告定義変更。M09パネルの構造候補は得たが、推定・因果判断に必要な適格性審査は未完了。**HOLD / NOT_AUTHORIZED、正式109項目・84関係中24件の判定・正式分析許可0を維持。**

第55段階 JST=2026-12-18T09:28:26.817+09:00：VRS週次追加結合 data/analysis_ready/H01_POLICY_GOOGLE_MOBILITY_EPI_FDMA_VRS_WEEKLY_CANDIDATE_20261218.csv Blob=fd630f76b8b5dc1b1cbe3605a7177caf1e4e6427。126週、VRS完備78週、制度変更前76週、搬送も完備77週、前週VRS完備77週。原本Blob 644dec7d978b22d7af10d3e141e250793be20b50、週次入力 e66bf6adf9cd79140220bb7d412f30673a91eb67。第1～3回接種件数、前週第2・3回接種件数、前週陽性報告数。欠測補完なし、接種率・免疫率ではない。全国と52消防本部の母集団差、変異株週定義HOLD、NOT_AUTHORIZED維持。84関係昇格なし。本分析なし。

第56段階 JST=2026-12-18T09:30:10.196+09:00：651系統×176週原本全セル検査、既存週総数176/176一致。ISO仮定で126週候補へ標本総数・最多個別系統・割合・検出系統数・HHIを追加。正標本126週、VRS搬送完備77週（制度変更前75）。主要変異株群分類ではない。週定義HOLD維持：民間検査機関2023年第42/43週は月～日と確認 https://id-info.jihs.go.jp/relevant-information/covid-19/past-variants/20231106_42wk_minkan_lineage.pdf 及び https://id-info.jihs.go.jp/relevant-information/covid-19/past-variants/20231113_43wk_minkan_lineage.pdf 、全国歴史CSVへの直接適用未証明。成果 data/analysis_ready/H01_EPI_FDMA_VRS_LINEAGE_WEEKLY_PROVISIONAL_20261218.csv Blob=bcee744aed35cdc2c4e6f5998d8fd892aed1fce6 commit=7698e8f10102c16c4551fe2ea49e9dec97791d69 全文読戻し一致。NOT_AUTHORIZED、84関係昇格なし、本分析なし。

第57段階 JST=2026-12-18T09:31:23.465+09:00：Pango公式alias_key.json https://github.com/cov-lineages/pango-designation/blob/master/pango_designation/alias_key.json Blob=7fd5e4af153338333a04ba94a6662596b2730114 を取得、別名再帰展開し主要5群・その他・組換え・不明に分類。系統数={"alpha":2,"beta":2,"gamma":2,"delta":72,"omicron":417,"other":85,"recombinant":69,"unknown":2}、全176週標本数={"alpha":52892,"beta":27,"gamma":104,"delta":99432,"omicron":293356,"other":40420,"recombinant":6938,"unknown":1493}。組換えは親群に強制分類せず、その他は主要5群以外。126週の全群合計と既存標本数一致。成果 data/analysis_ready/H01_EPI_FDMA_VRS_VARIANT_GROUP_WEEKLY_PROVISIONAL_20261218.csv Blob=f037df7f413005daecdb552c9560cd37df187d44 commit=ec0d5ccebb98b9b5307e6254e4bbd8f7953511de 全文読戻し一致。現行alias版を使用、2023年当時版との一致未確認、週定義HOLD、NOT_AUTHORIZED、84関係昇格なし。本分析なし。

第58段階 JST=2026-12-18T09:33:06.330+09:00：data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv Blob=0dae8df9d72180557741ebf540c9a326896b55c2 commit=39d8c91a1f20e5078c5cbca981dc710751139a87、126週連続性確認、季節sin/cos（365.2425日周期）、2～4週先行陽性報告、前4週平均、週指数追加。報告制度境界を跨ぐラグは欠測。VRS搬送4週ラグ完備75週、制度変更前75週。8構成比同時投入不可、基準区分は分析前に指定。既存変数管理3行更新 commit=9ce1b6e2121c686a4641b365b1981edcf6020ced、読戻し一致。正式分析・84関係昇格なし、NOT_AUTHORIZED、週定義HOLD。

第59段階 JST=2026-12-18T09:34:08.015+09:00：data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv Blob=0dae8df9d72180557741ebf540c9a326896b55c2、制度変更前完全ケース75週、10説明変数の設計診断VIF={"stringency_mean":9.04,"google_national_residential_pct_change_mean":2.204,"prior_4week_positive_mean":5.16,"vrs_second_week_sum":11.648,"vrs_third_week_sum":5.537,"delta_share":17.481,"omicron_share":66.411,"season_sin":16.109,"season_cos":5.763,"week_index":61.492}。転帰回帰・検定なし。M01～09判定={"M01":"CONDITIONAL_DESCRIPTIVE","M02":"HOLD_NO_COMPARABLE_BASELINE","M03":"EXPLORATORY_ONLY","M04":"EXPLORATORY_ONLY","M05":"HOLD_PREDEFINED_LAG_AND_AUTOCORRELATION","M06":"HOLD_CONFOUNDERS_AND_COLLINEARITY","M07":"HOLD_SCOPE_WEEK_DEFINITION_COLLINEARITY","M08":"NOT_APPLICABLE_NO_COMPARISON_GROUP","M09":"NOT_APPLICABLE_NATIONAL_SERIES"}。既存チェックポイント更新 08814052ecc3d7aa42177b0825aa792d8315c451、全文読戻し一致。週定義・母集団・接種率HOLD、NOT_AUTHORIZED、24/84維持。次はH02～H10の直接測定不足を既存資料優先で補完。

第60段階 JST=2026-12-18T09:38:14.723+09:00：内閣府令和7年調査図7 https://www.cao.go.jp/kodoku_koritsu/torikumi/zenkokuchousa/r7/pdf/tyosakekka_point.pdf#page=5 から2021～2025年全国対面交流頻度8区分40公表割合を転記、5年CSV data/analysis_ready/H03_H08_FACE_TO_FACE_CONTACT_ANNUAL_20261218.csv Blob=2c3e32d13211e5feb1dce26b3928bf7caa577a56 commit=a7c13f71e31cb108d1244efb038867306a74f4a2、読戻し一致。2021～23年は令和5年概要図2-1 https://www.cao.go.jp/kodoku_koritsu/torikumi/zenkokuchousa/r5/pdf/tyosakekka_gaiyo.pdf#page=41 と24/24一致。孤独感・社会的孤立全体と区別、個票結合なし、16候補昇格なし、24/84維持。原本PDF全体保存未実施。チェックポイント ddbecff5ded6ebff2575812a263042cfdaf6ce2d。NOT_AUTHORIZED。

第61段階 JST=2026-12-18T09:39:35.834+09:00：内閣府令和7年調査図8–10 https://www.cao.go.jp/kodoku_koritsu/torikumi/zenkokuchousa/r7/pdf/tyosakekka_point.pdf#page=5 の原典画像から2022–25年44割合を転記。社会参加・手助け意向は全回答者、支援は不安悩みあり回答者。成果 data/analysis_ready/H03_H08_SOCIAL_PARTICIPATION_SUPPORT_ANNUAL_20261218.csv Blob=679dd4240799d9305ba147035166f93585a6f76b commit=dfe4b00e15857a2d961ec3db8ade63c1a914b7c5 全文読戻し一致。個票・健康経済クロス集計未取得、原本PDF保存未実施、24/84維持、NOT_AUTHORIZED。チェックポイント a8f0151865bb5b08737beb5319484d6e9fb8bfd9。

第62段階 JST=2026-12-18T09:40:32.313+09:00：内閣府2023年図1-25/26 https://www.cao.go.jp/kodoku_koritsu/torikumi/zenkokuchousa/r5/pdf/tyosakekka_gaiyo.pdf#page=20 公表表から対面交流頻度別孤独感直接・UCLA間接質問88割合、8分母を保存 data/analysis_ready/H03_H08_CONTACT_LONELINESS_CROSSTAB_2023_20261218.csv Blob=89880e7ed51256bc582aa9d65af92b1d8541a5d8 commit=8020abcf0ca1dfb8fdd11f7f8dacff16f7ed8b85。割合和丸め許容0.31ポイント以内、全文読戻し一致。全体11141、頻度回答分類10498、差643。個票・臨床精神健康・所得との直接共同観測なし。24/84維持、NOT_AUTHORIZED。チェックポイント 2e3dcea52d6f70daac5db7897332b7a9c5e35f47。

第64段階 JST=2026-12-18T09:41:53.394+09:00：内閣府2024年図1-29/30 https://www.cao.go.jp/kodoku_koritsu/torikumi/zenkokuchousa/r6/pdf/tyosakekka_gaiyo.pdf#page=22 原典画像確認、88割合・8分母、16分布合計検査PASS、data/analysis_ready/H03_H08_CONTACT_LONELINESS_CROSSTAB_2024_20261218.csv Blob=96cbdbb0d92ba3d38e7cb758a5265f76780c4f8a commit=73e34d100c868606023ab0fd193407f32c494421 全文読戻し一致。2022年・健康所得クロス集計・原本保存未完、NOT_AUTHORIZED、24/84維持。チェックポイント ee4f73cc319018ed0cb1c2fc5988049e8cd965c1。

第65段階 JST=2026-12-18T09:42:38.122+09:00：JACSIS 2020–2021 https://doi.org/10.3389/fpubh.2023.1094340 Table 2 世帯所得6区分の孤立割合・95%CI・公表差54数値を保存 data/analysis_ready/H03_H08_JACSIS_INCOME_ISOLATION_PUBLISHED_20261218.csv Blob=bc6558e3de1ede5b42da78f9bb5e17b5737310dd commit=90e3a83eae64194781c846efc78386215066bf4a、全文読戻し一致。所得は経済困窮そのものではない。精神健康関連原著 https://pmc.ncbi.nlm.nih.gov/articles/PMC8394951/ および https://pmc.ncbi.nlm.nih.gov/articles/PMC8282418/ 特定、詳細表未抽出。個票・原本保存なし、24/84維持、NOT_AUTHORIZED。チェックポイント 8c42ff72497b072180214689c95da0a06408da6b。

第66段階 JST=2026-12-18T09:43:20.625+09:00：https://pmc.ncbi.nlm.nih.gov/articles/PMC8394951/pdf/#page=8 Table 5 確認可能な継続・新規孤立2群×4転帰8推定値を data/analysis_ready/H03_JACSIS_ISOLATION_MENTAL_HEALTH_PUBLISHED_20261218.csv に保存 Blob=29fce216007f3f06df5766d08228aa65c4b588d2 commit=68fdbe6cbadbacb6d51983a16a4c7f4699aa2b87。新規孤立の心理的苦痛・自殺念慮CIは1を含む。継続孤立の自殺念慮ORは1未満。孤独感・感染恐怖は標準化β、CI未収録。孤立解消群・調整因子詳細・原本PDF未取得。独自分析なし、24/84維持、NOT_AUTHORIZED。チェックポイント 4b8cd5132bd63af40c2bf9205dd9397883d51462。

第67段階 JST=2026-12-18T09:44:32.437+09:00：第60–66段階成果6 CSVのBlob照合6/6一致、REQ-011/012/013既存行更新 27f70fcba5023eea876b7717064587017119092a、REQ-011/013限定取得、REQ-012直接規模未確認維持。原典独立再照合・孤立解消群未取得、24/84維持、NOT_AUTHORIZED。チェックポイント 4e8675d12b5b23e3b3d0fe3b323b24b149ab2a41。

第68段階 JST=2026-12-18T09:47:01.721+09:00：既存S07 data/analysis_items/ethics_redesign_stage2_20261217/literature_evidence_8.csv Blob=a90ea97debb84bd2bb6a1844944894e634708070 の4分子分母を data/analysis_ready/REQ014_INFECTION_ANXIETY_MEDICAL_ACCESS_PUBLISHED_20261218.csv に構造化、Blob=cb5a330fad8fa071b7f68abd2b2aef0a974c8cca、659人の同一標本、原著独立照合なし、尺度詳細未確認。REQ-014更新、H04/H08直接関係未充足、24/84維持、NOT_AUTHORIZED。

第69段階 JST=2026-12-18T09:47:57.343+09:00：感染不安関連5原著を探索、出典・測定範囲・公表係数2件を既存チェックポイントstage69_infection_anxietyへ記録 9f1e8e0eabeeee33984dc49a550061a0800ad6ba。社会的不安・STAIは感染恐怖尺度と区別、外食頻度は支出額と区別。直接感染不安×消費・予防係数の詳細表未抽出、個票なし、24/84維持、NOT_AUTHORIZED。

第71段階 JST=2026-12-18T09:51:09.102+09:00：第70段階14数値を原著日本語・英語抄録および藤田医科大学公開抄録と照合、6係数・8割合を data/analysis_ready/H08_NORMS_PREVENTIVE_BEHAVIOR_PUBLISHED_20261218.csv / data/analysis_ready/H01_H08_JACSIS_BEHAVIOR_ENDPOINTS_20261218.csv に保存、読戻し一致。β=.132の日本語実行可能性認知と英語反応効果性認知の不一致をHOLD、交互作用詳細保留。REQ-002/039/044既存行リンク更新、取得状態維持。原本全文・CI・個票未取得、24/84維持、NOT_AUTHORIZED。出典 https://www.jstage.jst.go.jp/article/jph/68/9/68_20-112/_article/-char/ja https://doi.org/10.1177/10105395241305929 https://pure.fujita-hu.ac.jp/ja/publications/changes-in-personal-behaviors-during-and-after-the-covid-19-pande/。

第72段階 JST=2026-12-18T09:52:36.849+09:00：総務省統計ヘッドライン https://www.stat.go.jp/info/headline/pdf/202103.pdf#page=10 https://www.stat.go.jp/info/headline/pdf/202105.pdf#page=10 より二人以上世帯実質消費支出前年同月比15月を data/analysis_ready/H04_REAL_HOUSEHOLD_CONSUMPTION_YOY_MONTHLY_20261218.csv に保存、重複11月一致、Blob=65daecf9bd3ec7691233d8ce5b8c30b9799c3c9f。REQ-015リンク更新、実質額・業種別需要・長期CSV・政策等との結合未完了、24/84維持、NOT_AUTHORIZED。長期表 https://www.e-stat.go.jp/stat-search/files?iroha=10&layout=dataset&page=1&stat_infid=000040270648&toukei=00200561。

第73段階 JST=2026-12-18T09:53:53.248+09:00：4変数月次結合 data/analysis_ready/H04_CONSUMPTION_POLICY_CASES_RESTAURANT_MONTHLY_CANDIDATE_20261218.csv Blob=d8f7b4fd784fc6569fe8812040b65e1951952968、15月中完全候補14月。2020-01陽性は不完全月として空欄、飲食店名目売上と前年同月比を保持。原典独立照合なし、母集団・名目実質差、24/84維持、NOT_AUTHORIZED。入力Blob 65daecf9bd3ec7691233d8ce5b8c30b9799c3c9f/dc4a5c3067c86467ec3403edb05cfdd76df4d31b/e677051c3501f8bc64c9cc70e8ff869ee5417db6/a37f19d37f824b15ba3b0103d4dddad611f60425。

第75段階 JST=2026-12-18T09:56:57.290+09:00：TDB原典 https://www.tdb.co.jp/resource/files/assets/d4b8e8ee91d1489c9a2abd23a4bb5219/979c2e578b09490aa3c37abf300309c3/p210401.pdf#page=1 月別表24月、年度合計784/715一致。data/analysis_ready/H04_TDB_RESTAURANT_BANKRUPTCY_MONTHLY_20261218.csv と data/analysis_ready/H04_FIVE_VARIABLE_MONTHLY_CANDIDATE_20261218.csv 保存、完全5変数候補14月、前年比付き12月。法的整理・負債1000万円以上のみ、資金繰り・原本PDF・変数管理更新未完、24/84維持、NOT_AUTHORIZED。

第76段階 JST=2026-12-18T09:58:28.704+09:00：日銀短観資金繰り判断DI全産業6時点24値を data/analysis_ready/H04_BOJ_CASHFLOW_DI_QUARTERLY_20261218.csv 保存、重複8値一致。REQ-017部分取得、REQ-018未取得。全産業と飲食業を区別、月次補間なし、支援・期間延長・結合未完、24/84維持、NOT_AUTHORIZED。出典 https://www.boj.or.jp/statistics/tk/yoshi/tk2003.htm;https://www.boj.or.jp/statistics/tk/yoshi/tk2006.htm;https://www.boj.or.jp/statistics/tk/yoshi/tk2012.htm;https://www.boj.or.jp/statistics/tk/yoshi/tk2103.htm。

第77段階 JST=2026-12-18T09:59:39.524+09:00：既存5変数月次と全産業資金繰りDIを四半期候補 data/analysis_ready/H04_SIX_VARIABLE_QUARTERLY_CANDIDATE_20261218.csv に集計、5四半期中4完全候補。消費は月次前年比の単純平均（四半期前年比ではない）、DIは期末月調査値、2020Q1陽性欠測、補間なし。原典再照合・業種別DI・期間延長・支援指標・変数管理更新未完。24/84維持、NOT_AUTHORIZED。

第78段階 JST=2026-12-18T10:01:10.678+09:00：data/analysis_ready/H04_CONSUMPTION_MONTHLY_EXTENDED_20261218.csv に48月（新規33月）、2021～23年年報の実質前年比・名目額各36値。2021年1～3月旧値-6.1/-6.6/6.2→-6.0/-6.5/6.5、CPI基準改定。旧結合は再計算必要。2020年未再照合、管理変数行・再結合未更新、NOT_AUTHORIZED。

第79段階 JST=2026-12-18T10:09:00.073+09:00：data/analysis_ready/H04_EXTENDED_MONTHLY_JOIN_CANDIDATE_20261218.csv 全48月、4変数完全候補35、報告変更前31、5変数14。2022-09混在区分、欠測補間なし、原典再照合保留（第78段階転記含む）、正式分析未許可。旧成果保持、変数管理更新未完。

第80段階 JST=2026-12-18T10:37:51.873+09:00：TDB月報 https://www.tdb.co.jp/resource/files/assets/d4b8e8ee91d1489c9a2abd23a4bb5219/8d85d239df814a2ea5c45f817241ffaa/2311data.pdf#page=6 ; https://www.tdb.co.jp/resource/files/assets/d4b8e8ee91d1489c9a2abd23a4bb5219/0c261083633346a89796df96653a0f5b/2025%E5%B9%B410%E6%9C%88%E5%A0%B1%28%E7%99%BD%E9%BB%92%29.pdf#page=6 から2021～24年48月件数・負債額取得、旧3月一致、年計件数4/4一致。負債額年計照合 [{"y":2021,"count":569,"countExpected":569,"debt":37618,"debtExpected":37618},{"y":2022,"count":452,"countExpected":452,"debt":47962,"debtExpected":47962},{"y":2023,"count":768,"countExpected":768,"debt":52821,"debtExpected":52821},{"y":2024,"count":894,"countExpected":894,"debt":60005,"debtExpected":60005}]。data/analysis_ready/H04_TDB_RESTAURANT_BANKRUPTCY_2021_2024_20261218.csv と data/analysis_ready/H04_EXTENDED_FIVE_VARIABLE_MONTHLY_CANDIDATE_20261218.csv 保存、5変数完全候補35、制度変更前31。2020年・他系列原典再照合、変数管理更新未完。NOT_AUTHORIZED。

第81段階 JST=2026-12-18T10:40:29.982+09:00：data/analysis_ready/H04_CASHFLOW_DI_PUBLISHED_SUPPLEMENT_20261218.csv に大和総研本文明記4値（宿泊飲食中小2019-12=-10,2020-03=-37、全産業全規模2021-06/09=11）を二次資料として保存。出典 https://www.dir.co.jp/report/research/capital-mkt/securities/20200406_021445.pdf#page=4 ; https://www.dir.co.jp/report/research/capital-mkt/securities/20210706_022387.pdf#page=1 ; https://www.dir.co.jp/report/research/capital-mkt/securities/20211008_022570.html。日銀原系列未照合、グラフ概算不採用、2023延長・結合未完、NOT_AUTHORIZED。

第82段階 JST=2026-12-18T10:41:40.129+09:00：data/analysis_ready/H04_BOJ_CASHFLOW_DI_2017_2023_VERIFIED_20261218.csv 日銀原表 https://www.stat-search.boj.or.jp/ssi/mtshtml/co_q_7.html 2017～23年28時点84値、旧18値一致。業種別候補コードTK99F2100609GCQ03000（構成規則 https://www.stat-search.boj.or.jp/info/tankan_code.html、実在未確認）。全規模・業種別実数値・再結合未完、NOT_AUTHORIZED。

第83段階 JST=2026-12-18T10:43:00.471+09:00：data/analysis_ready/H04_EXTENDED_SIX_VARIABLE_QUARTERLY_CANDIDATE_20261218.csv 全16四半期、6変数完全候補11、報告変更前9。全産業規模別DI、消費月次前年比平均、欠測補間なし。第82段階含む原典独立再照合保留、業種別DI・支援指標・基準期間・変数管理更新未完、NOT_AUTHORIZED、24/84維持。

第84段階 JST=2026-12-18T10:44:42.998+09:00：data/analysis_ready/H04_SUPPORT_SIX_VARIABLE_MONTHLY_PROXY_20261218.csv 第43段階管理正本の支給決定額代理31月再利用、売上照合31/31、6変数代理28月、制度変更前24月。週終月帰属、実支給・暦月総額ではない。原典再照合・協力金融資未取得、NOT_AUTHORIZED。

第85段階 JST=2026-12-18T10:46:16.984+09:00：金融庁 https://www.fsa.go.jp/policy/chuukai/shiryou/questionnaire/220630/01.pdf#page=6 図表明記25月安定割合を data/analysis_ready/H04_FSA_CASHFLOW_STABILITY_MONTHLY_20261218.csv に保存、data/analysis_ready/H04_SEVEN_VARIABLE_MONTHLY_PROXY_20261218.csv 7変数代理19月（変更前19）。補数は資金不足割合ではない、回顧2波の比較可能性保留。REQ-018直接欠測維持、NOT_AUTHORIZED。

第86段階 JST=2026-12-18T10:47:30.263+09:00：金融庁原典画像 https://www.fsa.go.jp/policy/chuukai/shiryou/questionnaire/220630/01.pdf#page=6 25値照合、2021-06 85.8→85.0訂正、R2 data/analysis_ready/H04_FSA_CASHFLOW_STABILITY_MONTHLY_20261218_R2.csv / data/analysis_ready/H04_SEVEN_VARIABLE_MONTHLY_PROXY_20261218_R2.csv 優先、旧版履歴保持。悪化理由32値 data/analysis_ready/H04_FSA_CASHFLOW_DETERIORATION_REASONS_20261218.csv 保存。後続月次未取得、他入力原典未照合、NOT_AUTHORIZED。

第87段階 JST=2026-12-18T10:49:20.812+09:00：data/analysis_ready/H04_H06_H10_PRIVATE_ZERO_ZERO_LOAN_NATIONAL_20261218.csv 金融庁 https://www.fsa.go.jp/news/r5/ginkou/20240628/02.pdf#page=9 民間ゼロゼロ融資約137万件・約23兆円、申込2020-05～2021-03（実行期間とは区別）。返済本格化2023-07～2024-04。月次・政府系・協力金・適格者分母未取得、結合なし、NOT_AUTHORIZED、24/84維持。

第88段階 JST=2026-12-18T10:50:22.363+09:00：data/analysis_ready/H04_H06_H10_CREDIT_GUARANTEE_ANNUAL_20261218.csv 全国10年度・東京6年度、data/analysis_ready/H06_CREDIT_GUARANTEE_UTILIZATION_ANNUAL_20261218.csv 利用度5年。原典 https://www.zenshinhoren.or.jp/jfg/wp-content/uploads/2024/10/JP_Credit_Guarantee_System_in_Japan_2024.pdf#page=20 ; https://www.sangyo-rodo.metro.tokyo.lg.jp/documents/d/sangyo-rodo/5cf9370a4ce3fd5a8dcbb59f424137a4#page=183。全保証制度、年度単位、適格者申請率とは別。月次未取得、結合なし、NOT_AUTHORIZED。

第89段階 JST=2026-12-18T10:52:18.873+09:00：data/analysis_ready/H04_H06_H10_FISCAL_YEAR_GUARANTEE_ECONOMY_CANDIDATE_20261218.csv 全国10年度、完全7概念候補2年度。4月～翌3月集計、部分年度補間なし、DI期末、利用度年定義未確認につき結合除外。原典再照合保留、NOT_AUTHORIZED、24/84維持。

第90段階 JST=2026-12-18T10:54:22.571+09:00：data/analysis_ready/H04_H06_H10_GUARANTEE_ASSOCIATION_FY2020_PARTIAL_20261218.csv 中小企業庁2020年度原典の15協会8指標120値を部分移植。2022年度原典と旧全国値に承諾件数1件・金額9百万円差、原因未確定。平均残高と年度末残高区別。51協会全数・地域結合未完、NOT_AUTHORIZED。

第93段階 JST=2026-12-18T10:58:58.753+09:00：第92段階CSV保存済み51行を読み戻し確認。中小企業庁全国公表値との差（保存合算−公表）=[0,-2,4,0,0,-1,0,1]。個別原典未照合、HOLD_AGGREGATE_MISMATCH、地域結合禁止、NOT_AUTHORIZED。

第94段階 JST=2026-12-18T11:00:11.711+09:00：51行408数値の形式・非負整数検査、セーフティネット件数・金額の内数条件違反0。中小企業庁原典注4,5,6,10を検索抽出で確認。暫定値可能性明記、端数処理原因未確定。PDF直接取得失敗、個別原典照合未完、HOLD維持。

第95段階 JST=2026-12-18T11:01:06.193+09:00：data/analysis_ready/H06_H10_GUARANTEE_WITHOUT_GUARANTOR_FY2018_2025_20261218.csv 全国2018～2025年度8行、割合丸め8/8一致。旧全国承諾件数との差を保持。原典 https://www.chusho.meti.go.jp/kinyu/keieihosyou/download/kyokai_all.pdf#page=1。適格者申請率ではない。地域別追加取得未完、2020年度HOLD維持、NOT_AUTHORIZED。

第96段階 JST=2026-12-18T11:03:05.415+09:00：2022年度原典掲載協会順と2020年度保存CSVの名称順 51/51一致。原典 https://www.chusho.meti.go.jp/kinyu/shikinguri/hosho/jisseki/02/r4_all.pdf#page=1。PDF直接取得不可、通期数値なし。金融機関別上半期資料は掲載条件あり、代用せず。追加数値0、HOLD維持。

第97段階 JST=2026-12-18T11:04:24.193+09:00：data/analysis_ready/H06_JFC_COVID_LOAN_DECISIONS_MONTHLY_20261218.csv 日本公庫融資決定累計21時点、月次差分20件。原典 https://www.jfc.go.jp/n/ir/pdf/2022jfs00.pdf#page=19。初月差分なし、実行額・地域別・適格者申請率とは区別。NOT_AUTHORIZED。

第98段階 JST=2026-12-18T11:05:42.178+09:00：data/analysis_ready/H04_H06_EIGHT_VARIABLE_MONTHLY_PROXY_20261218.csv 48行、融資累計差分20/20一致、8指標共通16月（2020-07、2020-08、2020-09、2020-10、2020-11、2020-12、2021-01、2021-02、2021-03、2021-05、2021-06、2021-07、2021-08、2021-09、2021-10、2021-11）。既存保存値のみ、原典独立照合未実施、母集団・代理期間相違、NOT_AUTHORIZED。

第99段階 JST=2026-12-18T11:07:20.380+09:00：data/analysis_ready/H04_H05_H06_QUARTERLY_EMPLOYMENT_PROXY_20261218.csv 四半期16行、休業総数9期、9指標共通1期。休業原典HOLD、月次補間なし、年次失業・所得未結合、NOT_AUTHORIZED。

第100段階 JST=2026-12-18T11:08:34.266+09:00：data/analysis_ready/H05_SIMPLIFIED_EMPLOYMENT_PATHS_QUARTERLY_20261218.csv 休業帰結の簡素化候補11経路、延べ67行。経路間重複あり、原典未照合、統計分析なし、NOT_AUTHORIZED。

第101段階 JST=2026-12-18T11:09:57.612+09:00：data/analysis_ready/H05_ANNUAL_EMPLOYMENT_INCOME_ECONOMY_CANDIDATE_20261218.csv 年次7行、経済・雇用・賃金・所得共通4年。既存年次成果再利用、月次失業未取得、原典未再照合、NOT_AUTHORIZED。

第102段階 JST=2026-12-18T11:11:37.834+09:00：data/analysis_ready/H05_MONTHLY_ECONOMY_EMPLOYMENT_WAGE_CANDIDATE_20261218.csv 月次48行、10指標共通35月、失業率36件一致、政策36月一致。原典再照合・実労働時間未取得、NOT_AUTHORIZED。

第103段階 JST=2026-12-18T11:13:23.818+09:00：data/analysis_ready/H05_MONTHLY_ECONOMY_EMPLOYMENT_ABSENCE_CANDIDATE_20261218.csv 月次休業者36件既存監査と一致、就業者分母一致36・差異0、11指標共通35月。監査分母保持、休業時間・実労働時間未抽出、NOT_AUTHORIZED。

第104段階 JST=2026-12-18T11:14:58.299+09:00：data/analysis_ready/H05_EMPLOYMENT_WAGE_BASELINE_2017_2024_20261218.csv 2017–2024年96月、同月賃金基準2017–2019年、旧値照合 {"wage":[36,0],"employment":[36,0],"unemployment":[36,0],"rate":[36,0]}。原典再照合・労働時間抽出未完了、NOT_AUTHORIZED。


## 第105段階：正式84関係の再抽出・既存成果の部分再照合

記録日時JST：2026-12-18T14:16:12+09:00

正式仮説正本の関係行を全数抽出：H01=8、H02=6、H03=9、H04=7、H05=8、H06=6、H07=8、H08=12、H09=10、H10=10、合計84。以下は既存CSV全行の有限数値ペア再集計（代理・母集団差・原典HOLDを含むため正式昇格ではない）。

- data/analysis_ready/H01_POLICY_GOOGLE_MOBILITY_EPI_NATIONAL_DAILY_20200510_20221015_CANDIDATE.csv Blob=44b3f60efe95f500f13fb3891a8e985a304e60b3
  - H01-E01 stringency_index × google_residential_pct_change n=889 2020-05-10～2022-10-15
  - H01-E02 google_residential_pct_change × new_positive_reports n=889 2020-05-10～2022-10-15
  - H01-E03 new_positive_reports × severe_prevalent n=889 2020-05-10～2022-10-15
  - H01-E07 severe_prevalent × death_report_increment n=889 2020-05-10～2022-10-15
- data/analysis_ready/H01_POLICY_GOOGLE_MOBILITY_EPI_FDMA_VRS_WEEKLY_CANDIDATE_20261218.csv Blob=fd630f76b8b5dc1b1cbe3605a7177caf1e4e6427
  - H01-E04 vrs_second_week_sum × new_positive_reports_sum n=78 2021-04-12～2022-10-03
  - H01-E05 vrs_second_week_sum × severe_daily_mean n=78 2021-04-12～2022-10-03
  - H01-E06 severe_daily_mean × transport_difficulty_52_departments_sum n=125 2020-05-11～2022-10-03
  - H01-E08 transport_difficulty_52_departments_sum × death_report_increment_sum n=125 2020-05-11～2022-10-03
- data/analysis_ready/H04_SEVEN_VARIABLE_MONTHLY_PROXY_20261218_R2.csv Blob=5332ad193c4885324da3350a79e3be3615d27d40
  - H04-E01 stringency_mean × real_consumption_yoy_pct n=36 2020-01～2022-12
  - H04-E03 real_consumption_yoy_pct × restaurant_sales_million_jpy n=48 2020-01～2023-12
  - H04-E04 restaurant_sales_million_jpy × fsa_stable_pct n=25 2020-02～2022-02
  - H04-E05 support_decision_amount_100million_jpy_proxy × restaurant_sales_million_jpy n=31 2020-07～2023-03
  - H04-E06 support_decision_amount_100million_jpy_proxy × fsa_stable_pct n=19 2020-07～2022-02
  - H04-E07 fsa_stable_pct × restaurant_bankruptcies n=25 2020-02～2022-02
- data/analysis_ready/H05_ANNUAL_EMPLOYMENT_INCOME_ECONOMY_CANDIDATE_20261218.csv Blob=e3b9ddaf567d52aabd2bacd9270efd9255348c18
  - H05-E01 gdp_growth_pct × unemployment_pct n=7 2017～2023
  - H05-E04 unemployment_pct × household_nominal_income_10000_jpy n=6 2017～2023
  - H05-E05 real_wage_index_2020_100 × household_nominal_income_10000_jpy n=6 2017～2023
  - H05-E08 household_nominal_income_10000_jpy × poverty_new_pct n=2 2018～2021

H01住宅滞在は予防行動代理、重症ストックは重症化率ではない、接種件数は接種率ではない、搬送は52消防本部部分集計。H04消費世帯・飲食売上・全業種資金繰りの母集団差、支給決定額代理。H05全国集計は個票ではない。旧24/84は正式再判定完了まで維持。残66関係の全数再照合および既存判定との重複除去未完。本分析NOT_AUTHORIZED。新規台帳なし。

## 第108段階：正式関係別の既存証拠再割当

記録日時JST：2026-12-18T14:20:10.116+09:00

正式仮説正本 Blob 596d86bab0f0a710526fa53f3b256392a53dbe82 再取得。H03-E03 所得階級×孤立：H03_H08_JACSIS_INCOME_ISOLATION_PUBLISHED_20261218.csv 6行（所得は困窮代理、公表推定）。H03-E06/H08-E12 孤立×精神健康：H03_JACSIS_ISOLATION_MENTAL_HEALTH_PUBLISHED_20261218.csv 8行（同一証拠、独立二重計上禁止、公表OR）。H07-E04 家庭資源×学習機会：H07_POVERTY_HOUSEHOLD_STUDYTIME_CROSSTABS_20261217.csv poverty_status 別学習時間 48行（公表クロス集計）。保護者学歴・教育費×学力は直接の正式辺ではなく補助証拠。交流×孤独感は孤立と精神健康を同一視せず補助証拠。

H05_MONTHLY_ECONOMY_EMPLOYMENT_ABSENCE_CANDIDATE_20261218.csv Blob 27f75e186c415d6c00e1d8118e3a8c3b0e2420df：H05-E01 実質消費前年比×失業率36月、H05-E02 実質消費前年比×休業者数36月、H05-E03 休業者数×実質賃金36月（2020-01～2022-12）。後二者は実労働時間ではないため代理候補のみ。E01既照合、追加実数値対候補2辺、厳密再照合18/84維持。公表証拠4辺を独自結合に加算しない。旧24/84維持、NOT_AUTHORIZED。新規ファイルなし。原典独立再照合・変数CSV反映未完。

## 第109段階：H02・H06・H09・H10既存成果照合
記録日時JST：2026-12-18T14:21:29.565+09:00
正式正本再確認：H06-E01は経済的損失→支援アクセス（実受給ではない）。H04_H06_EIGHT_VARIABLE_MONTHLY_PROXY_20261218.csv Blob b41340da6d0ca1c943bcd52748ad83b9eb484a25 全48行から有限数値対を再集計。売上×JFC融資決定20、消費×決定20、決定×資金繰り20、決定×倒産20、決定×負債11、政策×倒産36、陽性×倒産39。H06-E01/E05の代理候補、H10-E05損失の部分候補。決定は実行・アクセス率ではなく、同月陽性は事前流行ではない。H09-E02 陽性週合計×52消防本部搬送困難週合計 n=125（2020-05-11～2022-10-03）Blob fd630f76b8b5dc1b1cbe3605a7177caf1e4e6427、全国対部分集計のためHOLD。H02受診減少×慢性疾患悪化の公表6モデルは診療機会喪失・診断遅延の直接測定ではない。HBCR月次12行は診療機会の補助証拠。保証利用率5行、保証人不要8行、保証年度結合10行、地域部分15行、民間ゼロゼロ2行、保証年次16行、JFC21行、四半期16行を取得確認。H06制度設計・アクセス・実受給の同一対象連結、H09権利・資源配分、H10属性別便益損失の直接再照合は未完。旧24/84、厳密再照合18/84を維持、代理候補を正式昇格しない。NOT_AUTHORIZED。新規ファイルなし。変数CSV反映未完。

## 第110段階：正式84関係×変数管理正本の全数照合
記録日時JST：2026-12-18T14:22:18.750+09:00
入力：変数管理CSV Blob=b670f4b85b013645ca7076663b18b37de4edc3e0、正式仮説 Blob=596d86bab0f0a710526fa53f3b256392a53dbe82。138行22列、84辺。概念列の完全一致のみ（部分対応・複合転帰は自動展開しない）。URLありかつ COMPLETE/PARTIAL_ACQUISITION/LIMITED_PUBLISHED/EXISTING_NONCATALOG_BOUNDED/DERIVED_PROVISIONAL を取得候補と数える。URL実在・直接測定・共通粒度・実結合は未保証。HOLD・公表証拠のみは別扱い。両端候補=42、片端=34、両端なし=8。候補なし概念=予防行動；医療需要；受診控え；医療中断；感染不安；経済活動；労働時間；生活支援；経済的損失；支援アクセス；制度設計；資金・所得維持；学習機会；代替学習支援；予防協力；社会規範；社会的信頼；申告忌避；H01–09便益；H01–09損失；持続・回復。旧24/84および第105段階18/84は変更しない。

|関係ID|関係|始点候補ID|終点候補ID|候補充足|
|---|---|---|---|---|
|H01-E01|政策→予防行動|P01-2、P01-8、P01-10、P01-12、P01-18、P01-20、P01-22、P01-23|なし|ONE|
|H01-E02|予防行動→感染規模|なし|E00-1|ONE|
|H01-E03|感染規模→重症化|E00-1|E00-7|BOTH|
|H01-E04|ワクチン→感染規模|E00-13|E00-1|BOTH|
|H01-E05|ワクチン→重症化|E00-13|E00-7|BOTH|
|H01-E06|重症化→医療逼迫|E00-7|A01-1、DERIVED-BED-OCCUPANCY、A04-1|BOTH|
|H01-E07|重症化→死亡|E00-7|E00-8|BOTH|
|H01-E08|医療逼迫→死亡|A01-1、DERIVED-BED-OCCUPANCY、A04-1|E00-8|BOTH|
|H02-E01|感染規模→医療需要|E00-1|なし|ONE|
|H02-E02|医療需要→医療逼迫|なし|A01-1、DERIVED-BED-OCCUPANCY、A04-1|ONE|
|H02-E03|医療供給能力→医療逼迫|A04-3|A01-1、DERIVED-BED-OCCUPANCY、A04-1|BOTH|
|H02-E04|医療逼迫→診療機会喪失|A01-1、DERIVED-BED-OCCUPANCY、A04-1|A01-1、A02-14|BOTH|
|H02-E05|受診控え→診療機会喪失|なし|A01-1、A02-14|ONE|
|H02-E06|診療機会喪失→診断・治療遅延|A01-1、A02-14|A03-14|BOTH|
|H03-E01|行動制限→医療中断|P01-2、P01-8、P01-10、P01-12、P01-18|なし|ONE|
|H03-E02|行動制限→社会的孤立|P01-2、P01-8、P01-10、P01-12、P01-18|REQ-011|BOTH|
|H03-E03|経済困窮→社会的孤立|C05-8|REQ-011|BOTH|
|H03-E04|経済困窮→精神健康|C05-8|H02-3、H02-11|BOTH|
|H03-E05|医療中断→身体健康|なし|H01-1、H01-2、H01-8、H01-12、H04-1、H06-1、H06-2、H01-3|ONE|
|H03-E06|社会的孤立→精神健康|REQ-011|H02-3、H02-11|BOTH|
|H03-E07|社会的孤立→身体健康|REQ-011|H01-1、H01-2、H01-8、H01-12、H04-1、H06-1、H06-2、H01-3|BOTH|
|H03-E08|社会・医療支援→医療中断|REQ-013|なし|ONE|
|H03-E09|社会・医療支援→社会的孤立|REQ-013|REQ-011|BOTH|
|H04-E01|行動制限→消費需要|P01-2、P01-8、P01-10、P01-12、P01-18|REQ-015|BOTH|
|H04-E02|感染不安→消費需要|なし|REQ-015|ONE|
|H04-E03|消費需要→企業売上|REQ-015|C04-9|BOTH|
|H04-E04|企業売上→資金繰り|C04-9|REQ-017|BOTH|
|H04-E05|経済維持策→企業売上|C03-1|C04-9|BOTH|
|H04-E06|経済維持策→資金繰り|C03-1|REQ-017|BOTH|
|H04-E07|資金繰り→企業存続|REQ-017|C04-1、C04-4|BOTH|
|H05-E01|経済活動→雇用|なし|C02-2、C02-6、C02-15|ONE|
|H05-E02|経済活動→労働時間|なし|なし|NONE|
|H05-E03|労働時間→賃金|なし|REQ-021|ONE|
|H05-E04|雇用→世帯所得|C02-2、C02-6、C02-15|C05-4、C05-9|BOTH|
|H05-E05|賃金→世帯所得|REQ-021|C05-4、C05-9|BOTH|
|H05-E06|生活支援→世帯所得|なし|C05-4、C05-9|ONE|
|H05-E07|生活支援→生活困窮|なし|C05-8|ONE|
|H05-E08|世帯所得→生活困窮|C05-4、C05-9|C05-8|BOTH|
|H06-E01|経済的損失→支援アクセス|なし|なし|NONE|
|H06-E02|経済的損失→生活・企業転帰|なし|C05-8、C04-1、C04-4、C02-2、C02-15|ONE|
|H06-E03|制度設計→支援アクセス|なし|なし|NONE|
|H06-E04|支援アクセス→実受給|なし|C03-1|ONE|
|H06-E05|実受給→資金・所得維持|C03-1|なし|ONE|
|H06-E06|資金・所得維持→生活・企業転帰|なし|C05-8、C04-1、C04-4、C02-2、C02-15|ONE|
|H07-E01|実休校→学習機会|C01-9|なし|ONE|
|H07-E02|実休校→生活・交流環境|C01-9|H03-7、C07-9|BOTH|
|H07-E03|代替学習支援→学習機会|なし|なし|NONE|
|H07-E04|家庭資源→学習機会|C05-4|なし|ONE|
|H07-E05|家庭資源→生活・交流環境|C05-4|H03-7、C07-9|BOTH|
|H07-E06|学習機会→学力・教育機会|なし|C01-1、C01-12、C01-16|ONE|
|H07-E07|生活・交流環境→児童健康・発達|H03-7、C07-9|H03-16|BOTH|
|H07-E08|生活・交流環境→学力・教育機会|H03-7、C07-9|C01-1、C01-12、C01-16|BOTH|
|H08-E01|感染不安→予防協力|なし|なし|NONE|
|H08-E02|感染不安→差別・排除|なし|B02-9|ONE|
|H08-E03|社会規範→予防協力|なし|なし|NONE|
|H08-E04|社会規範→差別・排除|なし|B02-9|ONE|
|H08-E05|社会的信頼→予防協力|なし|なし|NONE|
|H08-E06|社会的信頼→社会的孤立|なし|REQ-011|ONE|
|H08-E07|予防協力→健康・権利|なし|A02-14、H01-1、H02-3、H02-11、B02-9、B02-6|ONE|
|H08-E08|差別・排除→申告忌避|B02-9|なし|ONE|
|H08-E09|差別・排除→社会的孤立|B02-9|REQ-011|BOTH|
|H08-E10|差別・排除→健康・権利|B02-9|A02-14、H01-1、H02-3、H02-11、B02-9、B02-6|BOTH|
|H08-E11|申告忌避→健康・権利|なし|A02-14、H01-1、H02-3、H02-11、B02-9、B02-6|ONE|
|H08-E12|社会的孤立→健康・権利|REQ-011|A02-14、H01-1、H02-3、H02-11、B02-9、B02-6|BOTH|
|H09-E01|感染状況→面会・隔離制限|E00-1|P01-18、B02-1、B02-11|BOTH|
|H09-E02|感染状況→医療逼迫|E00-1|A01-1、DERIVED-BED-OCCUPANCY、A04-1|BOTH|
|H09-E03|面会・隔離制限→交流・参加機会|P01-18、B02-1、B02-11|C07-9|BOTH|
|H09-E04|例外・支援措置→交流・参加機会|P01-23、B02-4、B01-11|C07-9|BOTH|
|H09-E05|例外・支援措置→自己決定・権利|P01-23、B02-4、B01-11|B02-6|BOTH|
|H09-E06|例外・支援措置→医療者安全・健康|P01-23、B02-4、B01-11|B01-7|BOTH|
|H09-E07|交流・参加機会→自己決定・権利|C07-9|B02-6|BOTH|
|H09-E08|医療逼迫→資源配分|A01-1、DERIVED-BED-OCCUPANCY、A04-1|B03-1、B03-10|BOTH|
|H09-E09|資源配分→自己決定・権利|B03-1、B03-10|B02-6|BOTH|
|H09-E10|医療逼迫→医療者安全・健康|A01-1、DERIVED-BED-OCCUPANCY、A04-1|B01-7|BOTH|
|H10-E01|事前流行→政策選択|E00-1、E00-7|P01-2、P01-8、P01-10、P01-12、P01-18、P01-20、P01-22|BOTH|
|H10-E02|事前流行→H01–09便益|E00-1、E00-7|なし|ONE|
|H10-E03|事前流行→H01–09損失|E00-1、E00-7|なし|ONE|
|H10-E04|政策選択→H01–09便益|P01-2、P01-8、P01-10、P01-12、P01-18、P01-20、P01-22|なし|ONE|
|H10-E05|政策選択→H01–09損失|P01-2、P01-8、P01-10、P01-12、P01-18、P01-20、P01-22|なし|ONE|
|H10-E06|支援・例外→H01–09便益|P01-23、C03-1、B02-4|なし|ONE|
|H10-E07|支援・例外→H01–09損失|P01-23、C03-1、B02-4|なし|ONE|
|H10-E08|集団属性→H01–09便益|A05-1、A05-2、X01-1、X01-3、X01-4、X01-5、X01-12|なし|ONE|
|H10-E09|集団属性→H01–09損失|A05-1、A05-2、X01-1、X01-3、X01-4、X01-5、X01-12|なし|ONE|
|H10-E10|H01–09損失→持続・回復|なし|なし|NONE|

候補なしは未取得確定ではなく台帳上の不足。第105～109段階の成果未反映・複合転帰・代理指標を手動確認する。分析許可NOT_AUTHORIZED。新規ファイルなし。

## 第112段階：H05実労働時間の年次補完
記録日時JST：2026-12-18T14:24:11.817+09:00
- REQ-019：厚生労働省令和7年版労働経済白書第1-(3)-1図から2017～2024年の所定内・所定外時間を転記し合計を算出。8年、調査産業計・就業形態計・性別計・5人以上。原典 https://www.mhlw.go.jp/wp/hakusyo/roudou/25/dl/25-1-1-3_01.pdf#page=2。
- data/analysis_ready/H05_ANNUAL_WORKING_HOURS_2017_2024_20261218.csv Blob=880b2859990b277d4f78f5da0b700e836cda47ce 保存読み戻し一致。白書の指数・前年比による遡及算定系列であり月次原表とは区別。休業時間REQ-020は未取得。正式採用・分析許可なし。月次結合未実施。

## 第113段階：H05年次実数値結合
記録日時JST：2026-12-18T14:24:49.244+09:00
- H05-E02 GDP成長率（経済活動の代理）×総実労働時間、H05-E03 総実労働時間×実質賃金指数：各2017～2023年7組。年キー重複なし、共通年のみ。2024年は既存経済CSVにないため除外。
- 入力Blob 880b2859990b277d4f78f5da0b700e836cda47ce, e3b9ddaf567d52aabd2bacd9270efd9255348c18。成果 data/analysis_ready/H05_ANNUAL_HOURS_ECONOMY_WAGE_CANDIDATE_20261218.csv Blob=9f5b3649559b1716e0275bf4b736665db76a0e5a、読み戻し一致。
- 年次暫定結合。原典再検証、月次原表、休業時間、変数管理正本反映は未完了。GDP水準とは区別し、正式関係確認率は据え置き。NOT_AUTHORIZED。

### 第117段階（2026-12-18T14:27:19.005+09:00）
Git tree SHA 94b82721fcd7d18462f8e4268c396524416872c9 を用いて保存原本を検索成功。data/metadata/C02_ABSENCE_WAGES_HOURS_ORIGINALS_20261206.json は労働時間・賃金指数であり実数ではない旨を明記。data/analysis_ready/H05_ANNUAL_WORKING_HOURS_2017_2024_20261218.csv は8年の所定内・所定外と合算値を収録。月次実数原表 https://www.e-stat.go.jp/dbview?sid=0003140393 は今回も閲覧不能。指数から実数への代用・年次値の月次複製は禁止。新規月次数値0、取得状態・分析許可変更なし。次は実数Excel原本の取得、または他の不足変数を並行処理。

## 第125段階：特例貸付記録の保存復旧

記録日時JST：2026-12-18T14:38:37.645+09:00。第124段階の書込引数エラーを修正。変数管理正本 REQ-023・REQ-031 の2行に表4の再計算値と分母制約を記録、完全読み戻し一致。Commit 99a163988600cf7715acf2a5ef1234c4be411d59。新規データ取得・正式関係昇格なし。原典独立照合未実施。次は未充足の正式変数の実数値取得を優先し、同じ貸付集計の再計算を繰り返さない。


### 第130段階 H07既存入力監査 (2026-12-18T14:44:58.915+09:00)
個別CSV6件全428行取得：H03-1 312、H03-7 28、H03-16 6、C01-1 8、C01-9 50、C01-16 24。C01-1台帳24との差16は統一CSV照合待ち。H03-7は成人歩数で児童運動時間ではない。H03-16は神戸市出生コホートで学校年度結合不可。C01-16は家庭資源×学力の補助証拠。H07-E05/E07/E08同一標本クロス集計未確認。新規数値取得・正式辺昇格なし、NOT_AUTHORIZED。


### 第131段階 H07-E08公表クロス集計 (2026-12-18T14:49:42.879+09:00)
data/analysis_ready/H07_LIFESTYLE_ACHIEVEMENT_PUBLISHED_20261218.csv：52値、2021朝食・就寝時刻各16、2023朝食20。回答区分1=している、2=どちらかといえばしている、3=あまりしていない、4=全くしていない。原典URLは各行。公表平均正答率で個票・群別人数未取得、因果推定不可。2020調査中止。正式関係昇格なし、NOT_AUTHORIZED。Blob 2c503130189cbeb8be62120fa4a4a15bf6f39d32、読み戻し一致 true。


### 第132段階 (2026-12-18T14:50:35.792+09:00)
既存 data/analysis_ready/H07_LIFESTYLE_ACHIEVEMENT_PUBLISHED_20261218.csv に2024朝食・就寝各16、2023就寝20を追記、計104行、Blob 8541ae22aa35622701492a9213e95dcc5db79f52。2023回答人数（区分1～4）：小学校朝食830907/100979/45664/14751、就寝378353/425914/156567/31292、中学校朝食728285/116085/54136/26879、就寝321925/400858/163395/38640。原典 https://www.nier.go.jp/23chousakekkahoukoku/report/data/23qn_04_k.pdf#page=2 および #page=5。回答人数は教科別有効標本数とは未照合、重み付け禁止。2021既存値の独立再照合未実施。年度間難易度差あり。2019・2022未取得、NOT_AUTHORIZED、正式昇格なし。


### 第133段階 (2026-12-18T14:52:09.349+09:00)
data/analysis_ready/H07_LIFESTYLE_ACHIEVEMENT_PUBLISHED_20261218.csv に2019年度朝食・就寝各20値追加、計144行、キー重複0、Blob 4ae82bdfc2579288e390622c5fd33affa4fa0dd5。原典 https://www.nier.go.jp/19chousakekkahoukoku/report/data/19qn_05.pdf#page=18 。回答人数区分1～4：小学校朝食902176/89956/37936/10550、就寝405117/442056/161113/32295（同PDF page=2）；中学校朝食804498/105025/48361/19479、就寝329766/432856/173839/40640（page=5）。教科別有効標本数とは未照合。2020年度調査中止 https://www.nier.go.jp/20chousa/20chousa.html 。2022未取得、年度間難易度差・交絡あり、H07-E08補助証拠、NOT_AUTHORIZED、正式昇格なし。


### 第134段階 (2026-12-18T15:02:02.998+09:00)
農林水産省食育白書から生活習慣公表割合18値を補助証拠として記録。年度順2019/2022/2023、単位%：朝食欠食小4.6/5.6/6.1、中6.9/8.1/8.7；就寝不規則小18.6/18.5/19.0、中22.0/20.0/21.8；起床不規則小8.4/9.6/9.4、中7.1/7.7/8.3。回答「あまりしていない」「全くしていない」の合計。出典 https://www.maff.go.jp/j/syokuiku/wpaper/r1/r1_h/book/part2/chap1/b2_c1_1_01.html ; https://www.maff.go.jp/j/syokuiku/wpaper/r4/r4_h/book/part2/chap1/b2_c1_1_01.html ; https://www.maff.go.jp/j/syokuiku/r5/r5_h/book/part2/chap1/b2_c1_1_01.html 。2022年度の正答率クロス集計は未取得、既存144行に混入させない。NOT_AUTHORIZED、正式昇格なし。


### 第135段階 (2026-12-18T15:14:09.667+09:00)
2022年度国立教育政策研究所原典 https://www.nier.go.jp/22chousakekkahoukoku/report/data/22qn_04.pdf#page=2 小学校質問紙回答人数を確認。選択肢1/2/3/4/その他/無回答：朝食831161/93260/40551/14226/359/241、就寝398750/399230/147467/33661/435/255。両方合計979798。目次 https://www.nier.go.jp/22chousakekkahoukoku/report/data/22qn_01.pdf#page=5 では両質問のクロス分析掲載ページ欄空白。正答率は未取得であり、非公表と断定しない。2022年度は欠測維持、既存正答率144行に混入させない。正式昇格なし、NOT_AUTHORIZED。前段階の割合とは別の原典人数として記録。


## 第137段階：H07-E05/E07追加原典候補確認
記録日時JST：2026-12-18T15:26:57.772+09:00
- H07-E05：こども家庭庁「令和3年 子供の生活状況調査」 https://www.cfa.go.jp/resources/research/childrens-living-conditions-r3 、政府統計 https://www.e-stat.go.jp/surveyplan/p00100117002 、説明資料 https://www.cfa.go.jp/assets/contents/node/basic_page/field_ref_resources/43b0d0fd-f60b-4663-9304-e015fc165f5a/589d0de3/20260309_councils_shingikai_hinkon_hitorioya_43b0d0fd_01.pdf#page=10 。中学2年生と保護者対象、低収入群で毎日の朝食・長期休暇中の昼食割合が低いとの公表記述確認。群別数値・分母未取得。
- H07-E07：内閣府経済社会総合研究所「社会生活基本調査から見た子供の欠食・孤食と主観的健康」 https://www.esri.cao.go.jp/jp/esri/esr/esr_report/esr_043/esr_043_i.pdf 。関連原著候補、係数・対象年・標本未確認。
- 補助指標：農林水産省食育白書 https://www.maff.go.jp/j/syokuiku/wpaper/attach/pdf/r3_wpaper-16.pdf#page=2 。2021年度小6/中3の不規則起床9.5/7.2%、不規則就寝18.8/20.1%、朝食欠食5.1/7.1%。所得・健康との同一標本結合ではないため正式関係に算入しない。
- 新規数値結合0、正式状態変更なし、NOT_AUTHORIZED。次は群別クロス表と原著結果表の取得。第136段階のC01-1記録コミット7f417535a618bc019bb0a14cb86bfd7d994990e6を参照。


## 第138段階：H07-E05/E07公表値抽出
記録日時JST：2026-12-18T15:33:09.671+09:00
- H07-E05：data/analysis_ready/H07_INCOME_BREAKFAST_CROSSTAB_20261218.csv 15群、標本数と毎日朝食割合30数値。Blob fd95a28ff573bdae9ef16e17205e8452188d936a。保存照合 true。全国・神戸・神奈川を別集計として保持。神戸は報告年度ラベルで調査年未確定。原典は各行URL、全国値は神戸資料転載。高低差は全国15.3、神戸小15.5、中18.7、神奈川小7.9、中11.7ポイント。個票なし、因果・政策効果未確認。
- H07-E07： https://www.esri.cao.go.jp/jp/esri/esr/esr_report/esr_043/esr_043_i.pdf 本文確認。2021年個票分析途中の報告、欠食と主観的健康の暫定関連、孤食は必ずしも悪影響なし。係数・標本数未掲載、数値採用なし。
- 正式確認24/84維持、NOT_AUTHORIZED。全国原クロス表 https://www.e-stat.go.jp/stat-search/files?statInfId=000040209863 の取得は未完了。


## 第139段階：H07-E07公表回帰結果取得
記録日時JST：2026-12-18T15:34:25.296+09:00
- data/analysis_ready/H07_CHILD_HEALTH_PUBLISHED_OR_20261218.csv：13推定値、ORと95%CI計39数値。Blob 67ade38abd72e1d541ed5b8baca04a53dc39d78c、読み戻し一致 true。
- 原著3件：https://link.springer.com/article/10.1186/s12889-024-18712-6 Table 6本文8推定値（調査全体1535+1125=2660人、モデル有効N未確認）、https://pubmed.ncbi.nlm.nih.gov/35106288/ 抄録3推定値（全体959人）、https://www.nature.com/articles/s41598-024-67138-y 抄録2推定値（N未確認）。学校満足度は補助転帰。画面時間単位・調整変数は全文表確認待ち。異なる研究のORを合算しない。休校前後比較はH07-E07の直接生活習慣関連と区別する。
- 追加候補 https://pubmed.ncbi.nlm.nih.gov/37371175/ (4339人)、https://pubmed.ncbi.nlm.nih.gov/35190801/ (293人)、https://pubmed.ncbi.nlm.nih.gov/33792099/ (191人)。係数未抽出。
- 正式確認24/84維持、NOT_AUTHORIZED。個票なし、因果未確認。変数管理正本反映未実施。


## 第140段階：H07-E07原典再照合
記録日時JST：2026-12-18T15:35:54.161+09:00
- data/analysis_ready/H07_CHILD_HEALTH_PUBLISHED_OR_20261218.csv：既存8推定値24数値をKasai et al. 2024本文Resultsで照合、全一致。性別・学年の補助6推定値を追加、計19行。Blob 7e155b01a17b0c7eb2ddd67ee41461aa137ce31b、読み戻し一致 true。
- https://link.springer.com/article/10.1186/s12889-024-18712-6 Methods：22公立小学校、6–12歳、2020年5月1535人、2021年5–7月1125人、欠測除外後2660人。反復横断、性別・学年・時期・生活習慣達成群を同時投入。身体活動毎日60分以上、娯楽画面2時間以下、睡眠9–11時間。モデル別N未確認。本文DiscussionとResultsの単独基準の記述に不整合があるため結果表確認まで解釈保留。
- 追加候補37371175、33792099は書誌確認（DOI 10.3390/children10060943、10.1111/ped.14718）、35190801はアクセス制限。追加3論文の係数未取得。既存他論文5行も原典再照合未完了。正式24/84、NOT_AUTHORIZED維持。変数管理正本未更新。


## 第141段階：H07-E07公表回帰結果拡充
記録日時JST：2026-12-18T15:37:23.904+09:00
- https://www.nature.com/articles/s41598-024-67138-y 原著Results/Methods取得。既存2推定値6数値一致、新規7推定値追加（非有意2含む）。N=1795、2023年3月15–20日回顧横断調査、小6・中3・高3、年齢・性別・部活動・主観的対策評価・都道府県固定効果調整。WHO-5スクリーニングであり診断ではない。
- data/analysis_ready/H07_CHILD_HEALTH_PUBLISHED_OR_20261218.csv 計26行、Blob=bb5185b41b2388f1ba654aff79dbedfe01120979、読み戻し一致=true。変数管理正本3行への補助証拠追記を実施（取得状態維持）。Ueno原典直接取得は本文なし、3推定値未照合。Kasai前段階記録の独立再検証及び追加候補3論文は未完了。正式24/84、NOT_AUTHORIZED維持。


## 第142段階：Ueno原著表照合
記録日時JST：2026-12-18T15:40:37.804+09:00
- 原典 https://pmc.ncbi.nlm.nih.gov/articles/PMC8762980/ および https://reference-global.com/article/10.21307/sjcapp-2022-001?tab=figures-and-tables 。Table 3/5調整済みOR既存3件9数値一致、追加5件15数値（非有意1件含む）。性別・学年調整、横断、959人は調査全体。画面時間単位・モデル有効N未確認。行動問題と体重増加の逆方向回帰は独立証拠として二重計上しない。
- data/analysis_ready/H07_CHILD_HEALTH_PUBLISHED_OR_20261218.csv 31行、Blob=ed9ce4157b2b430f1f661f89d489621fcc253e29、読み戻し一致=true。追加候補3論文の抄録取得：Sawa/Hagihara 4339人パス分析 https://pubmed.ncbi.nlm.nih.gov/37371175/ 、Ishimoto 293人前中比較 https://pubmed.ncbi.nlm.nih.gov/35190801/ 、Saito 外来児童 https://pubmed.ncbi.nlm.nih.gov/33792099/ 。係数未取得、OR以外をOR列に混入しない。正式24/84、NOT_AUTHORIZED維持。変数正本の第141段階件数は履歴であり最新件数への追記は未実施。


## 第143段階：Sawa・Hagihara原著本文取得（H07-E07）
記録日時JST：2026-12-18T15:59:30.713+09:00
- 原典 https://www.mdpi.com/2227-9067/10/6/943 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10297420/ ; DOI 10.3390/children10060943。2022年2–3月富山県、完全回答1183/1460未就学児、3156/3747小学生。横断調査。
- 原著Results/Table 3のモデル適合度：未就学児 chi-square=11.896, df=9; 小学生 chi-square=4.423, df=2; 両群p>0.05。Table 1生活技能平均(SD)未就学児10.87(2.61)、小学生11.93(2.69)、PPH平均(SD)22.16(3.53)、21.43(3.88)。
- 睡眠・生活技能・食習慣→身体活動→PPHおよび直接経路を両群で報告。Figure 2/3の標準化beta数値は画像未取得のため未転記。OR用CSVに異種係数を混入させない。個票非公開、政策効果・因果未確定。正式分析許可NOT_AUTHORIZED、24/84は既存報告値を維持（再集計なし）。


## 第144段階：H07-E07 標準化パス係数取得
記録日時JST：2026-12-18T16:03:23.316+09:00
原著Figure 2/3画像を直接確認。https://mdpi-res.com/children/children-10-00943/article_deploy/html/images/children-10-00943-g002-550.jpg ; https://mdpi-res.com/children/children-10-00943/article_deploy/html/images/children-10-00943-g003-550.jpg
- 配列形式 [from,to,preschool_beta,elementary_beta]：[["sleep","activity",0.116,0.103],["skills","activity",0.143,0.122],["diet","activity",0.153,0.131],["sleep","PPH",0.06,0.112],["skills","PPH",0.202,0.17],["diet","PPH",0.078,0.073],["activity","PPH",0.07,0.159],["age","activity",null,-0.184],["age","PPH",null,-0.075],["sex","activity",null,-0.108],["sex","PPH",null,-0.073]]。非null 18件。未就学児sleep→PPH及びactivity→PPH p<0.05、diet→PPH p<0.01、他の上記未就学児経路p<0.001。小学生全11経路p<0.001。共分散矢印は除外。nullはゼロではない。
- 間接経路の丸め済み係数積（独自計算、原著推定値ではない）[from,preschool,elementary]：[["sleep",0.00812,0.016377],["skills",0.01001,0.019398],["diet",0.01071,0.020829]]。CI・間接効果検定は独自計算不能。横断研究、因果・政策効果未確定、群間差検定なし。OR CSVとは分離し既存引継ぎ正本に保存。NOT_AUTHORIZED。24/84既存報告値維持、再集計なし。


## 第145段階：H07全8関係の既存証拠再整理
記録日時JST：2026-12-18T16:04:36.418+09:00
- H07-E01：実休校→学習機会：休校・学習時間の別集計、直接結合未確認
- H07-E02：実休校→生活・交流環境：休校と生活習慣の別集計、直接結合未確認
- H07-E03：代替学習支援→学習機会：提供者調査のみ、児童単位利用・学習時間未結合
- H07-E04：家庭資源→学習機会：公表クロス48行（第108段階）
- H07-E05：家庭資源→生活・交流環境：所得×朝食15群（第138段階）
- H07-E06：学習機会→学力・教育機会：公表学習時間別得点（第129段階）
- H07-E07：生活・交流環境→児童健康・発達：OR31行・標準化係数18件（第139–144段階、補助属性含む）
- H07-E08：生活・交流環境→学力・教育機会：公表生活習慣別得点144行（第131–136段階）
公表数値関連の記録あり5/8、直接結合未確認3/8（今回の履歴ベースの暫定整理で正式充足率ではない）。原典独立再照合・正式採用・分析許可なし。変数正本3行更新、読み戻し=true。正式24/84既存値維持。次はE01–03の同一対象証拠を優先。


## 第146段階：H07-E01～E03 公表回帰係数補完
記録日時JST：2026-12-18T16:11:18.461+09:00
Nishihata & Kobayashi (2022), RIETI DP 22-E-107 https://www.rieti.go.jp/jp/publications/dp/22e107.pdf （査読版2024 DOI https://doi.org/10.1016/j.jjie.2023.101304、係数はDP版のみ照合）。2021年3月保護者回顧調査4000世帯、分析2758、2020年1月→5月の日平均時間変化。以下は公表係数・頑健SE・公表BH q・N。q=0.000は丸め表示。Table 3 PDF25頁、Table 5 PDF27頁、Table 9 PDF31頁、Table 10 PDF32頁。Table 10のNはTable 9と同じと仮定せず未確認のため空欄。

|関係|表|説明変数|転帰|係数(h)|SE|q|N|
|---|---|---|---|---:|---:|---:|---:|
|E01|Table 5|closure_1_2_months|total_learning|-0.754|0.125|0.000|2758|
|E01|Table 5|closure_2plus_months|total_learning|-1.709|0.14|0.000|2758|
|E01|Table 3|closure_2plus_months|outside_school_learning|0.43|0.07|0.000|2758|
|E02|Table 5|closure_1_2_months|screen_time|0.456|0.104|0.000|2758|
|E02|Table 5|closure_2plus_months|screen_time|0.999|0.112|0.000|2758|
|E03|Table 9|live_online_all|total_learning|0.269|0.145|0.198|2758|
|E03|Table 9|live_online_elementary|total_learning|-0.043|0.267|0.980|1599|
|E03|Table 9|live_online_junior|total_learning|1.083|0.258|0.000|647|
|E03|Table 9|live_online_high|total_learning|0.008|0.234|0.980|512|
|E03|Table 10|live_online_x_middle_achievement_junior|total_learning|2.204|0.835|0.124|未確認|
|E03|Table 10|live_online_x_high_achievement_junior|total_learning|1.822|0.817|0.230|未確認|
休校比較基準は休校なし。Table 5都道府県固定効果あり。スクリーン時間は生活環境の一側面で交流の直接測定ではない。Table 10は交互作用係数で単純効果ではなく、q>0.1。Ikeda & Yamaguchi (2021) https://doi.org/10.1007/s42973-021-00079-7 は特定サービス利用ログの補助証拠、総学習時間とは区別。個票未取得、独自結合なし、正式24/84維持、NOT_AUTHORIZED。新規台帳なし。


## 第147段階：H07変数正本反映・充足判定
記録日時JST：2026-12-18T16:12:47.960+09:00
変数管理CSV C01-9/REQ-034/REQ-036/REQ-037の備考と記録日時を更新、取得状態不変。commit 1487d1148c40d2f8c6a79196132505ceef7b86af、blob 776fdc93ef618b0ee5a656a07bda198f6380edc8、読み戻し完全一致。REQ-035/038は直接測定なしのため更新対象外。
H07-E01～08は履歴上公表数値関連の記録8/8。ただしE01～03は公表回帰係数、E04～06/E08は公表集計、E07は公表推定・代理指標等であり、独自分析用個票・共通観測の充足を意味しない。第146段階原典独立再照合なし。正式24/84は既存報告値で再集計なし、追加正式昇格0、NOT_AUTHORIZED維持。H07の証拠収集と正式分析可能性を分離。次は他仮説の未充足関係を既存証拠から優先照合する。新規台帳なし。


## 第148段階：H08既存証拠・不足変数照合
記録日時JST：2026-12-18T16:15:25.998+09:00
H08_NORMS_PREVENTIVE_BEHAVIOR_PUBLISHED_20261218.csv（blob 517655eb43953acf894cd7cb930c0932064f3595）全6行取得。H08-E03社会規範→予防協力に直接対応する命令的・記述的規範の係数3件（0.343,-0.074,0.256）。その他3件は関連説明変数であり同一関係として加算しない。定義状態はabstract_verified 4、interaction_order_pending 1、HOLD_JA_EN_LABEL_CONFLICT 1。原著独立再照合なし。REQ-039/044既存記録あり、重複追記せず。REQ-040～043/045は公表証拠のみ、REQ-046/047はDIRECT_MEASUREMENT_GAP。B02-9差別と感染不安・抑うつは別母集団のため結合不可との既存判定を維持。次はH08-E08差別→申告忌避、E11申告忌避→健康・権利の直接測定を優先。正式昇格0、分析許可なし、新規台帳なし。


## 第149段階：感染情報秘匿意識・接触者申告協力意識
記録日時JST：2026-12-18T16:17:48.356+09:00
data/analysis_ready/H08_DISCLOSURE_RELUCTANCE_PUBLISHED_20261218.csv（blob f444920be4e2238f79bccb611afdd98689b14d29）6公表値。PMID33631655 Figure 4、4127人、2020-05-12～13、65.6/43.8/41.3/41.2/25.5%。回避意識は抄録41.3と図41.2の差異あり、図採用。PMID35870319、2844人、接触者申告協力拒否意識27.6%、理由は迷惑・非難懸念。PMID41345247、医療従事者23人（感染9、濃厚接触14）の定性研究で差別懸念と開示忌避を確認。H08-E08関連証拠、REQ-046実経験率ではなく意向、REQ-047理由の定性証拠。E11健康転帰との直接結合なし。個票・同一人クロス集計なし、正式昇格なし、NOT_AUTHORIZED。原典URLはCSV及び https://pubmed.ncbi.nlm.nih.gov/41345247/ 。


## 第150段階：差別・排除と精神健康
記録日時JST：2026-12-18T16:19:21.605+09:00
data/analysis_ready/H08_DISCRIMINATION_HEALTH_PUBLISHED_20261218.csv 14行（公表推定値10、分割表4セルうち2セル差引算）。原典PMID38735739、PMC10020069、PMID36176263、PMID38242539。H08-E10直接公表関連証拠、横断研究、因果未確定、職種別N未取得のためstudy_or_group_nは研究全体N。REQ-046/047既存正本備考更新、状態維持。前段階申告拒否理由詳細数値は未取得、PMID35870319本文読み出し不能、原典再照合保留。E08/E11未結合。正式昇格なし、NOT_AUTHORIZED。


## 第151段階：H08-E12健康転帰補完、E09/E11不足確認
記録日時JST：2026-12-18T16:26:09.573+09:00
- PMID39643745（https://pubmed.ncbi.nlm.nih.gov/39643745/）抄録確認。JACSIS 2020–2022、13612人、感染非入院9.3%、入院1.5%。社会的孤立と感染 OR 0.77 [0.66,0.90]、孤独感と入院 OR 2.21 [1.59,3.09]。孤立と孤独は別変数。モデル詳細・時間順序は本文未確認。
- https://www.jstage.jst.go.jp/article/jmaj/9/4/9_815/_article/-char/en DOI 10.31662/jmaj.2026-0129 抄録確認。JACSIS 2024、25014人、孤立59.3%、主観的健康不良 AOR 1.54 [1.32,1.81]、高身体症状負担 AOR 1.23 [1.09,1.38]。大部分の慢性疾患で有病率上昇との関連なし。急性期外の補助証拠、横断研究。
- E09候補 https://pmc.ncbi.nlm.nih.gov/articles/PMC9329772/ は社会関係資本とスティグマ意識の関連であり、差別実経験→孤立の直接測定ではない。E11直接数値未取得。https://pmc.ncbi.nlm.nih.gov/articles/PMC12779988/ は開示忌避の定性証拠で健康転帰との直接定量結合なし。
- 新規公表推定値4件を既存引継ぎ正本に記録。独自結合なし、正式昇格なし、NOT_AUTHORIZED。新規台帳なし。


## 第152段階：取得元管理・正式関係再集計の優先化
記録日時JST：2026-12-18T16:30:15.833+09:00
変数管理正本138行22列全数確認。ソースURL85/138、CSV URL83/138。既存履歴から関連資料URL7行（REQ-032,REQ-034,REQ-035,REQ-036,REQ-037,REQ-046,REQ-047）をソース欄へ移記、92/138、残46。直接取得元確定とは区別し取得状態不変。今後は個別統計表ID、原本ダウンロードURL、表・ページ、期間、粒度、直接/代理、アクセス条件を既存正本で管理し、取得元未確定の探索を集中実施する。第105段階18関係の数値ペア記録及び変数備考21関係の数値対記録を確認（重複あり、独立再検証未完）。正式84関係の再判定・分析可能数確定は未完、24/84は旧値、正式分析許可なし。新規台帳なし。


## 第153段階：既存取得元の再利用
記録日時JST：2026-12-18T21:21:08.756+09:00
変数管理正本の既存行C02-15/C02-6/X01-19からREQ-062/063/066へ関連取得元3件転記。ソースURL93→96/138、未登録42。CSV URL83/138不変。業種・雇用形態は分類属性、CPI定義及び原典独立再照合未完。取得状態・正式84関係・分析許可変更なし。変数正本読み戻し完全一致。新規台帳なし。


## 第154段階：不足変数取得元特定
記録日時JST：2026-12-18T21:23:09.282+09:00
JPSRE v20及び追加原典検索でREQ-065/064/058/006の関連取得元を既存正本へ登録。URL登録96→100/138、未登録38。CSV URL83/138不変。GDP実額、児童相談対応、休廃業・解散、救急出動（要請とは異なる）を区別。直接CSV・全期間・実数値未取得。正式84関係・分析許可変更なし。新規台帳なし。正本読み戻し完全一致。


## 第155段階：経済支援関連取得元特定
記録日時JST：2026-12-18T21:23:49.143+09:00
REQ-026～031、049～052の10行に関連取得元登録。URL登録100→110/138、未登録28。CSV URL83/138不変。適格者分母・手続時間・書類数・制度詳細未照合、直接測定値への昇格なし。正式84関係・分析許可変更なし。新規台帳なし。正本読み戻し完全一致。


## 第156段階：医療アクセス関連取得元特定
記録日時JST：2026-12-18T21:24:41.282+09:00
REQ-005/007/008/009/057/059/060/061の8行に取得元登録。REQ-010中断期間は未特定。URL登録110→118/138、未登録20。CSV URL83/138不変。胃がん診断治療間隔、医療者累積感染・抗体陽性を区別して公表値記録。既存関連資料を直接指標へ昇格せず。正式84関係・分析許可変更なし。新規台帳なし。正本読み戻し完全一致。


## 第157段階：感染予防行動・社会心理関連取得元
記録日時JST：2026-12-18T21:25:51.815+09:00
既存JACSIS行動8行・規範回帰6行を再取得。REQ-001/004/040/045の4行に関連取得元登録。URL118→122/138、未登録16。CSV URL83/138不変。REQ-003/012/041/042/043は未特定のまま。直接指標への昇格なし、正式84関係・分析許可変更なし。新規台帳なし。正本読み戻し完全一致。


## 第158段階：残存変数追加原典調査
記録日時JST：2026-12-18T21:26:54.642+09:00
REQ-003/024/055の3行に取得元登録。URL122→125/138、未登録13。CSV URL83/138不変。マスク場所別月次資料、法人企業集計売上、不正アクセス原因漏えい報告を区別。後二者は関連のみ。正式84関係・分析許可変更なし。新規台帳なし。正本読み戻し完全一致。


## 第159段階：社会的信頼関連取得元
記録日時JST：2026-12-18T21:27:41.721+09:00
REQ-041/042/043にVIC、NIRA Q15図8、JACSIS、原著表5等を登録。URL125→128/138、未登録10。CSV URL83/138不変。政府・医療機関は同一調査資料あり、対人信頼を含む3変数共通個票未確認。正式84関係・分析許可変更なし。新規台帳なし。


## 第160段階：経済・情報倫理関連取得元
記録日時JST：2026-12-18T21:28:35.205+09:00
REQ-016/025/033/053/054に5件登録。URL128→133/138、未登録5。CSV URL83/138不変。生産活動、所得公表集計、情報公開方針は直接指標と区別。REQ-020/056未特定。JPSRE新規検索未実施、公式サイト・既存台帳照合。正式84関係・分析許可変更なし。新規台帳なし。


## 第161段階：残存5項目取得元調査
記録日時JST：2026-12-18T21:29:20.683+09:00
REQ-012/020/056に3件登録。URL133→136/138、未登録REQ-010/048。CSV URL83/138不変。LSNS-6縦断資料を優先候補、休業時間直接値未確認、COVID関連プライバシー救済開始41件は認定件数ではない。REQ-048は既存転帰から派生するREUSEで独立総合指標を作らない。JPSRE新規検索未実施。正式84関係・分析許可変更なし。新規台帳なし。


## 第162段階：残存取得元と派生設計
記録日時JST：2026-12-18T21:30:08.592+09:00
REQ-010関連原典登録、REQ-009直接中断率公表研究追記、REQ-048はREUSE設計案（解除前4週・後4/8/12週、転帰別、再宣言等考慮）。URL136→137/138、残り1は派生変数。CSV URL83/138不変。患者単位中断継続日数未取得。正式84関係・分析許可変更なし。新規台帳なし。次は全138行適合性審査。


## 第163段階：全138項目取得元適合性一次審査
記録日時JST：2026-12-18T21:31:06.361+09:00
既存22列を保持し暫定判定・根拠・日時の3列追加。全138行、ID重複なし。判定 {"S2":106,"S3":5,"S1":26,"REUSE":1}。S2は既存CSV参照又は頁・統計表識別子ありの暫定候補、S3は直接DL形式URLあり（応答未検証）。S4/S5は今回原典・実データ再照合なしのため付与しない。旧取得状況・分析許可・正式84関係不変。次はS2/S3の原典照合、S1の直接取得先特定。新規台帳なし。


## 第164段階：S3保存CSV標本照合
記録日時JST：2026-12-18T21:33:11.956+09:00
S3全5項目、4 CSV各冒頭3行確認、REQ-062産業コード属性確認。C01-12原典ID000040366363追加（既存000040366333保持）。JPSRE v20保存原本検索初頁32件一致0、nextOffset32未走査。原典数値再照合未完了、S3維持、分析許可不変。次は原本検索継続・単位分類照合。新規台帳なし。


## 第165段階：JPSRE保存原本検索継続
記録日時JST：2026-12-18T21:35:27.977+09:00
offset32→344、312件走査、8取得記録・3固有原本（CPI、不登校000040366333、視力）。全読み戻しUNAVAILABLE。000032189776/000040366363未発見、検索未完了。次offset344。S3維持、単位・分類・原典数値未再照合、分析許可不変。新規台帳なし。


## 第166段階：既存原典QA再利用
記録日時JST：2026-12-18T21:37:35.219+09:00
MASTER_DATA_CATALOG 4項目11546行、既存品質PASS・分析未許可。C02意味監査、C01全国欠席期間別3行、H03原典セル記録確認。JPSRE CPI inspect ARCHIVE_EGRESS_DENIED。S3維持、原典定義・正誤表未確定。次はS2既存CSVの一括適合性評価を並行し、S3残課題を保持。新規台帳なし。


## 第167段階：S2全106項目既存台帳照合
記録日時JST：2026-12-18T21:38:45.535+09:00
{"counts":{"ID一致":68,"CSV未登録":27,"別CSV参照":11},"quality":{"PASS":64,"未検証":1,"HOLD":3},"total":371612}。行数はカタログ記載の延べ数（重複可能）。既存品質・許可・期間・粒度・証拠を変数管理正本に追記。S2維持、原典再検証なし。次は既存COMPLETE/PASSの定義・証拠優先照合、別CSV11件確認。新規台帳なし。


## 第168段階：COMPLETE/PASS統一CSV全行検査
記録日時JST：2026-12-18T21:40:21.658+09:00
11項目全行検査 {"P01-2":{"n":1096,"blank":0,"bad":0,"quality":["PASS"],"permission":["NOT_AUTHORIZED"],"sha":"dc4a5c3067c86467ec3403edb05cfdd76df4d31b"},"P01-8":{"n":1096,"blank":0,"bad":0,"quality":["PASS"],"permission":["NOT_AUTHORIZED"],"sha":"95312dea7925633364e6e015e60f6b13b81b00d6"},"P01-12":{"n":1096,"blank":0,"bad":0,"quality":["PASS"],"permission":["NOT_AUTHORIZED"],"sha":"edf10061a93e6e32f0305ade6f58516b840b142e"},"E00-1":{"n":1209,"blank":0,"bad":0,"quality":["HOLD（最新正式QA未照合）"],"permission":["NOT_AUTHORIZED"],"sha":"cae5702e9cb6d46b3cad9b01b9ee7582b3683da9"},"H01-1":{"n":96,"blank":0,"bad":0,"quality":["HOLD（限定原典QA対応済；限定正式採用済；分析未許可）"],"permission":["NOT_AUTHORIZED"],"sha":"b4984256f5236384d79e6d1255633631efeb782a"},"H01-8":{"n":352,"blank":0,"bad":0,"quality":["HOLD（限定原典QA対応済；限定正式採用済；分析未許可）"],"permission":["NOT_AUTHORIZED"],"sha":"f5cbe9d4c318007b5ef514c999f1478921729902"},"C04-1":{"n":8,"blank":0,"bad":0,"quality":["HOLD"],"permission":["NOT_AUTHORIZED"],"sha":"7a8181c849fc5e44befa2f30ae09e0eec54b5bc9"},"C04-4":{"n":30,"blank":1,"bad":0,"quality":["HOLD"],"permission":["NOT_AUTHORIZED"],"sha":"a5b78e8eea91c421d4fee5fdcafcfb85ec720abe"},"C02-2":{"n":24,"blank":0,"bad":0,"quality":["HOLD"],"permission":["NOT_AUTHORIZED"],"sha":"7b82ed6fc245f7132a5cb8163e435403df759373"},"C05-4":{"n":63,"blank":9,"bad":0,"quality":["HOLD"],"permission":["NOT_AUTHORIZED"],"sha":"e05453fbb34f9668d7f28eddc1ba846ab3aef32f"},"A05-1":{"n":392,"blank":0,"bad":0,"quality":["HOLD（最新正式QA未照合）","HOLD（候補値・原典未照合）"],"permission":["NOT_AUTHORIZED"],"sha":"ce2c335a801ebfeb14f85d36fa42bf6c932a74ac"}}。残るH06-1/2・A05-2は大容量のため次回。原典独立照合なし、S2・分析許可維持。新規台帳なし。


## 第169段階：大容量個別CSV分割検査
記録日時JST：2026-12-18T21:42:53.489+09:00
{"H06-1":{"n":19634,"blank":0,"bad":0,"annual":24,"weekly":19610,"sha":"7e629ea83db604ffad627d449b671f8fb5799de1"},"H06-2":{"n":19634,"blank":157,"bad":0,"annual":24,"weekly":19610,"sha":"c806841095130e048183c0c25767742b5c94fca2"},"A05-2":{"n":21736,"blank":0,"bad":0,"units":{"人":304,"千人":21432},"quality":{"HOLD（最新正式QA未照合）":304,"HOLD（行単位QA未確定）":21432},"sha":"4579240c428a81b84b739d1cc42a1e722afeb23b"}}。統一CSV・原典独立照合未実施、S2維持、分析許可不変。新規台帳なし。


## 第170段階：REQ系11項目既存CSV定義確認
記録日時JST：2026-12-18T21:45:02.564+09:00
{"002":"JACSIS 8行、外出自粛割合で実頻度ではない。人流候補も基準比・滞在指標","011":"年次5行、2023/24クロス各8行、対面頻度区分の直接候補、対象質問文未再照合","013":"4年次、悩みあり回答者の支援受給割合、全適格者利用率ではない","014":"4行、不安有無別受診減少・服薬困難の集計、連続尺度なし","015":"15月次、二人以上世帯実質消費前年比、金額水準ではない","017":"6四半期と28四半期、規模別資金繰りDI直接候補、重複期間あり","018":"25月次×2版、安定割合の補数、資金不足割合とは異なる。理由32行別母集団","019":"8年次、所定内外時間合計の派生、月平均の定義原典再確認待ち","021":"36月次、実質賃金指数候補、HOLD、原表単位・基準年未照合","039":"6行、規範等の標準化回帰係数、尺度実測値なし","044":"JACSIS8行の行動自粛割合及び回帰係数6行、包括遵守率なし"}。直接候補011/017/019/021、他7は測定差・対象限定。原典未再照合、S2維持、分析許可不変。次は正式84関係正本と対応変数の再評価。新規台帳なし。


## 第172段階：正式関係・変数対応の機械照合
記録日時：2026-12-18 22:03:09 JST
入力CSV Blob: 89881f07ff73eecb29d62188d482e6b5fb496438
仮説正本 Blob: 596d86bab0f0a710526fa53f3b256392a53dbe82
138変数の対応関係欄と概念欄の完全一致による索引。S3以上は取得元適合性の段階であり、直接測定・実数値結合・分析許可を意味しない。代理指標の個別判定は未実施。

集計：{"H01":{"n":8,"both":8,"s3both":0,"missing":0},"H02":{"n":6,"both":6,"s3both":0,"missing":0},"H03":{"n":9,"both":9,"s3both":0,"missing":0},"H04":{"n":7,"both":7,"s3both":0,"missing":0},"H05":{"n":8,"both":8,"s3both":0,"missing":0},"H06":{"n":6,"both":6,"s3both":0,"missing":0},"H07":{"n":8,"both":8,"s3both":0,"missing":0},"H08":{"n":12,"both":12,"s3both":0,"missing":0},"H09":{"n":10,"both":10,"s3both":0,"missing":0},"H10":{"n":10,"both":1,"s3both":0,"missing":9}}

| 仮説 | 関係 | 始点候補（取得元段階） | 終点候補（取得元段階） | S3以上の始点/終点件数 |
|---|---|---|---|---|
| H01 | ワクチン → 感染規模 | E00-13(S2) | E00-1(S2) | 0/0 |
| H01 | ワクチン → 重症化 | E00-13(S2) | E00-7(S2) | 0/0 |
| H01 | 予防行動 → 感染規模 | REQ-001(S2)、REQ-002(S2)、REQ-003(S2)、REQ-004(S2) | E00-1(S2) | 0/0 |
| H01 | 医療逼迫 → 死亡 | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | E00-8(S2) | 0/0 |
| H01 | 感染規模 → 重症化 | E00-1(S2) | E00-7(S2) | 0/0 |
| H01 | 政策 → 予防行動 | P01-2(S2)、P01-6(S2)、P01-7(S2)、P01-8(S2)、P01-10(S2)、P01-12(S2)、P01-18(S2)、P01-20(S2)、P01-22(S2)、P01-23(S2) | REQ-001(S2)、REQ-002(S2)、REQ-003(S2)、REQ-004(S2) | 0/0 |
| H01 | 重症化 → 医療逼迫 | E00-7(S2) | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | 0/0 |
| H01 | 重症化 → 死亡 | E00-7(S2) | E00-8(S2) | 0/0 |
| H02 | 医療供給能力 → 医療逼迫 | A04-3(S2)、A05-13(S2) | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | 0/0 |
| H02 | 医療逼迫 → 診療機会喪失 | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | A01-1(S2)、A02-14(S2) | 0/0 |
| H02 | 医療需要 → 医療逼迫 | REQ-005(S1)、REQ-006(S2) | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | 0/0 |
| H02 | 受診控え → 診療機会喪失 | REQ-007(S1)、REQ-008(S1) | A01-1(S2)、A02-14(S2) | 0/0 |
| H02 | 感染規模 → 医療需要 | E00-1(S2) | REQ-005(S1)、REQ-006(S2) | 0/0 |
| H02 | 診療機会喪失 → 診断・治療遅延 | A01-1(S2)、A02-14(S2) | A03-14(S2)、REQ-057(S1) | 0/0 |
| H03 | 医療中断 → 身体健康 | REQ-009(S1)、REQ-010(S1) | H01-1(S2)、H01-2(S2)、H01-8(S2)、H01-12(S2)、H04-1(S2)、H06-1(S2)、H06-2(S2)、H01-3(S2) | 0/0 |
| H03 | 社会・医療支援 → 医療中断 | REQ-013(S2) | REQ-009(S1)、REQ-010(S1) | 0/0 |
| H03 | 社会・医療支援 → 社会的孤立 | REQ-013(S2) | REQ-011(S2)、REQ-012(S1) | 0/0 |
| H03 | 社会的孤立 → 精神健康 | REQ-011(S2)、REQ-012(S1) | H02-3(S2)、H02-11(S2) | 0/0 |
| H03 | 社会的孤立 → 身体健康 | REQ-011(S2)、REQ-012(S1) | H01-1(S2)、H01-2(S2)、H01-8(S2)、H01-12(S2)、H04-1(S2)、H06-1(S2)、H06-2(S2)、H01-3(S2) | 0/0 |
| H03 | 経済困窮 → 社会的孤立 | C05-8(S2) | REQ-011(S2)、REQ-012(S1) | 0/0 |
| H03 | 経済困窮 → 精神健康 | C05-8(S2) | H02-3(S2)、H02-11(S2) | 0/0 |
| H03 | 行動制限 → 医療中断 | P01-2(S2)、P01-6(S2)、P01-7(S2)、P01-8(S2)、P01-10(S2)、P01-12(S2)、P01-18(S2) | REQ-009(S1)、REQ-010(S1) | 0/0 |
| H03 | 行動制限 → 社会的孤立 | P01-2(S2)、P01-6(S2)、P01-7(S2)、P01-8(S2)、P01-10(S2)、P01-12(S2)、P01-18(S2) | REQ-011(S2)、REQ-012(S1) | 0/0 |
| H04 | 企業売上 → 資金繰り | C04-9(S2) | REQ-017(S2)、REQ-018(S2) | 0/0 |
| H04 | 感染不安 → 消費需要 | REQ-014(S2) | REQ-015(S2)、REQ-016(S1) | 0/0 |
| H04 | 消費需要 → 企業売上 | REQ-015(S2)、REQ-016(S1) | C04-9(S2) | 0/0 |
| H04 | 経済維持策 → 企業売上 | C03-1(S2) | C04-9(S2) | 0/0 |
| H04 | 経済維持策 → 資金繰り | C03-1(S2) | REQ-017(S2)、REQ-018(S2) | 0/0 |
| H04 | 行動制限 → 消費需要 | P01-2(S2)、P01-6(S2)、P01-7(S2)、P01-8(S2)、P01-10(S2)、P01-12(S2)、P01-18(S2) | REQ-015(S2)、REQ-016(S1) | 0/0 |
| H04 | 資金繰り → 企業存続 | REQ-017(S2)、REQ-018(S2) | C04-1(S2)、C04-4(S2)、REQ-058(S1) | 0/0 |
| H05 | 世帯所得 → 生活困窮 | C05-4(S2)、C05-9(S2) | C05-8(S2) | 0/0 |
| H05 | 労働時間 → 賃金 | REQ-019(S2)、REQ-020(S1) | REQ-021(S2) | 0/0 |
| H05 | 生活支援 → 世帯所得 | REQ-022(S1)、REQ-023(S2) | C05-4(S2)、C05-9(S2) | 0/0 |
| H05 | 生活支援 → 生活困窮 | REQ-022(S1)、REQ-023(S2) | C05-8(S2) | 0/0 |
| H05 | 経済活動 → 労働時間 | REQ-065(S1) | REQ-019(S2)、REQ-020(S1) | 0/0 |
| H05 | 経済活動 → 雇用 | REQ-065(S1) | C02-2(S2)、C02-6(S2)、C02-15(S3) | 0/1 |
| H05 | 賃金 → 世帯所得 | REQ-021(S2) | C05-4(S2)、C05-9(S2) | 0/0 |
| H05 | 雇用 → 世帯所得 | C02-2(S2)、C02-6(S2)、C02-15(S3) | C05-4(S2)、C05-9(S2) | 1/0 |
| H06 | 制度設計 → 支援アクセス | REQ-026(S1)、REQ-027(S1)、REQ-028(S1)、REQ-029(S1) | REQ-030(S2)、REQ-031(S2) | 0/0 |
| H06 | 実受給 → 資金・所得維持 | C03-1(S2) | REQ-032(S2)、REQ-033(S2) | 0/0 |
| H06 | 支援アクセス → 実受給 | REQ-030(S2)、REQ-031(S2) | C03-1(S2) | 0/0 |
| H06 | 経済的損失 → 支援アクセス | REQ-024(S2)、REQ-025(S1) | REQ-030(S2)、REQ-031(S2) | 0/0 |
| H06 | 経済的損失 → 生活・企業転帰 | REQ-024(S2)、REQ-025(S1) | C05-8(S2)、C04-1(S2)、C04-4(S2)、C02-2(S2)、C02-15(S3) | 0/1 |
| H06 | 資金・所得維持 → 生活・企業転帰 | REQ-032(S2)、REQ-033(S2) | C05-8(S2)、C04-1(S2)、C04-4(S2)、C02-2(S2)、C02-15(S3) | 0/1 |
| H07 | 代替学習支援 → 学習機会 | REQ-034(S2)、REQ-035(S2) | REQ-036(S2)、REQ-037(S2)、REQ-038(S2) | 0/0 |
| H07 | 学習機会 → 学力・教育機会 | REQ-036(S2)、REQ-037(S2)、REQ-038(S2) | C01-1(S2)、C01-12(S3)、C01-16(S2) | 0/1 |
| H07 | 実休校 → 学習機会 | C01-9(S2) | REQ-036(S2)、REQ-037(S2)、REQ-038(S2) | 0/0 |
| H07 | 実休校 → 生活・交流環境 | C01-9(S2) | H03-7(S2)、C07-9(S2) | 0/0 |
| H07 | 家庭資源 → 学習機会 | C05-4(S2) | REQ-036(S2)、REQ-037(S2)、REQ-038(S2) | 0/0 |
| H07 | 家庭資源 → 生活・交流環境 | C05-4(S2) | H03-7(S2)、C07-9(S2) | 0/0 |
| H07 | 生活・交流環境 → 児童健康・発達 | H03-7(S2)、C07-9(S2) | H03-1(S3)、H03-16(S2)、REQ-064(S2) | 0/1 |
| H07 | 生活・交流環境 → 学力・教育機会 | H03-7(S2)、C07-9(S2) | C01-1(S2)、C01-12(S3)、C01-16(S2) | 0/1 |
| H08 | 予防協力 → 健康・権利 | REQ-044(S2)、REQ-045(S2) | A02-14(S2)、H01-1(S2)、H02-3(S2)、H02-11(S2)、B02-9(S2)、B02-6(S2)、B03-9(S2) | 0/0 |
| H08 | 差別・排除 → 健康・権利 | B02-9(S2) | A02-14(S2)、H01-1(S2)、H02-3(S2)、H02-11(S2)、B02-9(S2)、B02-6(S2)、B03-9(S2) | 0/0 |
| H08 | 差別・排除 → 申告忌避 | B02-9(S2) | REQ-046(S1)、REQ-047(S1) | 0/0 |
| H08 | 差別・排除 → 社会的孤立 | B02-9(S2) | REQ-011(S2)、REQ-012(S1) | 0/0 |
| H08 | 感染不安 → 予防協力 | REQ-014(S2) | REQ-044(S2)、REQ-045(S2) | 0/0 |
| H08 | 感染不安 → 差別・排除 | REQ-014(S2) | B02-9(S2) | 0/0 |
| H08 | 申告忌避 → 健康・権利 | REQ-046(S1)、REQ-047(S1) | A02-14(S2)、H01-1(S2)、H02-3(S2)、H02-11(S2)、B02-9(S2)、B02-6(S2)、B03-9(S2) | 0/0 |
| H08 | 社会的信頼 → 予防協力 | REQ-041(S1)、REQ-042(S2)、REQ-043(S2) | REQ-044(S2)、REQ-045(S2) | 0/0 |
| H08 | 社会的信頼 → 社会的孤立 | REQ-041(S1)、REQ-042(S2)、REQ-043(S2) | REQ-011(S2)、REQ-012(S1) | 0/0 |
| H08 | 社会的孤立 → 健康・権利 | REQ-011(S2)、REQ-012(S1) | A02-14(S2)、H01-1(S2)、H02-3(S2)、H02-11(S2)、B02-9(S2)、B02-6(S2)、B03-9(S2) | 0/0 |
| H08 | 社会規範 → 予防協力 | REQ-039(S2)、REQ-040(S2) | REQ-044(S2)、REQ-045(S2) | 0/0 |
| H08 | 社会規範 → 差別・排除 | REQ-039(S2)、REQ-040(S2) | B02-9(S2) | 0/0 |
| H09 | 交流・参加機会 → 自己決定・権利 | C07-9(S2)、REQ-059(S1) | B02-6(S2)、B03-9(S2)、REQ-060(S1) | 0/0 |
| H09 | 例外・支援措置 → 交流・参加機会 | P01-23(S2)、B02-4(S2)、B02-12(S2)、B01-11(S2) | C07-9(S2)、REQ-059(S1) | 0/0 |
| H09 | 例外・支援措置 → 医療者安全・健康 | P01-23(S2)、B02-4(S2)、B02-12(S2)、B01-11(S2) | B01-7(S2)、REQ-061(S1) | 0/0 |
| H09 | 例外・支援措置 → 自己決定・権利 | P01-23(S2)、B02-4(S2)、B02-12(S2)、B01-11(S2) | B02-6(S2)、B03-9(S2)、REQ-060(S1) | 0/0 |
| H09 | 医療逼迫 → 医療者安全・健康 | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | B01-7(S2)、REQ-061(S1) | 0/0 |
| H09 | 医療逼迫 → 資源配分 | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | B03-1(S2)、B03-10(S2) | 0/0 |
| H09 | 感染状況 → 医療逼迫 | E00-1(S2) | A01-1(S2)、DERIVED-BED-OCCUPANCY(S2)、A04-1(S2) | 0/0 |
| H09 | 感染状況 → 面会・隔離制限 | E00-1(S2) | P01-18(S2)、B02-1(S2)、B02-11(S2) | 0/0 |
| H09 | 資源配分 → 自己決定・権利 | B03-1(S2)、B03-10(S2) | B02-6(S2)、B03-9(S2)、REQ-060(S1) | 0/0 |
| H09 | 面会・隔離制限 → 交流・参加機会 | P01-18(S2)、B02-1(S2)、B02-11(S2) | C07-9(S2)、REQ-059(S1) | 0/0 |
| H10 | H01–09損失 → 持続・回復 | なし | REQ-048(REUSE) | 0/0 |
| H10 | 事前流行 → H01–09便益 | E00-1(S2)、E00-7(S2) | なし | 0/0 |
| H10 | 事前流行 → H01–09損失 | E00-1(S2)、E00-7(S2) | なし | 0/0 |
| H10 | 事前流行 → 政策選択 | E00-1(S2)、E00-7(S2) | P01-2(S2)、P01-6(S2)、P01-7(S2)、P01-8(S2)、P01-10(S2)、P01-12(S2)、P01-18(S2)、P01-20(S2)、P01-22(S2) | 0/0 |
| H10 | 支援・例外 → H01–09便益 | P01-23(S2)、C03-1(S2)、B02-4(S2)、B02-12(S2) | なし | 0/0 |
| H10 | 支援・例外 → H01–09損失 | P01-23(S2)、C03-1(S2)、B02-4(S2)、B02-12(S2) | なし | 0/0 |
| H10 | 政策選択 → H01–09便益 | P01-2(S2)、P01-6(S2)、P01-7(S2)、P01-8(S2)、P01-10(S2)、P01-12(S2)、P01-18(S2)、P01-20(S2)、P01-22(S2) | なし | 0/0 |
| H10 | 政策選択 → H01–09損失 | P01-2(S2)、P01-6(S2)、P01-7(S2)、P01-8(S2)、P01-10(S2)、P01-12(S2)、P01-18(S2)、P01-20(S2)、P01-22(S2) | なし | 0/0 |
| H10 | 集団属性 → H01–09便益 | A05-1(S2)、A05-2(S2)、X01-1(S2)、X01-3(S2)、X01-4(S2)、X01-5(S2)、X01-12(S2)、X01-13(S2)、REQ-062(S3)、REQ-063(S2) | なし | 1/0 |
| H10 | 集団属性 → H01–09損失 | A05-1(S2)、A05-2(S2)、X01-1(S2)、X01-3(S2)、X01-4(S2)、X01-5(S2)、X01-12(S2)、X01-13(S2)、REQ-062(S3)、REQ-063(S2) | なし | 1/0 |


## 第173段階：H10既存転帰展開（候補索引）
記録日時：2026-12-18 22:04:24 JST
入力CSV Blob：89881f07ff73eecb29d62188d482e6b5fb496438、仮説正本 Blob：596d86bab0f0a710526fa53f3b256392a53dbe82
仮説正本の倫理的転帰に対応する主要ノードを選択し、仮説・概念欄完全一致で候補IDを抽出。下位転帰の網羅性、直接・代理測定の区別は未確定。便益・損失は同一転帰の改善・悪化として両方に候補を割当て、効果方向を先験的に確定しない。総合得点なし。正式84関係の数は不変。
転帰候補群：[{"hyp":"H01","ns":["重症化","死亡","医療逼迫"],"ids":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1"]},{"hyp":"H02","ns":["医療逼迫","診療機会喪失","診断・治療遅延"],"ids":["A01-1","DERIVED-BED-OCCUPANCY","A02-14","A03-14","A04-1","REQ-057"]},{"hyp":"H03","ns":["身体健康","精神健康"],"ids":["H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3"]},{"hyp":"H04","ns":["消費需要","企業売上","企業存続"],"ids":["C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058"]},{"hyp":"H05","ns":["雇用","賃金","世帯所得","生活困窮"],"ids":["C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021"]},{"hyp":"H06","ns":["支援アクセス","実受給","生活・企業転帰"],"ids":["C05-8","C03-1","C04-1","C04-4","C02-2","C02-15","REQ-030","REQ-031"]},{"hyp":"H07","ns":["学力・教育機会","児童健康・発達"],"ids":["C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064"]},{"hyp":"H08","ns":["差別・排除","申告忌避","社会的孤立","健康・権利"],"ids":["A02-14","H01-1","H02-3","H02-11","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047"]},{"hyp":"H09","ns":["交流・参加機会","自己決定・権利","医療者安全・健康"],"ids":["C07-9","B02-6","B03-9","B01-7","REQ-059","REQ-060","REQ-061"]}]
重複除外候補数：52
H10全10関係の候補展開：[{"e":"H10：事前流行：政策選択","f":["E00-1","E00-7"],"t":["P01-2","P01-6","P01-7","P01-8","P01-10","P01-12","P01-18","P01-20","P01-22"]},{"e":"H10：政策選択：H01–09便益","f":["P01-2","P01-6","P01-7","P01-8","P01-10","P01-12","P01-18","P01-20","P01-22"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：政策選択：H01–09損失","f":["P01-2","P01-6","P01-7","P01-8","P01-10","P01-12","P01-18","P01-20","P01-22"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：支援・例外：H01–09便益","f":["P01-23","C03-1","B02-4","B02-12"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：支援・例外：H01–09損失","f":["P01-23","C03-1","B02-4","B02-12"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：事前流行：H01–09便益","f":["E00-1","E00-7"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：事前流行：H01–09損失","f":["E00-1","E00-7"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：集団属性：H01–09便益","f":["A05-1","A05-2","X01-1","X01-3","X01-4","X01-5","X01-12","X01-13","REQ-062","REQ-063"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：集団属性：H01–09損失","f":["A05-1","A05-2","X01-1","X01-3","X01-4","X01-5","X01-12","X01-13","REQ-062","REQ-063"],"t":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"]},{"e":"H10：H01–09損失：持続・回復","f":["E00-7","A01-1","DERIVED-BED-OCCUPANCY","E00-8","A04-1","A02-14","A03-14","REQ-057","H01-1","H01-2","H01-8","H01-12","H04-1","H06-1","H06-2","H02-3","H02-11","H01-3","C04-9","C04-1","C04-4","REQ-015","REQ-016","REQ-058","C05-8","C02-2","C02-6","C02-15","C05-4","C05-9","REQ-021","C03-1","REQ-030","REQ-031","C01-1","C01-12","C01-16","H03-1","H03-16","REQ-064","B02-9","B02-6","B03-9","REQ-011","REQ-012","REQ-046","REQ-047","C07-9","B01-7","REQ-059","REQ-060","REQ-061"],"t":["REQ-048"]}]
概念対応84/84（候補段階）。実データ結合・原典再照合・直接代理分類・分析許可変更なし。次工程は個別指標の定義と測定対象の照合。


## 第174段階：138変数測定適合性の暫定スクリーニング
記録日時：2026-12-18 22:07:41 JST
入力CSV Blob：89881f07ff73eecb29d62188d482e6b5fb496438
変数名・取得状況・第170段階の定義確認に基づく変数単位の保守的候補分類。直接候補は原典・全行確認済みを意味しない。限定・代理候補は概念の一部又は異なる測定対象を含むため関係別再判定が必要。直接値未確認は不存在を意味しない。H10は転帰別展開後に判定。調整・補助役割は測定分類と独立。S段階・分析許可変更なし。
集計：{"counts":{"限定・代理候補":23,"定義・取得要確認":7,"直接候補":55,"直接値未確認":52,"再利用設計":1},"roles":{"主要概念":125,"調整・下位・独立補助":13},"byHyp":{"H01":{"限定・代理候補":7,"定義・取得要確認":2,"直接候補":11,"直接値未確認":3},"H03":{"限定・代理候補":5,"定義・取得要確認":2,"直接候補":13,"直接値未確認":3},"H04":{"限定・代理候補":7,"定義・取得要確認":3,"直接候補":8,"直接値未確認":1},"H10":{"限定・代理候補":4,"定義・取得要確認":3,"直接候補":15,"直接値未確認":3,"再利用設計":1},"H09":{"直接候補":11,"限定・代理候補":6,"定義・取得要確認":2,"直接値未確認":6},"H02":{"限定・代理候補":5,"定義・取得要確認":1,"直接候補":2,"直接値未確認":5},"H08":{"直接候補":6,"限定・代理候補":5,"直接値未確認":8},"H05":{"直接候補":9,"限定・代理候補":1,"直接値未確認":4},"H06":{"直接候補":3,"限定・代理候補":3,"直接値未確認":14},"H07":{"直接候補":8,"定義・取得要確認":1,"直接値未確認":6}},"ecounts":{"代理含む両端候補":26,"少なくとも片端要確認":24,"両端直接候補":24},"gaps":["H03：行動制限：医療中断","H02：感染規模：医療需要","H02：医療需要：医療逼迫","H02：受診控え：診療機会喪失","H08：申告忌避：健康・権利","H05：生活支援：生活困窮","H06：経済的損失：生活・企業転帰","H06：資金・所得維持：生活・企業転帰","H03：医療中断：身体健康","H06：支援アクセス：実受給","H06：実受給：資金・所得維持","H05：経済活動：雇用","H05：生活支援：世帯所得","H07：家庭資源：学習機会","H07：実休校：学習機会","H07：学習機会：学力・教育機会","H08：差別・排除：申告忌避","H03：社会・医療支援：医療中断","H08：社会的信頼：社会的孤立","H05：経済活動：労働時間","H06：経済的損失：支援アクセス","H06：制度設計：支援アクセス","H07：代替学習支援：学習機会","H08：社会的信頼：予防協力"]}
全138変数分類：[{"id":"P01-2","type":"限定・代理候補","role":"主要概念","status":"COMPLETE","concept":"政策；行動制限；政策選択"},{"id":"P01-6","type":"定義・取得要確認","role":"主要概念","status":"HOLD_UNVERIFIED","concept":"政策；行動制限；政策選択"},{"id":"P01-7","type":"定義・取得要確認","role":"主要概念","status":"HOLD_UNVERIFIED","concept":"政策；行動制限；政策選択"},{"id":"P01-8","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"政策；行動制限；政策選択"},{"id":"P01-10","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"政策；行動制限；政策選択"},{"id":"P01-12","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"政策；行動制限；政策選択"},{"id":"P01-18","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"政策；行動制限；面会・隔離制限；政策選択"},{"id":"P01-20","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"政策；政策選択"},{"id":"P01-22","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"政策；政策選択"},{"id":"P01-23","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"政策；例外・支援措置；支援・例外"},{"id":"E00-1","type":"限定・代理候補","role":"主要概念","status":"COMPLETE","concept":"感染規模；感染状況；事前流行"},{"id":"E00-13","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"ワクチン"},{"id":"E00-7","type":"限定・代理候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"重症化；事前流行"},{"id":"A01-1","type":"限定・代理候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"医療逼迫；診療機会喪失"},{"id":"DERIVED-BED-OCCUPANCY","type":"限定・代理候補","role":"主要概念","status":"DERIVED_PROVISIONAL","concept":"医療逼迫"},{"id":"E00-8","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"死亡"},{"id":"A04-3","type":"限定・代理候補","role":"主要概念","status":"LIMITED_PUBLISHED","concept":"医療供給能力"},{"id":"A05-13","type":"定義・取得要確認","role":"主要概念","status":"HOLD_UNVERIFIED","concept":"医療供給能力"},{"id":"A02-14","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"診療機会喪失；健康・権利"},{"id":"A03-14","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"診断・治療遅延"},{"id":"C05-8","type":"直接候補","role":"主要概念","status":"LIMITED_PUBLISHED","concept":"経済困窮；生活困窮；生活・企業転帰"},{"id":"H01-1","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"身体健康；健康・権利"},{"id":"H01-2","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"身体健康"},{"id":"H01-8","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"身体健康"},{"id":"H01-12","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"身体健康"},{"id":"H04-1","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"身体健康"},{"id":"H06-1","type":"限定・代理候補","role":"主要概念","status":"COMPLETE","concept":"身体健康"},{"id":"H06-2","type":"限定・代理候補","role":"主要概念","status":"COMPLETE","concept":"身体健康"},{"id":"H02-3","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"精神健康；健康・権利"},{"id":"H02-11","type":"限定・代理候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"精神健康；健康・権利"},{"id":"C04-9","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"企業売上"},{"id":"C03-1","type":"限定・代理候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"経済維持策；実受給；支援・例外；公的実支出"},{"id":"C04-1","type":"限定・代理候補","role":"主要概念","status":"COMPLETE","concept":"企業存続；生活・企業転帰"},{"id":"C04-4","type":"限定・代理候補","role":"主要概念","status":"COMPLETE","concept":"企業存続；生活・企業転帰"},{"id":"X01-19","type":"直接候補","role":"調整・下位・独立補助","status":"PARTIAL_ACQUISITION","concept":"物価調整；経済活動（部分対応）"},{"id":"C02-2","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"雇用；生活・企業転帰"},{"id":"C02-6","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"雇用"},{"id":"C02-15","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"雇用；生活・企業転帰"},{"id":"C05-4","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"世帯所得；家庭資源"},{"id":"C05-9","type":"限定・代理候補","role":"主要概念","status":"LIMITED_PUBLISHED","concept":"世帯所得"},{"id":"C01-9","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"実休校"},{"id":"H03-7","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"生活・交流環境"},{"id":"C07-9","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"生活・交流環境；交流・参加機会"},{"id":"C01-1","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"学力・教育機会"},{"id":"C01-12","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"学力・教育機会"},{"id":"C01-16","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"学力・教育機会"},{"id":"H03-1","type":"定義・取得要確認","role":"主要概念","status":"HOLD_UNVERIFIED","concept":"児童健康・発達"},{"id":"H03-16","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"児童健康・発達"},{"id":"B02-9","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"差別・排除；健康・権利"},{"id":"B02-6","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"健康・権利；自己決定・権利"},{"id":"B03-9","type":"限定・代理候補","role":"主要概念","status":"文献推定値のみ・直接測定未確認","concept":"健康・権利；自己決定・権利"},{"id":"B02-1","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"面会・隔離制限"},{"id":"B02-11","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"面会・隔離制限"},{"id":"B02-4","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"例外・支援措置；支援・例外"},{"id":"B02-12","type":"定義・取得要確認","role":"主要概念","status":"HOLD_UNVERIFIED","concept":"例外・支援措置；支援・例外"},{"id":"B01-11","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"例外・支援措置"},{"id":"B03-1","type":"限定・代理候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"資源配分"},{"id":"B03-10","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"資源配分"},{"id":"B01-7","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"医療者安全・健康；医療者健康"},{"id":"A05-1","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"集団属性"},{"id":"A05-2","type":"直接候補","role":"主要概念","status":"COMPLETE","concept":"集団属性"},{"id":"X01-1","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"集団属性"},{"id":"X01-3","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"集団属性"},{"id":"X01-4","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"集団属性"},{"id":"X01-5","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"集団属性"},{"id":"X01-12","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"集団属性"},{"id":"X01-13","type":"直接値未確認","role":"主要概念","status":"文献推定値のみ・直接測定未確認","concept":"集団属性"},{"id":"H01-11","type":"直接候補","role":"調整・下位・独立補助","status":"PARTIAL_ACQUISITION","concept":"後遺症"},{"id":"B01-5","type":"直接候補","role":"調整・下位・独立補助","status":"PARTIAL_ACQUISITION","concept":"労働負担"},{"id":"REQ-001","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"予防行動"},{"id":"REQ-002","type":"限定・代理候補","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"予防行動"},{"id":"REQ-003","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"予防行動"},{"id":"REQ-004","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"予防行動"},{"id":"REQ-005","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"医療需要"},{"id":"REQ-006","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"医療需要"},{"id":"REQ-007","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"受診控え"},{"id":"REQ-008","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"受診控え"},{"id":"REQ-009","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"医療中断"},{"id":"REQ-010","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"医療中断"},{"id":"REQ-011","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"社会的孤立"},{"id":"REQ-012","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"社会的孤立"},{"id":"REQ-013","type":"限定・代理候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"社会・医療支援"},{"id":"REQ-014","type":"限定・代理候補","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"感染不安"},{"id":"REQ-015","type":"限定・代理候補","role":"主要概念","status":"EXISTING_NONCATALOG_BOUNDED","concept":"消費需要"},{"id":"REQ-016","type":"定義・取得要確認","role":"主要概念","status":"EXISTING_NONCATALOG_BOUNDED","concept":"消費需要"},{"id":"REQ-017","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"資金繰り"},{"id":"REQ-018","type":"限定・代理候補","role":"主要概念","status":"DIRECT_MEASUREMENT_GAP","concept":"資金繰り"},{"id":"REQ-019","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"労働時間"},{"id":"REQ-020","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"労働時間"},{"id":"REQ-021","type":"直接候補","role":"主要概念","status":"EXISTING_NONCATALOG_BOUNDED","concept":"賃金"},{"id":"REQ-022","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"生活支援"},{"id":"REQ-023","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"生活支援"},{"id":"REQ-024","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"経済的損失"},{"id":"REQ-025","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"経済的損失"},{"id":"REQ-026","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"制度設計"},{"id":"REQ-027","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"制度設計"},{"id":"REQ-028","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"制度設計"},{"id":"REQ-029","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"制度設計"},{"id":"REQ-030","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"支援アクセス"},{"id":"REQ-031","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"支援アクセス"},{"id":"REQ-032","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"資金・所得維持"},{"id":"REQ-033","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"資金・所得維持"},{"id":"REQ-034","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"代替学習支援"},{"id":"REQ-035","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"代替学習支援"},{"id":"REQ-036","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"学習機会"},{"id":"REQ-037","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"学習機会"},{"id":"REQ-038","type":"直接値未確認","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"学習機会"},{"id":"REQ-039","type":"限定・代理候補","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"社会規範"},{"id":"REQ-040","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"社会規範"},{"id":"REQ-041","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"社会的信頼"},{"id":"REQ-042","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"社会的信頼"},{"id":"REQ-043","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"社会的信頼"},{"id":"REQ-044","type":"限定・代理候補","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"予防協力"},{"id":"REQ-045","type":"直接値未確認","role":"主要概念","status":"PUBLISHED_EVIDENCE_ONLY","concept":"予防協力"},{"id":"REQ-046","type":"直接値未確認","role":"主要概念","status":"DIRECT_MEASUREMENT_GAP","concept":"申告忌避"},{"id":"REQ-047","type":"直接値未確認","role":"主要概念","status":"DIRECT_MEASUREMENT_GAP","concept":"申告忌避"},{"id":"REQ-048","type":"再利用設計","role":"主要概念","status":"RELATED_ONLY_NOT_DIRECT","concept":"持続・回復"},{"id":"REQ-049","type":"直接値未確認","role":"調整・下位・独立補助","status":"DIRECT_MEASUREMENT_GAP","concept":"申請負担"},{"id":"REQ-050","type":"直接値未確認","role":"調整・下位・独立補助","status":"DIRECT_MEASUREMENT_GAP","concept":"申請負担"},{"id":"REQ-051","type":"直接値未確認","role":"調整・下位・独立補助","status":"DIRECT_MEASUREMENT_GAP","concept":"申請負担"},{"id":"REQ-052","type":"直接値未確認","role":"調整・下位・独立補助","status":"RELATED_ONLY_NOT_DIRECT","concept":"未受給"},{"id":"REQ-053","type":"直接値未確認","role":"調整・下位・独立補助","status":"RELATED_ONLY_NOT_DIRECT","concept":"感染情報管理"},{"id":"REQ-054","type":"直接値未確認","role":"調整・下位・独立補助","status":"RELATED_ONLY_NOT_DIRECT","concept":"感染情報管理"},{"id":"REQ-055","type":"直接値未確認","role":"調整・下位・独立補助","status":"RELATED_ONLY_NOT_DIRECT","concept":"感染情報管理"},{"id":"REQ-056","type":"定義・取得要確認","role":"調整・下位・独立補助","status":"EXISTING_NONCATALOG_BOUNDED","concept":"プライバシー侵害"},{"id":"H01-3","type":"直接候補","role":"主要概念","status":"PARTIAL_ACQUISITION","concept":"身体健康"},{"id":"E00-12","type":"直接候補","role":"調整・下位・独立補助","status":"PARTIAL_ACQUISITION","concept":"先行流行調整"},{"id":"A04-1","type":"限定・代理候補","role":"主要概念","status":"LIMITED_PUBLISHED","concept":"医療逼迫"},{"id":"REQ-057","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"診断・治療遅延"},{"id":"REQ-058","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"企業存続"},{"id":"REQ-059","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"交流・参加機会"},{"id":"REQ-060","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"自己決定・権利"},{"id":"REQ-061","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"医療者安全・健康"},{"id":"REQ-062","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"集団属性"},{"id":"REQ-063","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"集団属性"},{"id":"REQ-064","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"児童健康・発達"},{"id":"REQ-065","type":"直接値未確認","role":"主要概念","status":"未照合","concept":"経済活動"},{"id":"REQ-066","type":"直接候補","role":"調整・下位・独立補助","status":"X01-19に既存対応あり・定義確認","concept":"物価調整"}]


## 第175段階：優先3概念7変数の既存証拠再点検
記録日時：2026-12-18 22:09:12 JST
管理CSVの既存原典照合記録を再利用（今回原典独立再照合なし）。REQ-009：定期治療必要労働者9510人、2020年12月22–26日、中断約11%は限定直接候補。REQ-010：受診間隔閾値・施設停止期間は患者中断期間でない。REQ-030：支援団体につながるシングルマザーの制度認知度は限定直接候補。REQ-031：江別市対象58387、申請58256、99.8%は地域・制度限定直接候補、貸付実行/申請は別。REQ-036：2021年度全国抽出学校の年間実授業時数及び2020年度匿名校の実績は限定直接候補、連続地域系列なし。REQ-037：2020年5月22–24日小学生母親1236人の家庭学習時間は限定直接候補、学校外学習は塾含む。REQ-038：設置者教材提供・児童教材使用は児童アクセス率と異なる。
既存CSV本体取得6件440行（物理データ行）：H07_OUT_OF_SCHOOL_STUDY_TIME_2021_2025_20261218.csv 60/81288088422d8cb33567b86303000b725c9a2366、H07_COMPARABLE_ACHIEVEMENT_STUDYTIME_PUBLISHED_20261218.csv 73/875875da23dfec9c7864a3a512411855c1c72b40、H07_HOME_LEARNING_PROVIDER_SURVEY_20261218.csv 13/f7929fd9c9aac0ff6b0d96a30d2a4c8630fca616（過去記録ef7e04b0069ed993e77c70f7ca387e3b0de7a29aと異なるため差分要確認）、H07_POVERTY_HOUSEHOLD_STUDYTIME_CROSSTABS_20261217.csv 84/739ff9f9039a3a213bfc536d50a82714c31af81e、H05_H06_SPECIAL_LOAN_EVALUATION_PUBLISHED_20261218.csv 197/318bf7f93984e207aef1437dc8e90ccc1bb9f9bd、H05_H06_HOUSEHOLD_CASH_BENEFIT_PUBLISHED_20261218.csv 13/a55955ccb2c4672149569eaa4b1cbbfbe9575a79。全ファイルanalysis_permission列あり、冒頭行NOT_AUTHORIZED。全行の数値検証・実結合は未実施。限定直接候補5、測定差2。取得状態・S判定・分析許可変更なし。次は差分確認と残り優先概念の既存証拠点検。


## 第176段階：残り7概念15変数の証拠点検・Blob差分解決
記録日時：2026-12-18 22:10:50 JST
REQ-005/006：実入院・救急出動は要請数と異なる。X01-19/REQ-065：GDP成長率は経済活動の限定指標、実質GDP実額の取得元候補は内閣府SNA、直接CSV未取得。REQ-022/023：給付・貸付実績あり、適格世帯分母未確認。REQ-024/025：集計売上・所得変化は同一企業・世帯追跡ではない。REQ-032/033：資金繰り安定割合・消費反応・年収変化は支援前後残高・所得と異なる。REQ-041：対人信頼尺度詳細未確認。REQ-042/043：既存記録に政府信頼平均2.8・肯定26.1%、医療機関信頼平均3.3・肯定48.1%、限定直接候補、尺度・母集団原典再照合待ち。REQ-046/047：申告回避意向・態度は実経験・実理由と異なる。
既存CSV6件106物理データ行取得：H05_GDP_EMPLOYMENT_WAGE_INCOME_POVERTY_YEAR_JOIN_20261217.csv 7/311b3e7bf5d8a36802edba9d132cc7ddc4b97ebd、H05_ANNUAL_EMPLOYMENT_INCOME_ECONOMY_CANDIDATE_20261218.csv 7/e3b9ddaf567d52aabd2bacd9270efd9255348c18、H04_H06_EIGHT_VARIABLE_MONTHLY_PROXY_20261218.csv 48/b41340da6d0ca1c943bcd52748ad83b9eb484a25、H04_FSA_CASHFLOW_STABILITY_MONTHLY_20261218_R2.csv 25/c0ef3bc60abd81e57041fe2ccea561e6abe512a2、H08_DISCLOSURE_RELUCTANCE_PUBLISHED_20261218.csv 6/06f2fa07b89789b38d24d0b8f3517978a1b50e47、H07_HOME_LEARNING_PROVIDER_SURVEY_20261218.csv 13/f7929fd9c9aac0ff6b0d96a30d2a4c8630fca616。旧Blob ef7e04b0069ed993e77c70f7ca387e3b0de7a29a取得成功、新旧13行比較：6月23日7行のsource_urlのみ変更（旧20210127-mxt_sisetuki-000012397_25.pdf#page=7→新20200717-mxt_kouhou01-000004520_1.pdf#page=2）、数値・他列不変。新URL原典再照合なし。S判定・取得状態・分析許可変更なし。次は既存結合の全行再計算・不足指標取得元の具体化。


## 第177段階：既存結合5CSV全行構造・数値再計算
記録日時：2026-12-18 22:11:51 JST
{"stats":[{"n":"H05_GDP_EMPLOYMENT_WAGE_INCOME_POVERTY_YEAR_JOIN_20261217.csv","sha":"311b3e7bf5d8a36802edba9d132cc7ddc4b97ebd","rows":7,"badWidth":0,"duplicateKeys":0,"permission":["NOT_AUTHORIZED"],"counts":{"real_gdp_growth_pct":7,"unemployment_rate_pct":7,"nonregular_employees_10k":7,"real_wage_cash_earnings_2020_100":7,"household_mean_nominal_income_10k_yen":6,"relative_poverty_new_pct":2},"complete":2},{"n":"H05_ANNUAL_EMPLOYMENT_INCOME_ECONOMY_CANDIDATE_20261218.csv","sha":"e3b9ddaf567d52aabd2bacd9270efd9255348c18","rows":7,"badWidth":0,"duplicateKeys":0,"permission":["NOT_AUTHORIZED"],"counts":{"gdp_growth_pct":7,"unemployment_pct":7,"nonregular_10000":7,"real_wage_index_2020_100":7,"household_nominal_income_10000_jpy":6,"poverty_new_pct":2},"complete":2},{"n":"H04_H06_EIGHT_VARIABLE_MONTHLY_PROXY_20261218.csv","sha":"b41340da6d0ca1c943bcd52748ad83b9eb484a25","rows":48,"badWidth":0,"duplicateKeys":0,"permission":["NOT_AUTHORIZED"],"counts":{"real_consumption_yoy_pct":48,"stringency_mean":36,"cases_sum":39,"sales_yoy_pct":48,"restaurant_bankruptcies":48,"support_decision_amount_100million_jpy_proxy":31,"fsa_stable_pct":25,"jfc_monthly_decisions":20},"complete":16},{"n":"H04_FSA_CASHFLOW_STABILITY_MONTHLY_20261218_R2.csv","sha":"c0ef3bc60abd81e57041fe2ccea561e6abe512a2","rows":25,"badWidth":0,"duplicateKeys":0,"permission":["NOT_AUTHORIZED"],"counts":{"stable_pct":25,"complement_pct":25},"complete":25},{"n":"H07_HOME_LEARNING_PROVIDER_SURVEY_20261218.csv","sha":"f7929fd9c9aac0ff6b0d96a30d2a4c8630fca616","rows":13,"badWidth":0,"duplicateKeys":0,"permission":["NOT_AUTHORIZED"],"counts":{"provider_count":13,"provider_denominator":13,"published_pct":13,"derived_pct":13},"complete":13}],"comparisons":36,"mismatch":[],"salesChecked":48,"salesBad":[],"fsaBad":0,"eduBad":[]}
数値有効は非空かつ有限数。年次2ファイルの共通数値のみ比較（欠測同士は一致数に含めない）。売上前年比は元金額比から再計算、許容誤差1e-8ポイント。資金繰り補数合計100、教育提供割合は6桁丸め許容0.00000051ポイント。既存CSV内整合性のみ、原典独立照合・因果分析・新規データ取得なし。S判定・分析許可維持。


## 第178段階：REQ-065実質GDP実額取得・年次結合
記録日時：2026-12-18 22:13:34 JST
JPSRE v20 e-Stat catalog 000001497969 resource 000011067624、2026-12-08公表。https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040549101&fileKind=1 原本SHA256 23d113e4414143c84d0cc75bf0a0690d1ce5521e3dcad6f347492d01de22c397、44×33全セル取得、1994–2025年32値、2020暦年連鎖価格10億円。previewのみ、原本アーカイブ未実施。既存年次CSV 311b3e7bf5d8a36802edba9d132cc7ddc4b97ebd に2017–2023年7行を暦年結合。出力 data/analysis_ready/H05_GDP_LEVEL_EMPLOYMENT_WAGE_INCOME_POVERTY_YEAR_JOIN_20261218.csv Blob ce4e7f313e7ff8a27abd84a90cf1dd91b8fc0a82、読み戻し true。成長率丸め照合 [{"y":"2017","value":576075.7,"rate":1.6234506224323875,"match":true},{"y":"2018","value":580881,"rate":0.8341438460258033,"match":true},{"y":"2019","value":579089,"rate":-0.3084969210561228,"match":true},{"y":"2020","value":554285,"rate":-4.28327942682386,"match":true},{"y":"2021","value":574123.7,"rate":3.5791515195251478,"match":true},{"y":"2022","value":581446.8,"rate":1.2755265110985903,"match":true},{"y":"2023","value":586591.3,"rate":0.884775700889584,"match":true}]。取得状態・S判定・分析許可は維持。原本保存と変数正本反映は次工程。


## 第179段階：REQ-065四半期取得・管理正本反映
記録日時：2026-12-18 22:15:25 JST
年次原本保存試行：ARCHIVE_EGRESS_DENIED、recoveryId 5cb5e75e2c7f3e3bd9daeae6d036094f7ca2d373f453c86a481faeaa9cbcc0a7、読み戻し未確認。四半期原系列 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040549084&fileKind=1 SHA256 f39538fe1557619160cd1741705e17fec8d623cb91813d36ec0a8cfc9569bf92、140×33セル、131値。候補CSV data/analysis_ready/H05_REAL_GDP_QUARTERLY_CANDIDATE_20261218.csv Blob 621322d310b8e7cf6e2cbad4264afea19a983afa 読み戻し true。年次と四半期合計差（10億円）[[1994,0],[1995,0.1],[1996,0.1],[1997,0],[1998,0.1],[1999,0.1],[2000,0],[2001,-0.1],[2002,0],[2003,0],[2004,0],[2005,0.1],[2006,0.1],[2007,-0.1],[2008,0],[2009,0],[2010,0],[2011,0],[2012,0],[2013,-0.1],[2014,0],[2015,0.1],[2016,-0.1],[2017,0],[2018,0],[2019,0],[2020,0.1],[2021,0],[2022,-0.1],[2023,0],[2024,0],[2025,0]]。管理正本読み戻し true。S1・分析許可維持、雇用等との四半期結合未実施。


## 第180段階：四半期GDP・雇用・賃金候補結合
記録日時：2026-12-18 22:16:46 JST
入力 H05_MONTHLY_ECONOMY_EMPLOYMENT_ABSENCE_CANDIDATE_20261218.csv / H05_REAL_GDP_QUARTERLY_CANDIDATE_20261218.csv Blob 27f75e186c415d6c00e1d8118e3a8c3b0e2420df / 621322d310b8e7cf6e2cbad4264afea19a983afa。2020–2023年16四半期、3月全数値が揃う場合のみ単純平均（公式四半期失業率とは区別）、GDP前年同期比算出。共通観測 {"unemployment_rate_pct":12,"employment_10000":12,"labour_force_10000":12,"unemployed_10000":12,"real_wage_index":12,"absent_total_10000":12}。実労働時間・非正規雇用者数は年次値複製禁止、未結合。休業者数は実労働時間でない。賃金指数基準・季調原典未再照合。出力 data/analysis_ready/H05_QUARTERLY_GDP_EMPLOYMENT_WAGE_CANDIDATE_20261218.csv Blob 92655062c19763bdf3111d1f421a3f724118b21d 読み戻し true。S判定・分析許可変更なし。


## 第181段階：実労働時間取得元再検証
第181段階 2026-12-18 22:19:12 JST：REQ-019旧DB 0003140393 は2015年11月終了、2017–2024 API 0件（SHA256 41b482ca55f2da33735bc9fd733137075080719c95ca9f14aaa401438f72fd06）。現行累積実数CSV https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032189776&fileKind=1 （2026-11-25公表）は RESPONSE_TOO_LARGE 21026739 bytes。代替2024年報表17 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040445570&fileKind=4 を特定、月別収録未確認。月次新規取得0、結合なし、S2維持。


## 第182段階：REQ-019年報取得と代替公表値
2026-12-18 22:20:19 JST 年報表17 121856 bytes SHA256 37cbc1991fe5f70a4bc74a2f17ecd90d2badaec0ea726a1b12a184f78efb75bf recoveryId 9fecfb9651a416b1e099925d276798f60b592af67735b30561533dd980d63fd5 ARCHIVE_EGRESS_DENIED。JILPT https://www.jil.go.jp/kokunai/statistics/shuyo/pdf/shuyo202503.pdf#page=31 2024年12月分まで12観測、総実・所定内24公表値、差分所定外12算出値（原典値ではない）。data/analysis_ready/H05_WORKING_HOURS_MONTHLY_2024_CANDIDATE_20261218.csv Blob 2e866301cf4c49b05da6696a36fc78ec2081367c readback true。2017–2023未取得、正式分析許可変更なし。


## 第183段階：REQ-019月次拡張
2026-12-18 22:22:43 JST JILPT 202203/202303/202403 PDF各31ページの表を目視転記、2021–2023年36月72公表値、36差分算出値。2024年既存12月を統合し48月。2019年6月500人以上全数調査変更に注意。data/analysis_ready/H05_WORKING_HOURS_MONTHLY_2021_2024_CANDIDATE_20261218.csv Blob 72d518fffc53eed949351d8f95b2582431b262cf readback true。2017–2020未取得、原典照合・分析許可変更なし。


## 第184段階：REQ-019 96月候補完成
2026-12-18 22:23:37 JST JILPT 201803/201903/202003/202103 PDF各31ページを目視転記、48月96公表値・48差分。既存48月と統合、96月重複なし。公表版差：2017-12 144.2/132.8→翌年版144.1/132.7、2018-12 144.1/132.7→翌年版140.9/130.0。今回は各年翌3月版を保持、2017年再集計前、2019年6月調査変更あり。原典照合・結合未実施。data/analysis_ready/H05_WORKING_HOURS_MONTHLY_2017_2024_CANDIDATE_20261218.csv Blob d5224115d122a5e723e32a0c3ae81215b9d1ee2c readback true。S・分析許可維持。


## 第185段階：GDP・実労働時間・賃金結合
第185段階 2026-12-18 22:24:40 JST JILPT月次96候補、GDP32四半期、賃金36月、3変数12四半期結合。data/analysis_ready/H05_MONTHLY_HOURS_WAGE_JOIN_20261218.csv Blob b8eee5ffc9fbe170f8afb66642e8ca6936c964fe；data/analysis_ready/H05_QUARTERLY_GDP_HOURS_WAGE_JOIN_20261218.csv Blob 5ec7549d7fb446bd198547127085e0ea78367dc2。公表版差・原典照合未解決、S2・分析許可維持。
3月完全時のみ単純平均。月次値は労働者1人当たり月平均、四半期総時間ではない。差分算出照合 96/96。入力Blob d5224115d122a5e723e32a0c3ae81215b9d1ee2c / 621322d310b8e7cf6e2cbad4264afea19a983afa / 27f75e186c415d6c00e1d8118e3a8c3b0e2420df。保存検証 [{"path":"data/analysis_ready/H05_MONTHLY_HOURS_WAGE_JOIN_20261218.csv","commit":"326874b659f875a4f24babb15eaa180ad917206c","blob":"b8eee5ffc9fbe170f8afb66642e8ca6936c964fe","verified":true},{"path":"data/analysis_ready/H05_QUARTERLY_GDP_HOURS_WAGE_JOIN_20261218.csv","commit":"b212b635819c2a637f66f4b6243553644cf534ef","blob":"5ec7549d7fb446bd198547127085e0ea78367dc2","verified":true}]。管理正本読み戻し true。


## 第186段階：実質賃金取得元再検証
第186段階 2026-12-18 22:27:53 JST e-Stat検索41表、主要4表終了2008～2015年。現行CSV https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032189777&fileKind=1 HTTP200 RESPONSE_TOO_LARGE 16653823 bytes。2024年報表6 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040445559&fileKind=4 特定、未取得。既存36月維持、新規0、基準年・定義未確認、S判定・分析許可不変。


## 第187段階：実質賃金定義・年報取得試行
第187段階 2026-12-18 22:29:06 JST JILPT https://www.jil.go.jp/kokunai/statistics/shuyo/0301.html は前年比系列で指数実額と区別。定義候補2020年平均100、5人以上、現金給与総額、持家帰属家賃除くCPI https://www.jil.go.jp/kokunai/blt/backnumber/2026/04/kokunai_01.html 。2024年報表6 43520 bytes SHA256 14e15712db330cfea03b08183c71fcb6018e9cae623b407217e0788bd9e8e6c6 recoveryId c132124e37a1ba72906b63375946aeda282abf84d149c4f72c75d6f768fd8ac1 ARCHIVE_EGRESS_DENIED、書込応答あり読み戻し未確認。新規指数0、既存36月の定義照合未完、S2維持。


## 第188段階：実質賃金原典定義とベンチマーク更新
第188段階 2026-12-18 22:30:35 JST 厚労省2024年度確報 https://www.mhlw.go.jp/toukei/itiran/roudou/monthly/r06/24fr/dl/pdf24fr.pdf 1頁、2頁注5、10頁確認。2020基準、5人以上、現金給与総額、帰属家賃除くCPI、2024年度指数98.7・前年度比-0.5%。2024年1月ベンチマーク更新により公表増減率と指数計算値は不一致の場合あり。年度値を暦年・月次に転用禁止。月次新規0、S2維持。2023年報表6 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040282434 特定。


## 第189段階：CPI月次取得
第189段階 2026-12-18 22:32:04 JST CPI 0163 2020基準 全国 帰属家賃除く総合96月、原本SHA256 d8303b46e2cc61459538d13bfeaf8f16c2a669856fa4daa75ede2809bc81cdab、原本永続保存なし。data/analysis_ready/H05_CPI_EX_IMPUTED_RENT_MONTHLY_2017_2024_20261218.csv Blob f77b6e2b35d7904bb7d8acbf6f619eb03d47f693 readback true。名目指数未取得、再構成0。公式期間平均は名目平均/CPI平均×100 https://www.mhlw.go.jp/toukei/itiran/roudou/monthly/sisuu/sisuu_h2203.html 。既存四半期実質指数単純平均は公式四半期指数ではない。S2維持。


## 第190段階：名目・実質賃金長期時系列取得試行
第190段階 2026-12-18 22:33:30 JST 現行長期時系列表7 名目 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032189720&fileKind=4 774144 bytes SHA256 d0210817db0046b41f32ba82e5003265d5e7bb2c8cb2bbd8248c3d04703ce5c9 recovery 6df162625a11dace6d84de44ac87b11b439c42500b37948e23f4861ef3c9a989；表25-1 実質 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032189738&fileKind=4 100864 bytes SHA256 1d5c2093e18b8590f4f2652ec0fa6d25c39aea36f7d9973e86b770824ade3a36 recovery a1a09a05f7d1220234c0ba080a81cfd1473b5f9d56676ddc336ec1ee88cb9643。両方HTTP200 ARCHIVE_EGRESS_DENIED 書込未確認。CPI96月 data/analysis_ready/H05_CPI_EX_IMPUTED_RENT_MONTHLY_2017_2024_20261218.csv。名目・実質新規0、再構成0。REQ-021 S2維持、一時保留し他不足変数へ移行推奨。


## 第191段階：医療中断公表値抽出
第191段階 2026-12-18 22:37:13 JST Ishikawa 2025 https://pmc.ncbi.nlm.nih.gov/articles/PMC12087208/ Table2 疾患全体3行抽出 data/analysis_ready/H03_CHRONIC_CARE_INTERRUPTION_PUBLISHED_20261218.csv。割合再計算3/3丸め一致。高血圧イベント本文2519対表5061、糖尿病Table1 N合計23368対Table2 23357、脂質異常症28725対28670。410911は疾患別解析Nと区別。60日閾値は中断継続期間ではなくREQ010未充足。政策因果・身体健康転帰・支援との結合なし。S1維持、NOT_AUTHORIZED。


## 第192段階：CORoNaWork公表OR
第192段階 2026-12-18 22:42:01 JST Fujimoto2021 PMID33998105 と Akashi2022 PMID35968419 原著公開本文・抄録確認。共通CORoNaWork 2020-12-22～26 N9510、約11%中断。調整OR9件 data/analysis_ready/H03_CORONAWORK_TREATMENT_INTERRUPTION_OR_20261218.csv、CI順序9/9正常。独立標本として合算不可。属性別中断率・健康悪化転帰・個票未取得、政策別実結合なし。S1維持。


## 第194段階：医療アクセスと疾患悪化の公表推定値
第194段階 2026-12-18 22:44:04 JST 原著PDF https://www.jstage.jst.go.jp/article/internalmedicine/63/12/63_2697-23/_pdf/-char/en Table3非参照12項目×2モデル24行、感度分析主要1行、Yoshida https://pmc.ncbi.nlm.nih.gov/articles/PMC9037356/ Table3医療アクセス3行、計28行 data/analysis_ready/H03_CARE_ACCESS_DISEASE_WORSENING_OR_20261218.csv。CI順序28/28正常。Takakubo Table2 178/514=34.6%（抄録34%より原表優先）、転帰26/514。遠隔医療30/514=5.8%だが原表5.9%記載、年齢本文と表の区分差あり。Yoshida Table3 college CI 0.97–0.91異常（抽出対象外）。自己申告、完全中断でなく代理、個票なし、政策因果不可、H03-E05公表関連証拠のみ、S1維持。


## 第195段階：社会的支援と治療中断
第195段階 2026-12-18 22:45:38 JST Fujimoto2021 Table3 本文 https://pmc.ncbi.nlm.nih.gov/articles/PMC8126756/ 調整OR5件 data/analysis_ready/H03_CORONAWORK_SOCIAL_SUPPORT_INTERRUPTION_OR_20261218.csv。職場配慮不足5.87(5.06–6.82)、支援友人なし2.13(1.86–2.43)は支援代理、孤独・健康3件は別概念。第192段階と同一標本N9510、独立合算不可。REQ013既存2022–25支援受給割合と母集団・時点不一致。支援利用率・中断期間・介入因果・個票結合未充足。REQ009 S1、REQ013 S2、分析許可維持。


## 第196段階：支援制度既存公表値再計算監査
第196段階 2026-12-18 22:46:53 JST 既存貸付197行 blob 318bf7f93984e207aef1437dc8e90ccc1bb9f9bd、給付13行 blob a55955ccb2c4672149569eaa4b1cbbfbe9575a79。表3/4/7/8分子分母再計算76件中70一致、6不一致（表3 small_initial_reloan 14.2465対14.3、initial_only 2.4479対2.5、other 1.6480対1.7；表8 consultation_plan/housing/job_training not_supported 90.8149/90.8104/90.8640対99.9/99.9/100）。表7/8人数合計28組中25一致、表8同3組99983対109983、差各10000。原典再照合まで修正禁止。江別58256/58387=99.77563%、貸付1636561/1667434=98.14847%、別制度別分母。表13 sample1/2/3支援と免除係数0.143/0.144/0.073、無返済-0.019/-0.019/-0.015、資金残高・所得前後ではない。REQ030認知率未取得、031江別限定、032/033未充足。原典独立照合なし、既存CSV不変、分析許可不変。


## 第197段階：支援認知・アクセス公表値
第197段階 2026-12-18 22:48:16 JST 原典 https://www.jil.go.jp/researcheye/bn/041_200731.html 表3 72行、https://www.gender.go.jp/kaigi/kento/covid-19/siryo/pdf/2-5-1.pdf#page=24 表8 9行・表9 15行（原表ダッシュ3行欠測保持）、計96行 data/analysis_ready/H06_SUPPORT_ACCESS_SURVEY_PUBLISHED_20261218.csv。認知人数合計9/9、割合丸め9/9一致。表9認知者分母957/1266/882、相談申請不能12.2/12.2/11.9%、受給11.7/15.5/14.2%。JILPT申請予定含む、適格性未確認。別調査結合不可、個票なし。S2維持、NOT_AUTHORIZED。


## 第198段階：母子世帯経済転帰
第198段階 2026-12-18 22:49:22 JST 原典 https://www.gender.go.jp/kaigi/kento/covid-19/siryo/pdf/2-5-1.pdf p7,10–13、data/analysis_ready/H06_SINGLE_MOTHER_FINANCIAL_OUTCOMES_PUBLISHED_20261218.csv 108行。図7/8人数合計 1816/1816/1816/1816、表4/5差分不一致 [['savings','not_working',-60553,-60554],['debt','all',39484,39485]]（1円差、原表保持）。所得はゼロ除外、実分母未確認。預貯金・借金は階級代表値推計、借金は住宅・自動車ローン除外。支援利用別転帰のクロス集計未取得、支援前後ではなく暦月比較、個票結合不可。REQ032/033状態・分析許可維持。


## 第199段階：給付金消費効果の原典再照合
第199段階 2026-12-18 22:50:51 JST 内閣府政策課題分析22原典PDF33頁を再取得、要旨PDF4–5頁の既存第123段階推計3件（アプリ22%、家計調査17%、等価所得下位32%、中上位非有意）を再照合。消費増加効果であり残高・所得直接指標ではない。JILPT No229 PDFは取得エラー。新規数値なし、重複CSV作成なし、REQ032/033 S2維持、分析許可変更なし。


## 第200段階：銀行口座・家計パネル原著候補
第200段階 2026-12-18 22:52:00 JST 追加原著 Kubota et al. 2021 https://doi.org/10.1016/j.jebo.2021.05.006 Table1検索抽出：給付金N2832537、平均204125円、SD118615円、四分位100000/200000/300000円。2020年4月預金残高は説明属性、給付前後残高転帰未確認。Kaneda et al. 2021 https://doi.org/10.1007/s42973-021-00080-0 家計アプリ収支資産・受給日あり。両者とも個票公開・取得未確認、PMC全文再取得CAPTCHA。企業・困窮別転帰未取得。既存内閣府消費効果と区別、S2/分析許可維持。


## 第201段階：企業支援の公表推計
第201段階 2026-12-18 22:54:24 JST Honda et al. DP22-5 2022公開版 Table6 PDF47頁 https://risk.ier.hit-u.ac.jp/English/dp22-5_rcesr.pdf#page=47 4制度×10転帰40推計を data/analysis_ready/H06_FIRM_SUPPORT_PSM_DID_PUBLISHED_20261218.csv に保存。現預金比率効果0.020/0.021/0.081/0.010、退出-0.003/-0.006/-0.018/-0.001。原表星印保持、SE/NOB正40/40。2019–21 PSM-DID、絶対資金残高・個票・媒介効果未取得。査読版 DOI https://doi.org/10.1016/j.jjie.2022.101239 全表未照合。追加候補 Morikawa https://www.rieti.go.jp/en/publications/summary/25110006.html、植杉 https://www.rieti.go.jp/jp/publications/dp/21j029.pdf。REQ024/032/033 S2維持、分析許可不変。


## 第202段階：終了工程への移行・全関係登録監査
2026-12-18 22:56:23 JST
第206段階で取得打切り、第211段階結合、第216段階分析、第219段階図表、第222段階論文を目標とする。未取得は限界として記録し、先行研究推計を独自観測と混同しない。以下は登録CSV URLの機械集計のみ、実結合・許可ではない。H10再利用及び備考内CSVは別途照合。原典追加探索は必要性が明確な場合のみ。
```json
{
  "stats": {
    "rows": 138,
    "widths": [
      25
    ],
    "counts": {
      "S2": 106,
      "S3": 5,
      "S1": 26,
      "REUSE": 1
    },
    "edges": 84,
    "withCSV": 51,
    "byH": {
      "H01": [
        8,
        8
      ],
      "H02": [
        6,
        3
      ],
      "H03": [
        9,
        6
      ],
      "H04": [
        7,
        7
      ],
      "H05": [
        8,
        4
      ],
      "H06": [
        6,
        0
      ],
      "H07": [
        8,
        4
      ],
      "H08": [
        12,
        8
      ],
      "H09": [
        10,
        10
      ],
      "H10": [
        10,
        1
      ]
    }
  },
  "out": [
    {
      "e": "H01：ワクチン：感染規模",
      "ids": [
        [
          "E00-13"
        ],
        [
          "E00-1"
        ]
      ],
      "csv": [
        [
          "E00-13"
        ],
        [
          "E00-1"
        ]
      ]
    },
    {
      "e": "H01：ワクチン：重症化",
      "ids": [
        [
          "E00-13"
        ],
        [
          "E00-7"
        ]
      ],
      "csv": [
        [
          "E00-13"
        ],
        [
          "E00-7"
        ]
      ]
    },
    {
      "e": "H01：予防行動：感染規模",
      "ids": [
        [
          "REQ-001",
          "REQ-002",
          "REQ-003",
          "REQ-004"
        ],
        [
          "E00-1"
        ]
      ],
      "csv": [
        [
          "REQ-002"
        ],
        [
          "E00-1"
        ]
      ]
    },
    {
      "e": "H01：医療逼迫：死亡",
      "ids": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "E00-8"
        ]
      ],
      "csv": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "E00-8"
        ]
      ]
    },
    {
      "e": "H01：感染規模：重症化",
      "ids": [
        [
          "E00-1"
        ],
        [
          "E00-7"
        ]
      ],
      "csv": [
        [
          "E00-1"
        ],
        [
          "E00-7"
        ]
      ]
    },
    {
      "e": "H01：政策：予防行動",
      "ids": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22",
          "P01-23"
        ],
        [
          "REQ-001",
          "REQ-002",
          "REQ-003",
          "REQ-004"
        ]
      ],
      "csv": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22",
          "P01-23"
        ],
        [
          "REQ-002"
        ]
      ]
    },
    {
      "e": "H01：重症化：医療逼迫",
      "ids": [
        [
          "E00-7"
        ],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ],
      "csv": [
        [
          "E00-7"
        ],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ]
    },
    {
      "e": "H01：重症化：死亡",
      "ids": [
        [
          "E00-7"
        ],
        [
          "E00-8"
        ]
      ],
      "csv": [
        [
          "E00-7"
        ],
        [
          "E00-8"
        ]
      ]
    },
    {
      "e": "H02：医療供給能力：医療逼迫",
      "ids": [
        [
          "A04-3",
          "A05-13"
        ],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ],
      "csv": [
        [
          "A04-3",
          "A05-13"
        ],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ]
    },
    {
      "e": "H02：医療逼迫：診療機会喪失",
      "ids": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "A01-1",
          "A02-14"
        ]
      ],
      "csv": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "A01-1",
          "A02-14"
        ]
      ]
    },
    {
      "e": "H02：医療需要：医療逼迫",
      "ids": [
        [
          "REQ-005",
          "REQ-006"
        ],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ],
      "csv": [
        [],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ]
    },
    {
      "e": "H02：受診控え：診療機会喪失",
      "ids": [
        [
          "REQ-007",
          "REQ-008"
        ],
        [
          "A01-1",
          "A02-14"
        ]
      ],
      "csv": [
        [],
        [
          "A01-1",
          "A02-14"
        ]
      ]
    },
    {
      "e": "H02：感染規模：医療需要",
      "ids": [
        [
          "E00-1"
        ],
        [
          "REQ-005",
          "REQ-006"
        ]
      ],
      "csv": [
        [
          "E00-1"
        ],
        []
      ]
    },
    {
      "e": "H02：診療機会喪失：診断・治療遅延",
      "ids": [
        [
          "A01-1",
          "A02-14"
        ],
        [
          "A03-14",
          "REQ-057"
        ]
      ],
      "csv": [
        [
          "A01-1",
          "A02-14"
        ],
        [
          "A03-14"
        ]
      ]
    },
    {
      "e": "H03：医療中断：身体健康",
      "ids": [
        [
          "REQ-009",
          "REQ-010"
        ],
        [
          "H01-1",
          "H01-2",
          "H01-8",
          "H01-12",
          "H04-1",
          "H06-1",
          "H06-2",
          "H01-3"
        ]
      ],
      "csv": [
        [],
        [
          "H01-1",
          "H01-2",
          "H01-8",
          "H01-12",
          "H04-1",
          "H06-1",
          "H06-2",
          "H01-3"
        ]
      ]
    },
    {
      "e": "H03：社会・医療支援：医療中断",
      "ids": [
        [
          "REQ-013"
        ],
        [
          "REQ-009",
          "REQ-010"
        ]
      ],
      "csv": [
        [
          "REQ-013"
        ],
        []
      ]
    },
    {
      "e": "H03：社会・医療支援：社会的孤立",
      "ids": [
        [
          "REQ-013"
        ],
        [
          "REQ-011",
          "REQ-012"
        ]
      ],
      "csv": [
        [
          "REQ-013"
        ],
        [
          "REQ-011"
        ]
      ]
    },
    {
      "e": "H03：社会的孤立：精神健康",
      "ids": [
        [
          "REQ-011",
          "REQ-012"
        ],
        [
          "H02-3",
          "H02-11"
        ]
      ],
      "csv": [
        [
          "REQ-011"
        ],
        [
          "H02-3",
          "H02-11"
        ]
      ]
    },
    {
      "e": "H03：社会的孤立：身体健康",
      "ids": [
        [
          "REQ-011",
          "REQ-012"
        ],
        [
          "H01-1",
          "H01-2",
          "H01-8",
          "H01-12",
          "H04-1",
          "H06-1",
          "H06-2",
          "H01-3"
        ]
      ],
      "csv": [
        [
          "REQ-011"
        ],
        [
          "H01-1",
          "H01-2",
          "H01-8",
          "H01-12",
          "H04-1",
          "H06-1",
          "H06-2",
          "H01-3"
        ]
      ]
    },
    {
      "e": "H03：経済困窮：社会的孤立",
      "ids": [
        [
          "C05-8"
        ],
        [
          "REQ-011",
          "REQ-012"
        ]
      ],
      "csv": [
        [
          "C05-8"
        ],
        [
          "REQ-011"
        ]
      ]
    },
    {
      "e": "H03：経済困窮：精神健康",
      "ids": [
        [
          "C05-8"
        ],
        [
          "H02-3",
          "H02-11"
        ]
      ],
      "csv": [
        [
          "C05-8"
        ],
        [
          "H02-3",
          "H02-11"
        ]
      ]
    },
    {
      "e": "H03：行動制限：医療中断",
      "ids": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18"
        ],
        [
          "REQ-009",
          "REQ-010"
        ]
      ],
      "csv": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18"
        ],
        []
      ]
    },
    {
      "e": "H03：行動制限：社会的孤立",
      "ids": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18"
        ],
        [
          "REQ-011",
          "REQ-012"
        ]
      ],
      "csv": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18"
        ],
        [
          "REQ-011"
        ]
      ]
    },
    {
      "e": "H04：企業売上：資金繰り",
      "ids": [
        [
          "C04-9"
        ],
        [
          "REQ-017",
          "REQ-018"
        ]
      ],
      "csv": [
        [
          "C04-9"
        ],
        [
          "REQ-017",
          "REQ-018"
        ]
      ]
    },
    {
      "e": "H04：感染不安：消費需要",
      "ids": [
        [
          "REQ-014"
        ],
        [
          "REQ-015",
          "REQ-016"
        ]
      ],
      "csv": [
        [
          "REQ-014"
        ],
        [
          "REQ-015"
        ]
      ]
    },
    {
      "e": "H04：消費需要：企業売上",
      "ids": [
        [
          "REQ-015",
          "REQ-016"
        ],
        [
          "C04-9"
        ]
      ],
      "csv": [
        [
          "REQ-015"
        ],
        [
          "C04-9"
        ]
      ]
    },
    {
      "e": "H04：経済維持策：企業売上",
      "ids": [
        [
          "C03-1"
        ],
        [
          "C04-9"
        ]
      ],
      "csv": [
        [
          "C03-1"
        ],
        [
          "C04-9"
        ]
      ]
    },
    {
      "e": "H04：経済維持策：資金繰り",
      "ids": [
        [
          "C03-1"
        ],
        [
          "REQ-017",
          "REQ-018"
        ]
      ],
      "csv": [
        [
          "C03-1"
        ],
        [
          "REQ-017",
          "REQ-018"
        ]
      ]
    },
    {
      "e": "H04：行動制限：消費需要",
      "ids": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18"
        ],
        [
          "REQ-015",
          "REQ-016"
        ]
      ],
      "csv": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18"
        ],
        [
          "REQ-015"
        ]
      ]
    },
    {
      "e": "H04：資金繰り：企業存続",
      "ids": [
        [
          "REQ-017",
          "REQ-018"
        ],
        [
          "C04-1",
          "C04-4",
          "REQ-058"
        ]
      ],
      "csv": [
        [
          "REQ-017",
          "REQ-018"
        ],
        [
          "C04-1",
          "C04-4"
        ]
      ]
    },
    {
      "e": "H05：世帯所得：生活困窮",
      "ids": [
        [
          "C05-4",
          "C05-9"
        ],
        [
          "C05-8"
        ]
      ],
      "csv": [
        [
          "C05-4",
          "C05-9"
        ],
        [
          "C05-8"
        ]
      ]
    },
    {
      "e": "H05：労働時間：賃金",
      "ids": [
        [
          "REQ-019",
          "REQ-020"
        ],
        [
          "REQ-021"
        ]
      ],
      "csv": [
        [
          "REQ-019"
        ],
        [
          "REQ-021"
        ]
      ]
    },
    {
      "e": "H05：生活支援：世帯所得",
      "ids": [
        [
          "REQ-022",
          "REQ-023"
        ],
        [
          "C05-4",
          "C05-9"
        ]
      ],
      "csv": [
        [],
        [
          "C05-4",
          "C05-9"
        ]
      ]
    },
    {
      "e": "H05：生活支援：生活困窮",
      "ids": [
        [
          "REQ-022",
          "REQ-023"
        ],
        [
          "C05-8"
        ]
      ],
      "csv": [
        [],
        [
          "C05-8"
        ]
      ]
    },
    {
      "e": "H05：経済活動：労働時間",
      "ids": [
        [
          "REQ-065"
        ],
        [
          "REQ-019",
          "REQ-020"
        ]
      ],
      "csv": [
        [],
        [
          "REQ-019"
        ]
      ]
    },
    {
      "e": "H05：経済活動：雇用",
      "ids": [
        [
          "REQ-065"
        ],
        [
          "C02-2",
          "C02-6",
          "C02-15"
        ]
      ],
      "csv": [
        [],
        [
          "C02-2",
          "C02-6",
          "C02-15"
        ]
      ]
    },
    {
      "e": "H05：賃金：世帯所得",
      "ids": [
        [
          "REQ-021"
        ],
        [
          "C05-4",
          "C05-9"
        ]
      ],
      "csv": [
        [
          "REQ-021"
        ],
        [
          "C05-4",
          "C05-9"
        ]
      ]
    },
    {
      "e": "H05：雇用：世帯所得",
      "ids": [
        [
          "C02-2",
          "C02-6",
          "C02-15"
        ],
        [
          "C05-4",
          "C05-9"
        ]
      ],
      "csv": [
        [
          "C02-2",
          "C02-6",
          "C02-15"
        ],
        [
          "C05-4",
          "C05-9"
        ]
      ]
    },
    {
      "e": "H06：制度設計：支援アクセス",
      "ids": [
        [
          "REQ-026",
          "REQ-027",
          "REQ-028",
          "REQ-029"
        ],
        [
          "REQ-030",
          "REQ-031"
        ]
      ],
      "csv": [
        [],
        []
      ]
    },
    {
      "e": "H06：実受給：資金・所得維持",
      "ids": [
        [
          "C03-1"
        ],
        [
          "REQ-032",
          "REQ-033"
        ]
      ],
      "csv": [
        [
          "C03-1"
        ],
        []
      ]
    },
    {
      "e": "H06：支援アクセス：実受給",
      "ids": [
        [
          "REQ-030",
          "REQ-031"
        ],
        [
          "C03-1"
        ]
      ],
      "csv": [
        [],
        [
          "C03-1"
        ]
      ]
    },
    {
      "e": "H06：経済的損失：支援アクセス",
      "ids": [
        [
          "REQ-024",
          "REQ-025"
        ],
        [
          "REQ-030",
          "REQ-031"
        ]
      ],
      "csv": [
        [],
        []
      ]
    },
    {
      "e": "H06：経済的損失：生活・企業転帰",
      "ids": [
        [
          "REQ-024",
          "REQ-025"
        ],
        [
          "C05-8",
          "C04-1",
          "C04-4",
          "C02-2",
          "C02-15"
        ]
      ],
      "csv": [
        [],
        [
          "C05-8",
          "C04-1",
          "C04-4",
          "C02-2",
          "C02-15"
        ]
      ]
    },
    {
      "e": "H06：資金・所得維持：生活・企業転帰",
      "ids": [
        [
          "REQ-032",
          "REQ-033"
        ],
        [
          "C05-8",
          "C04-1",
          "C04-4",
          "C02-2",
          "C02-15"
        ]
      ],
      "csv": [
        [],
        [
          "C05-8",
          "C04-1",
          "C04-4",
          "C02-2",
          "C02-15"
        ]
      ]
    },
    {
      "e": "H07：代替学習支援：学習機会",
      "ids": [
        [
          "REQ-034",
          "REQ-035"
        ],
        [
          "REQ-036",
          "REQ-037",
          "REQ-038"
        ]
      ],
      "csv": [
        [],
        []
      ]
    },
    {
      "e": "H07：学習機会：学力・教育機会",
      "ids": [
        [
          "REQ-036",
          "REQ-037",
          "REQ-038"
        ],
        [
          "C01-1",
          "C01-12",
          "C01-16"
        ]
      ],
      "csv": [
        [],
        [
          "C01-1",
          "C01-12",
          "C01-16"
        ]
      ]
    },
    {
      "e": "H07：実休校：学習機会",
      "ids": [
        [
          "C01-9"
        ],
        [
          "REQ-036",
          "REQ-037",
          "REQ-038"
        ]
      ],
      "csv": [
        [
          "C01-9"
        ],
        []
      ]
    },
    {
      "e": "H07：実休校：生活・交流環境",
      "ids": [
        [
          "C01-9"
        ],
        [
          "H03-7",
          "C07-9"
        ]
      ],
      "csv": [
        [
          "C01-9"
        ],
        [
          "H03-7",
          "C07-9"
        ]
      ]
    },
    {
      "e": "H07：家庭資源：学習機会",
      "ids": [
        [
          "C05-4"
        ],
        [
          "REQ-036",
          "REQ-037",
          "REQ-038"
        ]
      ],
      "csv": [
        [
          "C05-4"
        ],
        []
      ]
    },
    {
      "e": "H07：家庭資源：生活・交流環境",
      "ids": [
        [
          "C05-4"
        ],
        [
          "H03-7",
          "C07-9"
        ]
      ],
      "csv": [
        [
          "C05-4"
        ],
        [
          "H03-7",
          "C07-9"
        ]
      ]
    },
    {
      "e": "H07：生活・交流環境：児童健康・発達",
      "ids": [
        [
          "H03-7",
          "C07-9"
        ],
        [
          "H03-1",
          "H03-16",
          "REQ-064"
        ]
      ],
      "csv": [
        [
          "H03-7",
          "C07-9"
        ],
        [
          "H03-1",
          "H03-16"
        ]
      ]
    },
    {
      "e": "H07：生活・交流環境：学力・教育機会",
      "ids": [
        [
          "H03-7",
          "C07-9"
        ],
        [
          "C01-1",
          "C01-12",
          "C01-16"
        ]
      ],
      "csv": [
        [
          "H03-7",
          "C07-9"
        ],
        [
          "C01-1",
          "C01-12",
          "C01-16"
        ]
      ]
    },
    {
      "e": "H08：予防協力：健康・権利",
      "ids": [
        [
          "REQ-044",
          "REQ-045"
        ],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ],
      "csv": [
        [
          "REQ-044"
        ],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ]
    },
    {
      "e": "H08：差別・排除：健康・権利",
      "ids": [
        [
          "B02-9"
        ],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ],
      "csv": [
        [
          "B02-9"
        ],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ]
    },
    {
      "e": "H08：差別・排除：申告忌避",
      "ids": [
        [
          "B02-9"
        ],
        [
          "REQ-046",
          "REQ-047"
        ]
      ],
      "csv": [
        [
          "B02-9"
        ],
        []
      ]
    },
    {
      "e": "H08：差別・排除：社会的孤立",
      "ids": [
        [
          "B02-9"
        ],
        [
          "REQ-011",
          "REQ-012"
        ]
      ],
      "csv": [
        [
          "B02-9"
        ],
        [
          "REQ-011"
        ]
      ]
    },
    {
      "e": "H08：感染不安：予防協力",
      "ids": [
        [
          "REQ-014"
        ],
        [
          "REQ-044",
          "REQ-045"
        ]
      ],
      "csv": [
        [
          "REQ-014"
        ],
        [
          "REQ-044"
        ]
      ]
    },
    {
      "e": "H08：感染不安：差別・排除",
      "ids": [
        [
          "REQ-014"
        ],
        [
          "B02-9"
        ]
      ],
      "csv": [
        [
          "REQ-014"
        ],
        [
          "B02-9"
        ]
      ]
    },
    {
      "e": "H08：申告忌避：健康・権利",
      "ids": [
        [
          "REQ-046",
          "REQ-047"
        ],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ],
      "csv": [
        [],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ]
    },
    {
      "e": "H08：社会的信頼：予防協力",
      "ids": [
        [
          "REQ-041",
          "REQ-042",
          "REQ-043"
        ],
        [
          "REQ-044",
          "REQ-045"
        ]
      ],
      "csv": [
        [],
        [
          "REQ-044"
        ]
      ]
    },
    {
      "e": "H08：社会的信頼：社会的孤立",
      "ids": [
        [
          "REQ-041",
          "REQ-042",
          "REQ-043"
        ],
        [
          "REQ-011",
          "REQ-012"
        ]
      ],
      "csv": [
        [],
        [
          "REQ-011"
        ]
      ]
    },
    {
      "e": "H08：社会的孤立：健康・権利",
      "ids": [
        [
          "REQ-011",
          "REQ-012"
        ],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ],
      "csv": [
        [
          "REQ-011"
        ],
        [
          "A02-14",
          "H01-1",
          "H02-3",
          "H02-11",
          "B02-9",
          "B02-6",
          "B03-9"
        ]
      ]
    },
    {
      "e": "H08：社会規範：予防協力",
      "ids": [
        [
          "REQ-039",
          "REQ-040"
        ],
        [
          "REQ-044",
          "REQ-045"
        ]
      ],
      "csv": [
        [
          "REQ-039"
        ],
        [
          "REQ-044"
        ]
      ]
    },
    {
      "e": "H08：社会規範：差別・排除",
      "ids": [
        [
          "REQ-039",
          "REQ-040"
        ],
        [
          "B02-9"
        ]
      ],
      "csv": [
        [
          "REQ-039"
        ],
        [
          "B02-9"
        ]
      ]
    },
    {
      "e": "H09：交流・参加機会：自己決定・権利",
      "ids": [
        [
          "C07-9",
          "REQ-059"
        ],
        [
          "B02-6",
          "B03-9",
          "REQ-060"
        ]
      ],
      "csv": [
        [
          "C07-9"
        ],
        [
          "B02-6",
          "B03-9"
        ]
      ]
    },
    {
      "e": "H09：例外・支援措置：交流・参加機会",
      "ids": [
        [
          "P01-23",
          "B02-4",
          "B02-12",
          "B01-11"
        ],
        [
          "C07-9",
          "REQ-059"
        ]
      ],
      "csv": [
        [
          "P01-23",
          "B02-4",
          "B02-12",
          "B01-11"
        ],
        [
          "C07-9"
        ]
      ]
    },
    {
      "e": "H09：例外・支援措置：医療者安全・健康",
      "ids": [
        [
          "P01-23",
          "B02-4",
          "B02-12",
          "B01-11"
        ],
        [
          "B01-7",
          "REQ-061"
        ]
      ],
      "csv": [
        [
          "P01-23",
          "B02-4",
          "B02-12",
          "B01-11"
        ],
        [
          "B01-7"
        ]
      ]
    },
    {
      "e": "H09：例外・支援措置：自己決定・権利",
      "ids": [
        [
          "P01-23",
          "B02-4",
          "B02-12",
          "B01-11"
        ],
        [
          "B02-6",
          "B03-9",
          "REQ-060"
        ]
      ],
      "csv": [
        [
          "P01-23",
          "B02-4",
          "B02-12",
          "B01-11"
        ],
        [
          "B02-6",
          "B03-9"
        ]
      ]
    },
    {
      "e": "H09：医療逼迫：医療者安全・健康",
      "ids": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "B01-7",
          "REQ-061"
        ]
      ],
      "csv": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "B01-7"
        ]
      ]
    },
    {
      "e": "H09：医療逼迫：資源配分",
      "ids": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "B03-1",
          "B03-10"
        ]
      ],
      "csv": [
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ],
        [
          "B03-1",
          "B03-10"
        ]
      ]
    },
    {
      "e": "H09：感染状況：医療逼迫",
      "ids": [
        [
          "E00-1"
        ],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ],
      "csv": [
        [
          "E00-1"
        ],
        [
          "A01-1",
          "DERIVED-BED-OCCUPANCY",
          "A04-1"
        ]
      ]
    },
    {
      "e": "H09：感染状況：面会・隔離制限",
      "ids": [
        [
          "E00-1"
        ],
        [
          "P01-18",
          "B02-1",
          "B02-11"
        ]
      ],
      "csv": [
        [
          "E00-1"
        ],
        [
          "P01-18",
          "B02-1",
          "B02-11"
        ]
      ]
    },
    {
      "e": "H09：資源配分：自己決定・権利",
      "ids": [
        [
          "B03-1",
          "B03-10"
        ],
        [
          "B02-6",
          "B03-9",
          "REQ-060"
        ]
      ],
      "csv": [
        [
          "B03-1",
          "B03-10"
        ],
        [
          "B02-6",
          "B03-9"
        ]
      ]
    },
    {
      "e": "H09：面会・隔離制限：交流・参加機会",
      "ids": [
        [
          "P01-18",
          "B02-1",
          "B02-11"
        ],
        [
          "C07-9",
          "REQ-059"
        ]
      ],
      "csv": [
        [
          "P01-18",
          "B02-1",
          "B02-11"
        ],
        [
          "C07-9"
        ]
      ]
    },
    {
      "e": "H10：H01–09損失：持続・回復",
      "ids": [
        [],
        [
          "REQ-048"
        ]
      ],
      "csv": [
        [],
        []
      ]
    },
    {
      "e": "H10：事前流行：H01–09便益",
      "ids": [
        [
          "E00-1",
          "E00-7"
        ],
        []
      ],
      "csv": [
        [
          "E00-1",
          "E00-7"
        ],
        []
      ]
    },
    {
      "e": "H10：事前流行：H01–09損失",
      "ids": [
        [
          "E00-1",
          "E00-7"
        ],
        []
      ],
      "csv": [
        [
          "E00-1",
          "E00-7"
        ],
        []
      ]
    },
    {
      "e": "H10：事前流行：政策選択",
      "ids": [
        [
          "E00-1",
          "E00-7"
        ],
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22"
        ]
      ],
      "csv": [
        [
          "E00-1",
          "E00-7"
        ],
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22"
        ]
      ]
    },
    {
      "e": "H10：支援・例外：H01–09便益",
      "ids": [
        [
          "P01-23",
          "C03-1",
          "B02-4",
          "B02-12"
        ],
        []
      ],
      "csv": [
        [
          "P01-23",
          "C03-1",
          "B02-4",
          "B02-12"
        ],
        []
      ]
    },
    {
      "e": "H10：支援・例外：H01–09損失",
      "ids": [
        [
          "P01-23",
          "C03-1",
          "B02-4",
          "B02-12"
        ],
        []
      ],
      "csv": [
        [
          "P01-23",
          "C03-1",
          "B02-4",
          "B02-12"
        ],
        []
      ]
    },
    {
      "e": "H10：政策選択：H01–09便益",
      "ids": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22"
        ],
        []
      ],
      "csv": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22"
        ],
        []
      ]
    },
    {
      "e": "H10：政策選択：H01–09損失",
      "ids": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22"
        ],
        []
      ],
      "csv": [
        [
          "P01-2",
          "P01-6",
          "P01-7",
          "P01-8",
          "P01-10",
          "P01-12",
          "P01-18",
          "P01-20",
          "P01-22"
        ],
        []
      ]
    },
    {
      "e": "H10：集団属性：H01–09便益",
      "ids": [
        [
          "A05-1",
          "A05-2",
          "X01-1",
          "X01-3",
          "X01-4",
          "X01-5",
          "X01-12",
          "X01-13",
          "REQ-062",
          "REQ-063"
        ],
        []
      ],
      "csv": [
        [
          "A05-1",
          "A05-2",
          "X01-1",
          "X01-3",
          "X01-4",
          "X01-5",
          "X01-12",
          "X01-13"
        ],
        []
      ]
    },
    {
      "e": "H10：集団属性：H01–09損失",
      "ids": [
        [
          "A05-1",
          "A05-2",
          "X01-1",
          "X01-3",
          "X01-4",
          "X01-5",
          "X01-12",
          "X01-13",
          "REQ-062",
          "REQ-063"
        ],
        []
      ],
      "csv": [
        [
          "A05-1",
          "A05-2",
          "X01-1",
          "X01-3",
          "X01-4",
          "X01-5",
          "X01-12",
          "X01-13"
        ],
        []
      ]
    }
  ]
}
```


## 第203段階：既存成果再照合
記録日時：2026-12-18 22:59:12 JST
第202段階の未充足33関係を再分類。13 CSV本体のヘッダ・先頭2行・物理行数を再取得確認。原典全数照合・分析許可変更なし。分類は候補であり、異なる母集団の結合を許可しない。
H10第173段階の52転帰IDのうち40に専用URLあり。8関係の再利用登録を確認、回復指標REQ048未算出。専用URL基準51/84は不変、再利用込み59/84。追加CSVの参照は本正本に保持し、代理を直接変数の専用URL欄に誤登録しない。
参照CSV（data/analysis_ready/）：H05_QUARTERLY_GDP_HOURS_WAGE_JOIN_20261218.csv (32), H05_GDP_LEVEL_EMPLOYMENT_WAGE_INCOME_POVERTY_YEAR_JOIN_20261218.csv (7), H03_CARE_ACCESS_DISEASE_WORSENING_OR_20261218.csv (28), H03_CORONAWORK_SOCIAL_SUPPORT_INTERRUPTION_OR_20261218.csv (5), H06_SUPPORT_ACCESS_SURVEY_PUBLISHED_20261218.csv (96), H06_SINGLE_MOTHER_FINANCIAL_OUTCOMES_PUBLISHED_20261218.csv (108), H06_FIRM_SUPPORT_PSM_DID_PUBLISHED_20261218.csv (40), H07_HOME_LEARNING_PROVIDER_SURVEY_20261218.csv (13), H07_OUT_OF_SCHOOL_STUDY_TIME_2021_2025_20261218.csv (60), H07_COMPARABLE_ACHIEVEMENT_STUDYTIME_PUBLISHED_20261218.csv (73), H07_POVERTY_HOUSEHOLD_STUDYTIME_CROSSTABS_20261217.csv (84), H08_DISCLOSURE_RELUCTANCE_PUBLISHED_20261218.csv (6), H05_H06_HOUSEHOLD_CASH_BENEFIT_PUBLISHED_20261218.csv (13)。合計565物理データ行。H05支援は受給率分母不足、H06制度設計・損失別アクセス未充足、H07学校外学習・提供者割合は代理、H08仮想申告忌避は実経験でない。H05 GDP結合は全国集計、H03/H06公表推計は個票でない。
分類集計：{"未充足":9,"公表関連":3,"限定代理":8,"結合候補":2,"公表集計":3,"再利用登録":8}
関係別：[{"edge":"H02：医療需要：医療逼迫","status":"未充足"},{"edge":"H02：受診控え：診療機会喪失","status":"未充足"},{"edge":"H02：感染規模：医療需要","status":"未充足"},{"edge":"H03：医療中断：身体健康","status":"公表関連"},{"edge":"H03：社会・医療支援：医療中断","status":"公表関連"},{"edge":"H03：行動制限：医療中断","status":"未充足"},{"edge":"H05：生活支援：世帯所得","status":"限定代理"},{"edge":"H05：生活支援：生活困窮","status":"限定代理"},{"edge":"H05：経済活動：労働時間","status":"結合候補"},{"edge":"H05：経済活動：雇用","status":"結合候補"},{"edge":"H06：制度設計：支援アクセス","status":"未充足"},{"edge":"H06：実受給：資金・所得維持","status":"限定代理"},{"edge":"H06：支援アクセス：実受給","status":"公表集計"},{"edge":"H06：経済的損失：支援アクセス","status":"未充足"},{"edge":"H06：経済的損失：生活・企業転帰","status":"限定代理"},{"edge":"H06：資金・所得維持：生活・企業転帰","status":"公表関連"},{"edge":"H07：代替学習支援：学習機会","status":"限定代理"},{"edge":"H07：学習機会：学力・教育機会","status":"公表集計"},{"edge":"H07：実休校：学習機会","status":"限定代理"},{"edge":"H07：家庭資源：学習機会","status":"公表集計"},{"edge":"H08：差別・排除：申告忌避","status":"限定代理"},{"edge":"H08：申告忌避：健康・権利","status":"限定代理"},{"edge":"H08：社会的信頼：予防協力","status":"未充足"},{"edge":"H08：社会的信頼：社会的孤立","status":"未充足"},{"edge":"H10：H01–09損失：持続・回復","status":"未充足"},{"edge":"H10：事前流行：H01–09便益","status":"再利用登録"},{"edge":"H10：事前流行：H01–09損失","status":"再利用登録"},{"edge":"H10：支援・例外：H01–09便益","status":"再利用登録"},{"edge":"H10：支援・例外：H01–09損失","status":"再利用登録"},{"edge":"H10：政策選択：H01–09便益","status":"再利用登録"},{"edge":"H10：政策選択：H01–09損失","status":"再利用登録"},{"edge":"H10：集団属性：H01–09便益","status":"再利用登録"},{"edge":"H10：集団属性：H01–09損失","status":"再利用登録"}]
次段階：未充足の終了判定と既存直接データの結合条件確認。S段階・分析許可不変。新規台帳なし。


## 第204段階：残存9関係の終了条件判定
記録日時：2026-12-18 23:01:06 JST
第203段階13 CSVの記載行数を再集計：32+7+28+5+96+108+40+13+60+73+84+6+13=565。645は誤記。関係数不変。
必要変数管理正本を再取得し、既存記録に基づく暫定判定を実施。新規原典探索・数値取得・分析許可変更なし。
- H02 感染規模→医療需要｜追加取得｜REQ005/006｜要請数の地域時点別原典。実入院・出動は代理のみ
- H02 医療需要→医療逼迫｜追加取得｜REQ005/006,A01-1｜同地域同週の要請分母と逼迫指標。前関係と共通取得
- H02 受診控え→診療機会喪失｜限定証拠候補｜REQ007/008,A02-14｜胃がん検診コホートと既存受診不能割合の別母集団結合禁止。同一調査内関連のみ
- H03 行動制限→医療中断｜追加取得｜REQ009/010,P01-6/7｜流行規模と政策曝露を区別。地域時点別中断または同一調査内政策曝露が必要
- H06 制度設計→支援アクセス｜限定証拠候補｜REQ026-031｜制度要領と制度別認知・申請の対象・時期一致を確認。制度間比較は交絡あり
- H06 経済的損失→支援アクセス｜限定証拠候補｜REQ024/025/030/031｜既存JILPT生活破綻リスク別申請集計は代理候補。適格者分母と同一主体損失なし
- H08 社会的信頼→予防協力｜公表関連候補｜REQ042/044｜既存JACSIS記録83.8/79.5%、差4.3pp CI2.4–6.2、原典再照合と抽出必要
- H08 社会的信頼→社会的孤立｜追加取得｜REQ041-043/011/012｜同一標本の信頼と孤立尺度が必要。別調査の平均結合禁止
- H10 損失→持続・回復｜派生候補｜REQ048,P01-6/7｜解除前4週・後4/8/12週、同地域同転帰、再宣言・欠測・制度変更確認。因果推定でない
集計：追加取得4、限定証拠候補3、公表関連候補1、派生候補1。いずれも未充足9のまま。取得不能の断定ではなく、追加探索終了時に直接定義・共通母集団・共通時点・数値出典のいずれか不足なら限界として記録し、仮説否定とはしない。優先順は既存JACSIS原典再照合、REQ048派生入力確認、H02共通要請数探索、残り。第205段階はJACSIS及び回復指標入力の確認。新規台帳なし。

## 第205段階：政府信頼公表値と回復入力確認
記録日時：2026-12-18 23:03:03 JST
Gotanda et al. 2021 DOI 10.1007/s11606-021-06959-3、PubMed https://pubmed.ncbi.nlm.nih.gov/34159544/ および原著Table2/3 https://pmc.ncbi.nlm.nih.gov/articles/PMC8218973/pdf/#page=6 の検索取得本文で確認。25482人、高10572低14910、合成83.8/79.5、差4.3pp CI2.4–6.2。自己申告9項目合成、横断、因果不可。確認できた完全な3転帰のみ保存（マスク差は公表丸め値を保持）。data/analysis_ready/H08_GOVERNMENT_TRUST_PREVENTIVE_SCORE_PUBLISHED_20261218.csv commit=705019a826408486b6d9e7e18545c67b83a07c59 blob=7fc0a855ca0918bb5b4476c67568e2fc5db8e14e readback=true。H08-E05公表関連候補へ、候補充足76/84、未充足8（分析許可なし）。
H10入力：P01-6/7全177行解析、解除境界内訳={"P01-6:release_decision_boundary:unknown":47,"P01-6:inclusive:known":41,"P01-7:inclusive:known":89}。全国月次自殺36行は県別週次結合不可、県別日次外出抑制・陽性7755行は2020-01-16～06-28のみ、外出抑制は代理、陽性は疫学転帰であり損失と同一視しない。損失回復の実算出なし。次段階は県別週次/月次損失転帰の探索と解除境界感度設計。S・分析許可不変。

## 第206段階：FDMA解除後回復候補
2026-12-18 23:04:38 JST。入力Blob c7cf1ac73e5029c6bbb7d9e90396e12f50976cea/3fdbea4e2e6090d601929e89d7450a159b3a844c/6a0e4939062bf79d8f9232d288e9530131242754。177期間中非適用初日明記130件×3窓=390。解除前完全4週、解除後最初の完全月曜週から4/8/12週、他政策重複・基準期間の政策外・欠測・消防本部数変化を除外。{"4":{"COMPLETE":74,"OTHER_POLICY":42,"BASELINE_OUTSIDE_POLICY":14},"8":{"COMPLETE":64,"OTHER_POLICY":52,"BASELINE_OUTSIDE_POLICY":14},"12":{"COMPLETE":58,"OTHER_POLICY":58,"BASELINE_OUTSIDE_POLICY":14}}。差は後平均−前平均、季節調整なし、消防本部同一性は既存固定集合に依存、因果不可。data/analysis_ready/H10_FDMA_POST_POLICY_RECOVERY_CANDIDATE_20261218.csv commit=fcc5d732af756668a6bf71d2219cd15160be67ac blob=47eab69bfdf2b0ea64e4b6990ea9e2ff984a7ca0 readback=true。REQ042/044/048台帳更新=9bdce858b24dcebdbe3a3137cb399d21bb88ef10。S・分析許可変更なし、84関係の再集計保留。


## 第207段階：FDMA回復指標独立数値照合
記録日時：2026-12-18 23:05 JST（分精度）。候補CSV blob=47eab69bfdf2b0ea64e4b6990ea9e2ff984a7ca0、入力週次CSV blob=6a0e4939062bf79d8f9232d288e9530131242754。390行・期間ID×窓の重複0。COMPLETE196組の差分196/196一致、入力5922行から完全週の前後平均を独立再計算し392/392値一致、欠測0。不一致0。4/8/12週の減少・不変・増加は58/3/13、52/3/9、49/0/9、平均差は-32.483108108108105/-36.833984375/-42.72701149425287。窓間標本重複あり、季節・流行未調整、因果不可。政策重複除外の独立検証、境界不確定47期間の感度分析、他転帰拡張は未実施。H10-E10は限定的な回復代理候補として数値再現性PASS、正式84関係再集計・S・分析許可は変更なし。工程完了数は据置。


## 第208段階：回復比較条件・共通標本・境界感度
記録日時：2026-12-18 JST（日精度、時刻未確認）。RESEARCH_INDEX、最上位計画、必要変数管理正本、引継ぎ正本を確認。政策177件の既存統一CSV（P01-6 blob=c7cf1ac73e5029c6bbb7d9e90396e12f50976cea、P01-7 blob=3fdbea4e2e6090d601929e89d7450a159b3a844c）から除外条件を独立計算。重複政策優先分類一致=390/390、両除外条件該当=87、不一致=[]。基準期間優先では87件の除外理由が異なるが、適格判定は別途確認。2020年境界不確定47期間×3窓×2仮定=282、各仮定で基準期間外114、入力欠測27、算出0。仮定は解除決定日当日/翌日で真の境界を確定しない。共通58期間の4/8/12週平均差=-38.60344827586207/-40.42456896551724/-42.72701149425287、減少/不変/増加45/2/11、49/2/7、49/0/9。累積平均、独立標本ではない、因果不可。健康経済拡張未実施、S・分析許可不変。取得打切り206、結合211、分析216、図表219、論文222の既存目標を維持。


## 第209段階：回復候補の限定充足・結合制約
記録日時：2026-12-18T23:10:03.928+09:00
第209段階：H10-E10はFDMA回復代理候補として限定充足。第205段階76/84から差分77/84、未充足7（全84独立再集計ではない）。健康・経済拡張は既存管理CSVの粒度確認で全国月次・年次、個別調査が中心、県別政策窓に直接結合不可。H01-11は感染後3/12/24月で政策解除回復とは別。全国政策厳格度との月次結合は別設計。取得打切り方針維持。S・分析許可不変。Notion進捗ページは第53段階までの記載を確認、GitHub正本を優先。


## 第210段階：正式84関係の登録再集計・取得終了判定
記録日時：2026-12-18T23:11:25.892+09:00
仮説正本の関係行から84件抽出、第202段階JSONの84件と全件一致、重複0、未分類0。第203段階分類に205・209の更新を適用。専用URL51、公表関連4、限定代理9、結合候補2、公表集計3、再利用8、未充足7。仮説別充足/全数 H01 8/8,H02 3/6,H03 8/9,H04 7/7,H05 8/8,H06 4/6,H07 8/8,H08 11/12,H09 10/10,H10 10/10。77/84は登録候補であり独立原典監査・実結合・分析許可ではない。
取得終了判定：H02感染規模→医療需要、医療需要→医療逼迫は要請分母不足、受診控え→診療機会喪失は同一母集団不足。H03行動制限→医療中断は政策曝露対応不足。H06制度設計→支援アクセス、経済的損失→支援アクセスは適格分母・同一主体不足。H08社会的信頼→社会的孤立は同一標本不足。第206段階打切り方針に従い未充足のまま今回の研究の限界として扱う。不存在・仮説否定とはしない。第211段階では既存結合CSVを対象に独自観測・公表推計・代理・再利用を区別し分析入力を確定する。今回新規実数値結合・分析許可変更なし。新規台帳なし。


## 第211段階：分析入力の選別（第1バッチ）
記録日時：2026-12-18T23:12:31.777+09:00
analysis_ready直下のH番号付き非圧縮CSVをファイル名で暫定分類（関係数ではない）：{"H01":{"total":26,"published":0,"candidate":24,"other":2},"H02":{"total":5,"published":1,"candidate":2,"other":2},"H03":{"total":11,"published":3,"candidate":1,"other":7},"H04":{"total":28,"published":1,"candidate":14,"other":13},"H05":{"total":22,"published":2,"candidate":15,"other":5},"H06":{"total":6,"published":3,"candidate":0,"other":3},"H07":{"total":10,"published":4,"candidate":0,"other":6},"H08":{"total":4,"published":4,"candidate":0,"other":0},"H10":{"total":1,"published":0,"candidate":1,"other":0}}。
優先9ファイルの本体取得結果（rowsはヘッダー除外物理行数、CSV論理行数の保証なし）：
```json
[
  {
    "path": "data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv",
    "sha": "0dae8df9d72180557741ebf540c9a326896b55c2",
    "rows": 126,
    "header": "week_start,week_end,days,reporting_fire_departments,nonmissing_fire_departments,stringency_mean,google_national_residential_pct_change_mean,new_positive_reports_sum,severe_daily_mean,death_report_increment_sum,transport_difficulty_52_departments_sum,positive_report_regime,quality,analysis_permission,prior_week_positive_reports,vrs_observed_days,vrs_first_week_sum,vrs_second_week_sum,vrs_third_week_sum,vrs_prior_week_second_sum,vrs_prior_week_third_sum,variant_original_week,sequenced_sample_count,dominant_exact_lineage,dominant_exact_lineage_share,observed_lineage_count,lineage_hhi,variant_week_status,alpha_count,beta_count,gamma_count,delta_count,omicron_count,other_count,recombinant_count,unknown_count,alpha_share,beta_share,gamma_share,delta_share,omicron_share,other_share,recombinant_share,unknown_share,season_sin,season_cos,prior_2week_positive_reports,prior_3week_positive_reports,prior_4week_positive_reports,prior_4week_positive_mean,week_index",
    "sample": "2020-05-11,2020-05-17,7,52,52,43.51714285714286,12.571428571428571,408,226.85714285714286,122,1196,PRE_20220926,HOLD_MIRROR_FDMA_UNVERIFIED,NOT_AUTHORIZED,,0,,,,,,2020-20(w),70,B.1.1,0.9571428571428572,4,0.9167346938775511,HOLD_WEEK_CONVENTION_UNVERIFIED,0,0,0,0,1,69,0,0,0,0,0,0,0.014285714285714285,0.9857142857142858,0,0,0.7758295771442586,-0.6309425229196086,,,,,0"
  },
  {
    "path": "data/analysis_ready/H02_GMIS_FDMA_PREFECTURE_COMMON_NUMERIC_20261217.csv",
    "sha": "0b53fec40aaf9b0f42f589cd28fe26e0e83b1f89",
    "rows": 1933,
    "header": "snapshot_date,week_start,week_end,prefecture,prefecture_code,fdma_week_observed,fdma_selected_hq_expected,fdma_selected_hq_rows,fdma_selected_hq_numeric,fdma_selected_hq_weekly_count,fdma_missing_reason,fdma_hq_names,fdma_source_locators,gmis_reported_inpatients,gmis_reported_ready_beds,gmis_reported_ratio_pct,gmis_missing_reason,gmis_definition,gmis_source_url,gmis_source_locator,scope,quality,analysis_permission,recorded_jst",
    "sample": "2021-12-01,2021-11-29,2021-12-05,北海道,01000,True,1,1,1,57,,札幌市消防局,搬送困難事案（今回）!CM6; input CSV record 4612,45,1210,3.71900826446281,,UNVERIFIED:GMIS-reported-batch07,https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/RH10_GMIS_REPORTED_BED_OCCUPANCY_BATCH07_20261216.csv,input CSV record 1,selected FDMA headquarters within prefecture; G-MIS reporting facilities snapshot; different populations; no daily interpolation,HOLD,NOT_AUTHORI"
  },
  {
    "path": "data/analysis_ready/H03_POVERTY_SUICIDE_INCOME_CALENDAR_YEAR_JOIN_20261217.csv",
    "sha": "a381ddf2f4f3260cc138e2e9160193989c1d56a1",
    "rows": 2,
    "header": "income_calendar_year,region_code,relative_poverty_new_pct,relative_poverty_old_pct,poverty_old_missing_reason,poverty_new_locator,poverty_old_locator,suicide_deaths_NPA_total,suicide_source,suicide_locator,prior_join_path,prior_join_blob,scope,quality,analysis_permission,recorded_jst",
    "sample": "2018,00000,15.7,15.4,,0002042989; input CSV record 109; field value_raw,0002042989; input CSV record 100; field value_raw,20840,https://www.mhlw.go.jp/content/11907000/001536781.pdf；https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/h02_npa_suicide_annual_final_2017_2024_24_published_cells_20261203.csv,保存CSV行5; input CSV record 4,data/analysis_ready/H05_GDP_EMPLOYMENT_WAGE_INCOME_POVERTY_YEAR_JOIN_20261217.csv,311b3e7bf5d8a36802e"
  },
  {
    "path": "data/analysis_ready/H04_EXTENDED_FIVE_VARIABLE_MONTHLY_CANDIDATE_20261218.csv",
    "sha": "601ef1d317de83ce4866eccf05dee23a188c77a2",
    "rows": 48,
    "header": "month,calendar_days,real_consumption_yoy_pct,nominal_household_jpy,consumption_vintage,policy_days,stringency_mean,cases_days,cases_sum,reporting_regime,restaurant_sales_million_jpy,prior_year_sales_million_jpy,sales_yoy_pct,restaurant_bankruptcies,four_coverage,five_coverage,source_status,analysis_permission,recorded_jst,bankruptcy_debt_million_jpy,new_bankruptcy_source,extension_recorded_jst",
    "sample": "2020-01,31,-3.9,,EARLIER_RELEASE_NOT_RECHECKED,31,2.2419354838709684,16,,PRE_CHANGE,2035660,2020800,0.7353523357086278,75,PARTIAL,PARTIAL,SOURCE_REVALIDATION_PENDING,NOT_AUTHORIZED,2026-12-18T10:09:00.073+09:00,,,2026-12-18T10:37:51.873+09:00"
  },
  {
    "path": "data/analysis_ready/H05_MONTHLY_ECONOMY_EMPLOYMENT_WAGE_CANDIDATE_20261218.csv",
    "sha": "6f6ad30d5de8befbeb1fdb5bc30c95939700c5e3",
    "rows": 48,
    "header": "month,stringency_mean,cases_sum,real_consumption_yoy_pct,restaurant_sales_yoy_pct,restaurant_bankruptcies,real_wage_index,unemployment_rate_pct,labour_force_10000,employment_10000,unemployed_10000,reporting_regime,wage_source_id,count_source_id,rate_source_id,source_status,analysis_permission,recorded_jst",
    "sample": "2020-01,2.2419354838709684,,-3.9,0.7353523357086278,75,86.0,2.3,6875,6716,160,PRE_CHANGE,000032189777,0003005798,0003005865,SOURCE_REVALIDATION_PENDING,NOT_AUTHORIZED,2026-12-18T11:11:37.834+09:00"
  },
  {
    "path": "data/analysis_ready/H06_FIRM_SUPPORT_PSM_DID_PUBLISHED_20261218.csv",
    "sha": "de09eeedca7afef9a072dc4d95eb6526dd61ccd1",
    "rows": 40,
    "header": "scheme,outcome,effect,se,nob,significance_stars,unit,start_year,end_year,method,source_table,source_url,analysis_permission,recorded_jst",
    "sample": "GovLoan,dCashRatio,0.020,0.009,893,2,ratio,2019,2021,PSM_DID,DP22-5_Table6,https://risk.ier.hit-u.ac.jp/English/dp22-5_rcesr.pdf#page=47,NOT_AUTHORIZED,2026-12-18 22:54:24 JST"
  },
  {
    "path": "data/analysis_ready/H07_PARENT_SES_SCORE_CROSSTAB_EXTENSION_20261217.csv",
    "sha": "4a0901d9f8e90421f04c21877acdea8a0e3bebf7",
    "rows": 66,
    "header": "survey_year,school_stage,group_variable,group_category,subject,mean_standardized_score,standard_error,source_url,source_locator,analysis_permission,recorded_jst",
    "sample": "2013,junior_high,parent_graduates,0,Japanese,47.64,.17,https://www.mext.go.jp/content/20230601-mxt_chousa02-000029720-1.pdf,PDF page 11 table 1.4,NOT_AUTHORIZED,2026-12-17T20:59:41.382+09:00"
  },
  {
    "path": "data/analysis_ready/H08_GOVERNMENT_TRUST_PREVENTIVE_SCORE_PUBLISHED_20261218.csv",
    "sha": "7fc0a855ca0918bb5b4476c67568e2fc5db8e14e",
    "rows": 3,
    "header": "outcome,sample_n,high_n,low_n,high_adjusted_pct,high_ci_lower,high_ci_upper,low_adjusted_pct,low_ci_lower,low_ci_upper,difference_pp,difference_ci_lower,difference_ci_upper,p_unadjusted,p_adjusted,source_url,source_location,analysis_permission,recorded_jst",
    "sample": "composite_score,25482,10572,14910,83.8,82.7,84.9,79.5,78.7,80.3,4.3,2.4,6.2,<0.001,NA,https://pmc.ncbi.nlm.nih.gov/articles/PMC8218973/pdf/#page=6,Table 3 p3476,NOT_AUTHORIZED,2026-12-18 23:03:03 JST"
  },
  {
    "path": "data/analysis_ready/H10_FDMA_POST_POLICY_RECOVERY_CANDIDATE_20261218.csv",
    "sha": "47eab69bfdf2b0ea64e4b6990ea9e2ff984a7ca0",
    "rows": 390,
    "header": "interval_id,policy_id,prefecture_code,first_non_designation,post_weeks,pre4_mean,post_mean,change_count,window_status,analysis_permission,recorded_jst",
    "sample": "P048,P01-6,24,2021-10-01,4,1,0.75,-0.25,COMPLETE,NOT_AUTHORIZED,2026-12-18 23:04:38 JST"
  }
]
```
公表推計は独自観測と混合しない。候補・代理・旧版の名称だけで分析許可を変更しない。H09及び他の既存結合、84関係への対応付け、全数値・キー検証は残る。新規結合なし、取得再開なし、新規台帳なし。第211段階は未完了。


## 第212段階：H09既存入力の実体確認
記録日時：2026-12-18T23:14:12.613+09:00
正式H09 10関係を仮説正本から確認。統一CSV13本（P01-18/23,B02-1/11/4/12,B01-11,C07-9,B02-6,B03-9,B03-1/10,B01-7）全575物理データ行、各27列を確認。B02-4/12は同一観測と明記、重複分析禁止。P01-23/B02-11/B03-1は定性、B03-9は公表OR、C07-9は文化参加代理、B02-6単施設、B01-7回顧調査。E01制度記述、E02既存H01週次再利用候補、E03/04/05/06/07/08/09/10は共通観測キー未確認・公表集計又は定性証拠に限定。E02入力 data/analysis_ready/H01_GOOGLE_MOBILITY_FDMA_PREFECTURE_WEEK_CANDIDATE_20261218.csv blob=6a0e4939062bf79d8f9232d288e9530131242754、地域週キー5922、数値対暫定集計：制度変更前5827/5828、移行週47/47、変更後47/47。分析許可変更なし。正式84関係の候補登録77/84据置。新規取得・新規台帳なし。Notion未更新。残り全関係の入力対応・方法適用判定は未完了。


## 第213段階：仮説別統計手法の事前設計（分析未実施）
記録日時：2026-12-18T23:16:24.719+09:00
最上位計画第11章及びMETHODOLOGY_V1_2_FINAL_20261215.mdを確認。M06は偏相関、M08はDID、M09は固定効果。以下は仮説単位の設計上限であり正式許可ではない。各関係・転帰・観測キー別に適格性を確認するまで推定しない。
|仮説|独自分析の候補|追加条件付き|制約|
|---|---|---|---|
|H01|M01,03,04,05,06,07|M02,08,09|週次、報告制度、率、交絡、地域内変動|
|H02|M01,03,04|M02,05,06,07,09|GMIS/FDMA母集団差、重複週、分母、供給と使用率の機械的関連|
|H03|M01|M02|公表OR・集計中心、貧困自殺2年のみ、個票なし|
|H04|M01,02,03,04,05,06,07|M08,09|全国月次、倒産は資金繰りの直接指標でない、感染数は不安代理|
|H05|M01,02,03,04,05,06,07|M08,09|月次・四半期別、所得貧困年次は別、支援分母不足|
|H06|M01|M02|公表PSM-DIDは引用のみ、独自DID不可|
|H07|M01|M02|同一調査比較、尺度等価性、集計を個票扱いしない|
|H08|M01|M02|公表調整差・ORは引用、個票なし|
|H09|M01,03,04,05|M02,06,07,09|E02のみ週次再利用、他は定性・公表集計、重複検定禁止|
|H10|M01,02|M03,04,05,06,07,08,09|H01–09の適格結果再利用、回復は解除前後記述、総合点禁止|
実体再取得：H01週次126行中指定9列数値完備124（制度区分除外前）、H04月次48行中政策・消費・売上・倒産4列完備36、H05月次48行中消費・雇用・実質賃金・失業4列完備36、H05四半期32行（完備数未検査）。これらは実効nではない。H02 1933行、H03貧困自殺2行、H09 E02 5921数値対、H10 196適格窓は既存記録参照。M08は全仮説で現時点未確定、M09も地域内変動・率・固定効果識別未検証。84×9個別判定未完了、77/84候補登録据置。分析実行・許可変更なし。Notion未更新。次工程は候補CSVの関係別割当、共通キー、分母、実効n、変動、ラグ、交絡、比較群を検査し756セルを確定する。新規台帳なし。


## 第214段階：ユーザー指示による統計手法選定原則の修正
記録日時（JST）：2026-12-18T23:23:36.210+09:00
ユーザー指示：中心とする統計手法を一律に設けない。M02・M08・M09及び相関分析は読者に理解しやすい結果を提供する観点から重視するが、全仮説への全手法適用は不要。各仮説の検証に最も重要な手法を実行できるよう必要データを整備する。
第213段階の記述統計中心の設計及び一律の手法優先順位は最終決定としない。正式10仮説・84関係及び方法論v1.2は維持。仮説の核心、直接的転帰、必要な推定対象、適切な手法、既存入力、欠ける観測・分母・比較群・交絡を関係別に確定する。H03/H06/H07/H08を重点再評価するが、他仮説も同じ基準。既存データ優先、不足時のみ追加取得。M08は識別仮定、M09は地域内変動と交絡、M02は比較可能な基準、相関は独立性・時系列構造を確認。公表推計と独自推定を区別し、支持・反証・判定不能を区別する。分析未実施、正式許可変更なし、新規台帳なし。今回の更新は方針記録のみであり84関係の個別適用確定は未完了。


## 第215段階：正式84関係の必要手法・入力要件の個別設計
記録日時（JST）：2026-12-18T23:24:47.046+09:00
第214段階に従い、正式関係順に個別設計。M番号は方法論v1.2（M02基準比較、M05時間差、M07多変量回帰、M08 DID、M09固定効果）。相関M03/04は連続・順位変数の適格な共通観測があれば補助として実施。二値転帰のM07は適切なリンク関数を別途確認。以下は必要条件であり実データの充足・不足確定ではない。専用URLも同一観測保証なし。公表値は引用のみ。再利用は重複検定禁止。H06正式仮説本文は登録上空欄であり最上位計画との照合が必要。

|関係ID|関係|既存候補区分|必要手法候補・入力要件|既存CSV ID（第202段階）|
|---|---|---|---|---|
|H01-E01|政策→予防行動|専用URL|05/09:県週政策・行動・流行前値|P01-2/P01-6/P01-7/P01-8/P01-10/P01-12/P01-18/P01-20/P01-22/P01-23 × REQ-002|
|H01-E02|予防行動→感染規模|専用URL|05/09:県週行動・陽性・報告区分|REQ-002 × E00-1|
|H01-E03|感染規模→重症化|専用URL|05/07:感染コホート又はラグ・年齢|E00-1 × E00-7|
|H01-E04|ワクチン→感染規模|専用URL|07/09:接種率・年齢・変異株・既感染|E00-13 × E00-1|
|H01-E05|ワクチン→重症化|専用URL|07/09:接種別重症率・分母|E00-13 × E00-7|
|H01-E06|重症化→医療逼迫|専用URL|05/09:県週重症・搬送要請分母|E00-7 × A01-1/DERIVED-BED-OCCUPANCY/A04-1|
|H01-E07|重症化→死亡|専用URL|05/07:重症と死亡のラグ・年齢|E00-7 × E00-8|
|H01-E08|医療逼迫→死亡|専用URL|07/09:逼迫と死亡・重症度|A01-1/DERIVED-BED-OCCUPANCY/A04-1 × E00-8|
|H02-E01|感染規模→医療需要|未充足|05/09:県週感染・全搬送要請|E00-1 × |
|H02-E02|医療需要→医療逼迫|未充足|07/09:全要請と困難件数・同範囲| × A01-1/DERIVED-BED-OCCUPANCY/A04-1|
|H02-E03|医療供給能力→医療逼迫|専用URL|07/09:病床供給・需要・独立逼迫指標|A04-3/A05-13 × A01-1/DERIVED-BED-OCCUPANCY/A04-1|
|H02-E04|医療逼迫→診療機会喪失|専用URL|07:患者又は施設別逼迫・診療喪失|A01-1/DERIVED-BED-OCCUPANCY/A04-1 × A01-1/A02-14|
|H02-E05|受診控え→診療機会喪失|未充足|07:同一患者の受診控え・喪失| × A01-1/A02-14|
|H02-E06|診療機会喪失→診断・治療遅延|専用URL|07:同一患者の喪失・遅延日数|A01-1/A02-14 × A03-14|
|H03-E01|行動制限→医療中断|未充足|08/07:政策曝露・中断・事前状態|P01-2/P01-6/P01-7/P01-8/P01-10/P01-12/P01-18 × |
|H03-E02|行動制限→社会的孤立|専用URL|07:制限曝露・孤立尺度・事前状態|P01-2/P01-6/P01-7/P01-8/P01-10/P01-12/P01-18 × REQ-011|
|H03-E03|経済困窮→社会的孤立|専用URL|07:所得変化・孤立・事前所得|C05-8 × REQ-011|
|H03-E04|経済困窮→精神健康|専用URL|07:困窮・精神尺度・事前健康|C05-8 × H02-3/H02-11|
|H03-E05|医療中断→身体健康|公表関連|07:中断・悪化・基礎疾患| × H01-1/H01-2/H01-8/H01-12/H04-1/H06-1/H06-2/H01-3|
|H03-E06|社会的孤立→精神健康|専用URL|07:孤立・精神尺度・事前健康|REQ-011 × H02-3/H02-11|
|H03-E07|社会的孤立→身体健康|専用URL|07:孤立・身体転帰・基礎疾患|REQ-011 × H01-1/H01-2/H01-8/H01-12/H04-1/H06-1/H06-2/H01-3|
|H03-E08|社会・医療支援→医療中断|公表関連|07/08:支援利用・中断・適格性|REQ-013 × |
|H03-E09|社会・医療支援→社会的孤立|専用URL|07/08:支援利用・孤立・事前状態|REQ-013 × REQ-011|
|H04-E01|行動制限→消費需要|専用URL|05/09:政策・消費・季節・流行|P01-2/P01-6/P01-7/P01-8/P01-10/P01-12/P01-18 × REQ-015|
|H04-E02|感染不安→消費需要|専用URL|07:不安尺度・消費・所得|REQ-014 × REQ-015|
|H04-E03|消費需要→企業売上|専用URL|05/07:消費・売上・業種・季節|REQ-015 × C04-9|
|H04-E04|企業売上→資金繰り|専用URL|07:同一企業売上・資金残高|C04-9 × REQ-017/REQ-018|
|H04-E05|経済維持策→企業売上|専用URL|08/07:支援・売上・事前売上・比較群|C03-1 × C04-9|
|H04-E06|経済維持策→資金繰り|専用URL|08/07:支援・資金残高・比較群|C03-1 × REQ-017/REQ-018|
|H04-E07|資金繰り→企業存続|専用URL|07:企業資金・存続・追跡|REQ-017/REQ-018 × C04-1/C04-4|
|H05-E01|経済活動→雇用|結合候補|05/09:経済活動・雇用・業種| × C02-2/C02-6/C02-15|
|H05-E02|経済活動→労働時間|結合候補|05/09:経済活動・時間・業種| × REQ-019|
|H05-E03|労働時間→賃金|専用URL|07/09:時間・賃金・業種|REQ-019 × REQ-021|
|H05-E04|雇用→世帯所得|専用URL|07:同一世帯雇用・所得|C02-2/C02-6/C02-15 × C05-4/C05-9|
|H05-E05|賃金→世帯所得|専用URL|07:同一世帯賃金・所得|REQ-021 × C05-4/C05-9|
|H05-E06|生活支援→世帯所得|限定代理|08/07:給付・所得・適格比較群| × C05-4/C05-9|
|H05-E07|生活支援→生活困窮|限定代理|08/07:給付・困窮・適格比較群| × C05-8|
|H05-E08|世帯所得→生活困窮|専用URL|07:所得・困窮・世帯構成|C05-4/C05-9 × C05-8|
|H06-E01|経済的損失→支援アクセス|未充足|07:同一主体損失・申請・適格分母| × |
|H06-E02|経済的損失→生活・企業転帰|限定代理|07:同一主体損失・転帰・事前状態| × C05-8/C04-1/C04-4/C02-2/C02-15|
|H06-E03|制度設計→支援アクセス|未充足|08/07:制度差・適格分母・申請| × |
|H06-E04|支援アクセス→実受給|公表集計|07:認知・申請・受給の同一主体| × C03-1|
|H06-E05|実受給→資金・所得維持|限定代理|08/07:受給・資金所得・比較群|C03-1 × |
|H06-E06|資金・所得維持→生活・企業転帰|公表関連|07:資金所得・追跡転帰・事前状態| × C05-8/C04-1/C04-4/C02-2/C02-15|
|H07-E01|実休校→学習機会|限定代理|08/09:休校日数・学習時間・学校前後|C01-9 × |
|H07-E02|実休校→生活・交流環境|専用URL|08/09:休校・交流活動・学校前後|C01-9 × H03-7/C07-9|
|H07-E03|代替学習支援→学習機会|限定代理|07/08:代替支援・学習時間・事前学力| × |
|H07-E04|家庭資源→学習機会|公表集計|07:家庭資源・学習時間・学年|C05-4 × |
|H07-E05|家庭資源→生活・交流環境|専用URL|07:家庭資源・交流活動・学年|C05-4 × H03-7/C07-9|
|H07-E06|学習機会→学力・教育機会|公表集計|07:学習時間・学力・事前学力| × C01-1/C01-12/C01-16|
|H07-E07|生活・交流環境→児童健康・発達|専用URL|07:交流活動・健康発達・事前状態|H03-7/C07-9 × H03-1/H03-16|
|H07-E08|生活・交流環境→学力・教育機会|専用URL|07:交流活動・学力・事前学力|H03-7/C07-9 × C01-1/C01-12/C01-16|
|H08-E01|感染不安→予防協力|専用URL|07:不安・協力・感染経験|REQ-014 × REQ-044|
|H08-E02|感染不安→差別・排除|専用URL|07:不安・差別尺度・感染経験|REQ-014 × B02-9|
|H08-E03|社会規範→予防協力|専用URL|07:規範・協力・職業|REQ-039 × REQ-044|
|H08-E04|社会規範→差別・排除|専用URL|07:規範・差別・職業|REQ-039 × B02-9|
|H08-E05|社会的信頼→予防協力|公表関連|07:信頼・協力・地域所得| × REQ-044|
|H08-E06|社会的信頼→社会的孤立|未充足|07:信頼・孤立・同一標本| × REQ-011|
|H08-E07|予防協力→健康・権利|専用URL|07:協力・健康権利・事前状態|REQ-044 × A02-14/H01-1/H02-3/H02-11/B02-9/B02-6/B03-9|
|H08-E08|差別・排除→申告忌避|限定代理|07:差別経験・申告忌避・感染経験|B02-9 × |
|H08-E09|差別・排除→社会的孤立|専用URL|07:差別経験・孤立・事前関係|B02-9 × REQ-011|
|H08-E10|差別・排除→健康・権利|専用URL|07:差別経験・健康権利・事前状態|B02-9 × A02-14/H01-1/H02-3/H02-11/B02-9/B02-6/B03-9|
|H08-E11|申告忌避→健康・権利|限定代理|07:申告忌避・健康権利・同一主体| × A02-14/H01-1/H02-3/H02-11/B02-9/B02-6/B03-9|
|H08-E12|社会的孤立→健康・権利|専用URL|07:孤立・健康権利・事前状態|REQ-011 × A02-14/H01-1/H02-3/H02-11/B02-9/B02-6/B03-9|
|H09-E01|感染状況→面会・隔離制限|専用URL|07/09:施設感染・制限時点|E00-1 × P01-18/B02-1/B02-11|
|H09-E02|感染状況→医療逼迫|専用URL|05/09:県週感染・逼迫・分母|E00-1 × A01-1/DERIVED-BED-OCCUPANCY/A04-1|
|H09-E03|面会・隔離制限→交流・参加機会|専用URL|07/08:施設制限・交流機会・比較群|P01-18/B02-1/B02-11 × C07-9|
|H09-E04|例外・支援措置→交流・参加機会|専用URL|07/08:例外・交流機会・比較群|P01-23/B02-4/B02-12/B01-11 × C07-9|
|H09-E05|例外・支援措置→自己決定・権利|専用URL|07/08:例外・同意権利・比較群|P01-23/B02-4/B02-12/B01-11 × B02-6/B03-9|
|H09-E06|例外・支援措置→医療者安全・健康|専用URL|07/08:支援・職員健康・比較群|P01-23/B02-4/B02-12/B01-11 × B01-7|
|H09-E07|交流・参加機会→自己決定・権利|専用URL|07:交流機会・自己決定・病状|C07-9 × B02-6/B03-9|
|H09-E08|医療逼迫→資源配分|専用URL|07:施設逼迫・配分・事前資源|A01-1/DERIVED-BED-OCCUPANCY/A04-1 × B03-1/B03-10|
|H09-E09|資源配分→自己決定・権利|専用URL|07:配分・治療機会・病状|B03-1/B03-10 × B02-6/B03-9|
|H09-E10|医療逼迫→医療者安全・健康|専用URL|07:逼迫・職員健康・事前負担|A01-1/DERIVED-BED-OCCUPANCY/A04-1 × B01-7|
|H10-E01|事前流行→政策選択|専用URL|07/09:事前流行・政策開始・地域時点|E00-1/E00-7 × P01-2/P01-6/P01-7/P01-8/P01-10/P01-12/P01-18/P01-20/P01-22|
|H10-E02|事前流行→H01–09便益|再利用登録|再利用:事前流行調整済便益|E00-1/E00-7 × |
|H10-E03|事前流行→H01–09損失|再利用登録|再利用:事前流行調整済損失|E00-1/E00-7 × |
|H10-E04|政策選択→H01–09便益|再利用登録|再利用:政策別便益推定|P01-2/P01-6/P01-7/P01-8/P01-10/P01-12/P01-18/P01-20/P01-22 × |
|H10-E05|政策選択→H01–09損失|再利用登録|再利用:政策別損失推定|P01-2/P01-6/P01-7/P01-8/P01-10/P01-12/P01-18/P01-20/P01-22 × |
|H10-E06|支援・例外→H01–09便益|再利用登録|再利用:支援例外別便益|P01-23/C03-1/B02-4/B02-12 × |
|H10-E07|支援・例外→H01–09損失|再利用登録|再利用:支援例外別損失|P01-23/C03-1/B02-4/B02-12 × |
|H10-E08|集団属性→H01–09便益|再利用登録|再利用:属性別便益・交互作用|A05-1/A05-2/X01-1/X01-3/X01-4/X01-5/X01-12/X01-13 × |
|H10-E09|集団属性→H01–09損失|再利用登録|再利用:属性別損失・交互作用|A05-1/A05-2/X01-1/X01-3/X01-4/X01-5/X01-12/X01-13 × |
|H10-E10|H01–09損失→持続・回復|限定代理|02/09:解除前後同一転帰・季節・流行・比較群| × |

84/84設計、重複0。実効n・交絡・比較群・原典品質の個別実測未完了。新規取得・分析・許可変更なし。次は核心関係の既存CSV本体で要件充足を検査し、必要時に追加取得する。新規台帳なし。


## 第216段階：優先5入力の全行適用条件検査
記録日時（JST）：2026-12-18T23:26:37.532+09:00
研究統合管理入口・第215段階を参照。既存CSV全行を解析し、数値列共通観測、キー、列幅、許可を検査。結果：
```json
[
  {
    "file": "H02_GMIS_FDMA_PREFECTURE_COMMON_NUMERIC_20261217.csv",
    "sha": "0b53fec40aaf9b0f42f589cd28fe26e0e83b1f89",
    "rows": 1933,
    "badWidth": 0,
    "uniqueKeys": 1933,
    "numeric": {
      "fdma_selected_hq_weekly_count": 1933,
      "gmis_reported_inpatients": 1933,
      "gmis_reported_ready_beds": 1933,
      "gmis_reported_ratio_pct": 1933
    },
    "complete": 1933,
    "permission": [
      "NOT_AUTHORIZED"
    ],
    "prefectures": 47,
    "weeks": 42,
    "commonPrefWeeks": 1933,
    "completeHQ": 1933
  },
  {
    "file": "H03_CARE_ACCESS_DISEASE_WORSENING_OR_20261218.csv",
    "sha": "c1df30de59bc8b31c70ef5502517c95848e652cd",
    "rows": 28,
    "badWidth": 0,
    "uniqueKeys": 28,
    "numeric": {
      "or": 28,
      "ci_lower": 28,
      "ci_upper": 28,
      "sample_n": 28
    },
    "complete": 28,
    "permission": [
      "NOT_AUTHORIZED"
    ]
  },
  {
    "file": "H06_FIRM_SUPPORT_PSM_DID_PUBLISHED_20261218.csv",
    "sha": "de09eeedca7afef9a072dc4d95eb6526dd61ccd1",
    "rows": 40,
    "badWidth": 0,
    "uniqueKeys": 40,
    "numeric": {
      "effect": 40,
      "se": 40,
      "nob": 40
    },
    "complete": 40,
    "permission": [
      "NOT_AUTHORIZED"
    ]
  },
  {
    "file": "H07_PARENT_SES_SCORE_CROSSTAB_EXTENSION_20261217.csv",
    "sha": "4a0901d9f8e90421f04c21877acdea8a0e3bebf7",
    "rows": 66,
    "badWidth": 0,
    "uniqueKeys": 66,
    "numeric": {
      "mean_standardized_score": 66,
      "standard_error": 66
    },
    "complete": 66,
    "permission": [
      "NOT_AUTHORIZED"
    ]
  },
  {
    "file": "H08_GOVERNMENT_TRUST_PREVENTIVE_SCORE_PUBLISHED_20261218.csv",
    "sha": "7fc0a855ca0918bb5b4476c67568e2fc5db8e14e",
    "rows": 3,
    "badWidth": 0,
    "uniqueKeys": 3,
    "numeric": {
      "difference_pp": 3,
      "difference_ci_lower": 3,
      "difference_ci_upper": 3
    },
    "complete": 3,
    "permission": [
      "NOT_AUTHORIZED"
    ]
  }
]
```
H02は県別G-MISスナップショットと選定消防本部週次件数で母集団不一致、定義未検証、全要請分母・患者別転帰なし。独立県週数は上記commonPrefWeeks。H03は公表ORで患者行なし、H06は公表PSM-DID係数で企業行なし、H07は公表群平均で児童別事前学力なし、H08は公表調整済割合で個票なし。公表推定値の再回帰禁止。5入力とも新規推測統計の許可なし。第216段階の分析完了目標は未達。次はH01/H04/H05の時系列入力の適格性・報告制度・欠測を全行検査し、許可済入力を優先。追加取得なし、台帳新設なし、Notion未更新。


## 第217段階：H01・H04・H05時系列の共通観測条件確定
記録日時（JST）：2026-12-18T23:29:21.825+09:00
RESEARCH_INDEX・第216段階参照。3 CSV全222行、時点重複・列幅異常0。欠測補完なし。
- H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv (0dae8df9d72180557741ebf540c9a326896b55c2): 126週、政策・居住地・陽性・重症・死亡・オミクロン・季節sin/cos各126、前週陽性125、前週第2回接種77。10列共通77（変更前75/124、後2/2）。品質HOLD_MIRROR_FDMA_UNVERIFIED/HOLD_FDMA_VALUE_MISSING。
- H04_EXTENDED_FIVE_VARIABLE_MONTHLY_CANDIDATE_20261218.csv (601ef1d317de83ce4866eccf05dee23a188c77a2): 48月、政策36、陽性39、消費・売上・倒産各48。5列共通35（変更前31/32、混合1/1、後3/15）。
- H05_MONTHLY_ECONOMY_EMPLOYMENT_WAGE_CANDIDATE_20261218.csv (6f6ad30d5de8befbeb1fdb5bc30c95939700c5e3): 48月、政策36、陽性39、消費・売上・倒産各48、賃金・失業各36。7列共通35（変更前31/32、混合1/1、後3/15）。H04/H05品質SOURCE_REVALIDATION_PENDING。
全3入力NOT_AUTHORIZED。推測統計未実施。時系列自己相関・季節性・逆因果を考慮。次は既存許可済み成果の抽出・論文採用判定を優先し、候補監査の反復を避ける。追加取得・新台帳・Notion更新なし。


## 第218段階：既存統計成果の論文採用判定（第1バッチ）
記録日時（JST）：2026-12-18T23:31:11.447+09:00
RESEARCH_INDEX、正式仮説正本、analysis_confirmed/README、manifest、methodology_v12_confirmed/summary・results、figures/selected_results/figure_selection_manifestを確認。37モデルは全EXPLORATORY_HOLD、正式採用NONE。既存4図もHOLD。旧候補IDと正式84関係は同一ではなく、政策→重症・死亡等はH01の補助的な短絡関連で正式辺に置換しない。以下は既存数値の抽出で新規推測統計ではない。qは探索的事後BH-FDR。正式図表採用0、84関係全対応未完了。次は正式辺に直接対応する公表研究・既存成果を優先し、出典・効果量・CIを確認する。
入力results Blob ac57455f742a6f1c48e73c0733895f01a682fd7b
```json
{"n":37,"hold":37,"manifest":53,"manifestHold":53,"q05":13,"rows":[["1","P01-2","E00-1","140","-0.028805209998073917","0.8703550888080163"],["3","P01-2","E00-7","137","0.5663847662998353","0.00016027540288980998"],["4","P01-2","E00-8","137","-0.026007193059912552","0.8703550888080163"],["17","P01-2","H01-1","36","-0.007264237427016616","0.9728361143863155"],["25","P01-2","H02-11","36","0.03737848252155233","0.8982680274687292"],["40","P01-2","C02-2","36","0.4466830528526041","0.08646574988936334"],["49","P01-2","C04-9","36","-0.6806242622173554","6.200133861942338e-10"],["72","P01-6","E00-8","1457","","3.33109784270712e-08"],["140","P01-7","E00-8","1457","","0.03728357510470734"],["205","P01-12","E00-1","140","0.195939683668065","0.014318908142216605"],["207","P01-12","E00-7","137","0.2507683530071285","1.7289765290168515e-06"],["208","P01-12","E00-8","137","0.21020889740808743","1.5309208362720576e-05"],["221","P01-12","H01-1","36","0.2750035523478712","0.2967003997544124"],["229","P01-12","H02-11","36","0.32035320775229226","0.003643936017012209"],["244","P01-12","C02-2","36","0.3058369317254134","0.2967003997544124"],["253","P01-12","C04-9","36","-0.32038003753695904","0.20540822754563648"],["273","P01-8","E00-1","140","-0.12352209735628944","0.10458230584170923"],["275","P01-8","E00-7","137","0.19642946123276533","0.5394043288608237"],["276","P01-8","E00-8","137","-0.08927964969150157","0.10458230584170923"],["292","P01-8","H02-11","36","-0.1536702446918098","0.4203392211305504"],["398","E00-1","H01-1","31","0.40607740669692705","0.06302583773723747"],["406","E00-1","H02-11","31","0.060299845751490146","0.7113547961739745"],["421","E00-1","C02-2","31","-0.3830005525700153","0.019469065734185893"],["430","E00-1","C04-9","31","-0.00023493885848276802","0.9987255616826293"],["448","E00-7","H01-1","27","0.23283605188516485","0.45662034187321193"],["456","E00-7","H02-11","31","-0.20697595711325326","0.4309580565798271"],["471","E00-7","C02-2","31","0.2049475213057835","0.45662034187321193"],["480","E00-7","C04-9","31","-0.7225876616258771","3.1009714653048e-10"],["12","P01-2","A02-2","36","-0.29761450458400773","0.06850584041372708"],["216","P01-12","A02-2","36","-0.14857961661849362","0.41455441285075895"],["393","E00-1","A02-2","31","-0.03839635977969001","0.8434461272439376"],["443","E00-7","A02-2","31","-0.37710559465726134","0.17289642734751107"],["493","E00-8","A02-2","31","-0.44773719697586967","0.028478495522261494"],["498","E00-8","H01-1","27","0.5175112298841729","0.01666280002632753"],["506","E00-8","H02-11","31","-0.16597630785254247","0.45662034187321193"],["521","E00-8","C02-2","31","-0.4866997754781164","0.02890424833438706"],["530","E00-8","C04-9","31","-0.057568637709696585","0.8781875081473574"]]}
```
新台帳・Notion更新・分析許可変更なし。


## 第219段階：ユーザー指示による分析停止・立証順序の変更
記録日時（JST）：2026-12-18T23:46:48.093+09:00
ユーザー指示：分析を中止。管理ページの仮説間の関係に従い仮説フローチャートの上から順を追って立証する。
最上位計画3.13の接続：H01→H02、H02→H03/H09、H04→H05、H06→H04/H05、H05→H03/H07、H08→H01/H02/H03、H09→H03、H10横断比較。上流層H06/H08、次層H01/H04、次層H02/H05、次層H09/H07、次層H03、最後H10は接続から導いた暫定トポロジカル順序であり、同層内順序は未指定。各仮説内も正式フローの上流から共有概念・辺・転帰を順次検証する。未立証の辺を成立とみなさず、異母集団の連結で因果を主張しない。第218段階までの探索成果は履歴として保持し、図表作成・一括分析・新規推定は停止。再開前に立証順序を確認する。分析許可変更なし、新台帳なし。


## 第220段階：仮説間フロー再評価（未承認の修正案・分析停止継続）
記録日時（JST）：2026-12-18T23:49:55.037+09:00
RESEARCH_INDEX、main最上位計画3.13・3.8/3.9・11章、GitHub仮説正本およびNotion仮説管理ページ439ffd9b973581b8b538c54afc265fe1を照合。第219段階のH06/H08を起点とする仮説番号のみのトポロジカル順序は研究の時間的順序として不適切。H06は経済的損失に反応する支援であり、H08の感染不安・規範・信頼は流行・政策に反応し得る。仮説間共有概念接続、時間的作用機構、研究上の検証順序を区別する。
修正案：起点=事前流行、社会経済・医療・教育等の事前条件、政策選択（H10の事前流行→政策選択は初期設計にも利用）。第1層=感染予防政策・接種・行動制限・支援/例外の曝露定義（支援の追加実施は後時点）。第2層=H08の予防協力/差別/孤立等、H01の行動・感染、H04の需要・売上、H07の休校・学習/交流機会、H09の直接的権利制限。第3層=H01重症死亡、H02需要供給・逼迫・診療喪失、H04企業経営、H05雇用所得、H06支援アクセス/受給/軽減効果、H07学力健康、H09資源配分等。第4層=H03間接健康転帰および各領域の固有の倫理転帰。H10は全層における属性差・事前条件比較を設計し最後に統合。必要な接続追加候補：政策/流行→H04/H07/H08/H09、H08感染不安→H04需要、H04/H05先行損失→後時点H06受給・支援→後時点H04/H05転帰、H01事前流行→次期政策。既存84関係は変更せず、上記は共有概念・時点分割の案。H03の非COVID健康転帰と直接COVID影響は区別。独立経路の検証は上流が未支持でも可能だが連鎖成立の主張は禁止。H06/H10正式仮説欄はGitHub・Notionで空欄、最上位計画に本文あり。修正案の承認前に最上位計画・仮説台帳を変更しない。既存M06=偏相関、M08=DID、M09=固定効果（第217段階チャットの誤表記は訂正）。分析・図表・正式許可変更なし、Notion更新なし、新規台帳なし。


## 第221段階：84関係の内部構造検査・全体接続修正案
記録日時（JST）：2026-12-18T23:53:26.945+09:00
RESEARCH_INDEX、最上位計画、仮説正本、引継ぎ正本を再取得。正式関係を機械抽出し各仮説をトポロジカル分解。H01–10関係数=8,6,9,7,8,6,8,12,10,10、合計84、全10内部DAG循環なし。H06/H10本文空欄を再確認。構造検査は科学的妥当性の保証ではない。
修正候補（未承認）：H01政策反応性と感染数/重症化率区別、H02診療制限→診療機会喪失の直接経路と逼迫/機会喪失で同じ指標を両辺に使わない、H03診療機会喪失→医療中断（同義なら統合）・H05困窮との接続、H04感染不安と政策の分離・GDPは別転帰、H05経済活動とH04接続・労働時間と賃金の定義、H06支援前損失と支援後転帰を時間分割、H07学校閉鎖政策と実休校を区別、H08健康と権利を別転帰・予防協力→H01予防行動は定義一致時のみ共有、申告忌避→検査/受診遅延候補、H09面会隔離→直接的権利制限・プライバシー独立補助経路、H10属性差・政策差・持続性別評価。
共有ノード接続候補：H01/H02/H09感染規模・逼迫（同じ定義の場合のみ再利用）、H02診療機会喪失→H03医療中断、H04経済活動→H05雇用/労働時間、H05困窮→H03、H05所得→H07家庭資源（事前資源と後時点所得変化を区別）、H08感染不安→H04需要、H08孤立→H03、H09交流制限→H03孤立（患者と一般人口を区別）、H04/H05先行損失→H06→後続転帰。H10は設計段階から属性・事前流行を指定し最後に成果を再利用。全体図のH09→H03、教育転帰→H03等は一律の矢印にせず対象・時間・定義一致が条件。各仮説の固有転帰はH03を経由せずH10へ直接集約。政策と流行の反応は時点t-1→t→t+1。新規関係は正式84に未追加。正式仮説本文修復・最上位計画更新・Notion更新は未実施。分析停止、許可変更なし、新台帳なし。


## 第222段階：正式84関係の個別再設計案
記録日時（JST）：2026-12-18T23:55:46.734+09:00
全84関係を個別判定。K=維持、D=定義修正、S=共有・再利用（削除ではない）。件数 {"K":21,"D":48,"S":15}。追加・明示候補7件（既存共有1、既存補助1を含むため純増7ではない）。正式採用前の設計案。既存84関係・最上位計画・分析許可を変更しない。
| ID | 関係 | 判定・条件 |
|---|---|---|
| H01-E01 | 政策→予防行動 | D:政策時点と先行流行 |
| H01-E02 | 予防行動→感染規模 | D:行動後の感染・報告制度 |
| H01-E03 | 感染規模→重症化 | D:重症者数と重症化率 |
| H01-E04 | ワクチン→感染規模 | D:接種後時間・年齢 |
| H01-E05 | ワクチン→重症化 | D:感染者条件付きと人口率 |
| H01-E06 | 重症化→医療逼迫 | K |
| H01-E07 | 重症化→死亡 | D:死亡までの時間差 |
| H01-E08 | 医療逼迫→死亡 | D:逼迫と死亡の交絡 |
| H02-E01 | 感染規模→医療需要 | D:要請数と実入院を区別 |
| H02-E02 | 医療需要→医療逼迫 | D:需要と逼迫の独立指標 |
| H02-E03 | 医療供給能力→医療逼迫 | D:供給と使用率の機械的関係 |
| H02-E04 | 医療逼迫→診療機会喪失 | D:搬送困難を両辺に使わない |
| H02-E05 | 受診控え→診療機会喪失 | D:受診意図と実際の未受診 |
| H02-E06 | 診療機会喪失→診断・治療遅延 | K |
| H03-E01 | 行動制限→医療中断 | D:政策曝露と中断理由 |
| H03-E02 | 行動制限→社会的孤立 | K |
| H03-E03 | 経済困窮→社会的孤立 | K |
| H03-E04 | 経済困窮→精神健康 | D:事前精神健康 |
| H03-E05 | 医療中断→身体健康 | D:非COVID転帰・事前疾患 |
| H03-E06 | 社会的孤立→精神健康 | K |
| H03-E07 | 社会的孤立→身体健康 | K |
| H03-E08 | 社会・医療支援→医療中断 | D:支援の選択性 |
| H03-E09 | 社会・医療支援→社会的孤立 | D:支援の選択性 |
| H04-E01 | 行動制限→消費需要 | D:先行流行・感染不安 |
| H04-E02 | 感染不安→消費需要 | D:不安と感染数を区別 |
| H04-E03 | 消費需要→企業売上 | K |
| H04-E04 | 企業売上→資金繰り | K |
| H04-E05 | 経済維持策→企業売上 | S:H06受給経路を参照 |
| H04-E06 | 経済維持策→資金繰り | S:H06受給経路を参照 |
| H04-E07 | 資金繰り→企業存続 | D:倒産と休廃業を区別 |
| H05-E01 | 経済活動→雇用 | D:実質GDP等の定義 |
| H05-E02 | 経済活動→労働時間 | K |
| H05-E03 | 労働時間→賃金 | D:時間当たり賃金と月収 |
| H05-E04 | 雇用→世帯所得 | K |
| H05-E05 | 賃金→世帯所得 | D:個人賃金と世帯所得 |
| H05-E06 | 生活支援→世帯所得 | S:H06受給経路を参照 |
| H05-E07 | 生活支援→生活困窮 | S:H06受給経路を参照 |
| H05-E08 | 世帯所得→生活困窮 | D:所得と貧困の定義上の重複 |
| H06-E01 | 経済的損失→支援アクセス | D:支援前損失・適格者分母 |
| H06-E02 | 経済的損失→生活・企業転帰 | D:支援前損失と後続転帰 |
| H06-E03 | 制度設計→支援アクセス | D:制度要件・申請負担 |
| H06-E04 | 支援アクセス→実受給 | D:申請・採択・実受給 |
| H06-E05 | 実受給→資金・所得維持 | D:受給前後と比較群 |
| H06-E06 | 資金・所得維持→生活・企業転帰 | D:資金維持と後続転帰 |
| H07-E01 | 実休校→学習機会 | D:実休校日数と代替授業 |
| H07-E02 | 実休校→生活・交流環境 | K |
| H07-E03 | 代替学習支援→学習機会 | D:提供と利用を区別 |
| H07-E04 | 家庭資源→学習機会 | D:事前家庭資源 |
| H07-E05 | 家庭資源→生活・交流環境 | K |
| H07-E06 | 学習機会→学力・教育機会 | D:同一尺度・事前学力 |
| H07-E07 | 生活・交流環境→児童健康・発達 | D:健康と発達を別評価 |
| H07-E08 | 生活・交流環境→学力・教育機会 | D:学力と教育機会を別評価 |
| H08-E01 | 感染不安→予防協力 | K |
| H08-E02 | 感染不安→差別・排除 | K |
| H08-E03 | 社会規範→予防協力 | K |
| H08-E04 | 社会規範→差別・排除 | K |
| H08-E05 | 社会的信頼→予防協力 | D:政府信頼と対人信頼 |
| H08-E06 | 社会的信頼→社会的孤立 | D:信頼と孤立の時間順序 |
| H08-E07 | 予防協力→健康・権利 | S:健康はH01、権利は別評価 |
| H08-E08 | 差別・排除→申告忌避 | D:意図と実際の申告 |
| H08-E09 | 差別・排除→社会的孤立 | K |
| H08-E10 | 差別・排除→健康・権利 | D:健康と権利を分離・差別自己相関禁止 |
| H08-E11 | 申告忌避→健康・権利 | D:実際の申告と受診遅延 |
| H08-E12 | 社会的孤立→健康・権利 | S:健康はH03、権利は別評価 |
| H09-E01 | 感染状況→面会・隔離制限 | D:政策と施設運用 |
| H09-E02 | 感染状況→医療逼迫 | S:H01/H02同一定義のみ |
| H09-E03 | 面会・隔離制限→交流・参加機会 | K |
| H09-E04 | 例外・支援措置→交流・参加機会 | K |
| H09-E05 | 例外・支援措置→自己決定・権利 | D:同意と権利を別評価 |
| H09-E06 | 例外・支援措置→医療者安全・健康 | D:患者向け例外と職員保護 |
| H09-E07 | 交流・参加機会→自己決定・権利 | D:交流と自己決定の独立測定 |
| H09-E08 | 医療逼迫→資源配分 | K |
| H09-E09 | 資源配分→自己決定・権利 | D:配分基準と実際の治療機会 |
| H09-E10 | 医療逼迫→医療者安全・健康 | K |
| H10-E01 | 事前流行→政策選択 | D:政策選択の事前条件 |
| H10-E02 | 事前流行→H01–09便益 | S:H01–09事前流行調整 |
| H10-E03 | 事前流行→H01–09損失 | S:H01–09事前流行調整 |
| H10-E04 | 政策選択→H01–09便益 | S:既存便益推定再利用 |
| H10-E05 | 政策選択→H01–09損失 | S:既存損失推定再利用 |
| H10-E06 | 支援・例外→H01–09便益 | S:支援別便益比較 |
| H10-E07 | 支援・例外→H01–09損失 | S:支援別損失比較 |
| H10-E08 | 集団属性→H01–09便益 | S:属性別便益比較 |
| H10-E09 | 集団属性→H01–09損失 | S:属性別損失比較 |
| H10-E10 | H01–09損失→持続・回復 | D:同一転帰の持続・回復 |
追加・明示候補：H01:先行流行→次期政策（H10-E01共有）；H02:診療制限→診療機会喪失；H04:消費需要→実質GDP（別転帰、因果識別条件付き）；H07:学校閉鎖政策→実休校；H08:申告忌避→検査・受診遅延（H02接続）；H09:面会・隔離制限→直接的権利制限；H09:情報管理→プライバシー（既存補助経路の明示）。
立証順序：事前流行・曝露・対象定義→H01行動/H08社会反応/H04需要/H07休校/H09直接制限→H01感染重症死亡/H02医療/H04企業/H05雇用家計→H06先行損失・適格性・アクセス・受給・後続転帰→H03健康及びH07/H09固有転帰→H10横断比較。独立経路は並行可、未支持の連鎖は成立としない。H06/H10本文は最上位計画から復元候補とし未更新。Notion未更新、分析停止、新規台帳なし。


## 第223段階：84関係の立証条件・入力・手法対応案
記録日時（JST）：2026-12-19T00:00:57.563+09:00
第222段階と正式仮説正本、方法論v1.2を参照。以下のCSVは正式仮説正本のノード別リンクから抽出した既存候補であり、直接測定・結合可能性・分析許可を保証しない。両側リンクあり30/84。手法番号はM接頭辞省略、優先候補/代替候補。M01は全適合データ、M02は比較可能基準がある場合に補助。二値転帰は線形モデル適合性を確認し、不適合なら公表推定・記述に限定。M08は比較群・平行トレンド、M09は地域内変動・時点固定効果、M05は事前ラグ・自己相関、M07は事前交絡と独立転帰が必要。全行未承認、分析停止。
| ID | 関係 | 起点CSV | 終点CSV | 手法候補・必要観測 |
|---|---|---|---|---|
| H01-E01 | 政策→予防行動 | P01-2.csv、P01-6.csv、P01-7.csv、P01-8.csv、P01-10.csv、P01-12.csv、P01-18.csv、P01-20.csv、P01-22.csv、P01-23.csv | 専用CSV未記載 | 09/08:県日・政策前人流と流行 |
| H01-E02 | 予防行動→感染規模 | 専用CSV未記載 | E00-1.csv | 05/07:週・先行行動と報告制度 |
| H01-E03 | 感染規模→重症化 | E00-1.csv | E00-7.csv | 05/07:週・年齢別感染分母 |
| H01-E04 | ワクチン→感染規模 | E00-13.csv | E00-1.csv | 09/07:県週・接種後期間と変異株 |
| H01-E05 | ワクチン→重症化 | E00-13.csv | E00-7.csv | 07/09:年齢別接種群と重症率 |
| H01-E06 | 重症化→医療逼迫 | E00-7.csv | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | 05/07:県週・重症と独立逼迫指標 |
| H01-E07 | 重症化→死亡 | E00-7.csv | E00-8.csv | 05/07:週・重症後死亡と年齢 |
| H01-E08 | 医療逼迫→死亡 | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | E00-8.csv | 09/07:県週・事前重症度と死亡 |
| H02-E01 | 感染規模→医療需要 | E00-1.csv | 専用CSV未記載 | 05/09:県週・全入院要請分母 |
| H02-E02 | 医療需要→医療逼迫 | 専用CSV未記載 | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | 09/07:県週・要請と独立逼迫 |
| H02-E03 | 医療供給能力→医療逼迫 | A04-3.csv、A05-13.csv | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | 09/07:県週・病床と搬送困難率 |
| H02-E04 | 医療逼迫→診療機会喪失 | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | A01-1.csv、A02-14.csv | 09/07:県週・独立逼迫と未診療 |
| H02-E05 | 受診控え→診療機会喪失 | 専用CSV未記載 | A01-1.csv、A02-14.csv | 07:同一患者・意図と未受診 |
| H02-E06 | 診療機会喪失→診断・治療遅延 | A01-1.csv、A02-14.csv | A03-14.csv | 07:同一患者・未診療と遅延日数 |
| H03-E01 | 行動制限→医療中断 | P01-2.csv、P01-6.csv、P01-7.csv、P01-8.csv、P01-10.csv、P01-12.csv、P01-18.csv | 専用CSV未記載 | 08/09:地域時点・政策と中断率 |
| H03-E02 | 行動制限→社会的孤立 | P01-2.csv、P01-6.csv、P01-7.csv、P01-8.csv、P01-10.csv、P01-12.csv、P01-18.csv | 専用CSV未記載 | 07/08:同一調査・政策曝露と孤立 |
| H03-E03 | 経済困窮→社会的孤立 | C05-8.csv | 専用CSV未記載 | 07:同一世帯・事前所得と孤立 |
| H03-E04 | 経済困窮→精神健康 | C05-8.csv | H02-3.csv、H02-11.csv | 07:同一人・事前精神健康 |
| H03-E05 | 医療中断→身体健康 | 専用CSV未記載 | H01-1.csv、H01-2.csv、H01-8.csv、H01-12.csv、H04-1.csv、H06-1.csv、H06-2.csv | 07:同一患者・事前疾患と悪化 |
| H03-E06 | 社会的孤立→精神健康 | 専用CSV未記載 | H02-3.csv、H02-11.csv | 07:同一人・事前精神健康 |
| H03-E07 | 社会的孤立→身体健康 | 専用CSV未記載 | H01-1.csv、H01-2.csv、H01-8.csv、H01-12.csv、H04-1.csv、H06-1.csv、H06-2.csv | 07:同一人・事前身体健康 |
| H03-E08 | 社会・医療支援→医療中断 | 専用CSV未記載 | 専用CSV未記載 | 08/07:支援前後・比較群と中断 |
| H03-E09 | 社会・医療支援→社会的孤立 | 専用CSV未記載 | 専用CSV未記載 | 08/07:支援前後・比較群と孤立 |
| H04-E01 | 行動制限→消費需要 | P01-2.csv、P01-6.csv、P01-7.csv、P01-8.csv、P01-10.csv、P01-12.csv、P01-18.csv | 専用CSV未記載 | 09/08:地域月・政策前需要と流行 |
| H04-E02 | 感染不安→消費需要 | 専用CSV未記載 | 専用CSV未記載 | 07:同一世帯・不安尺度と消費 |
| H04-E03 | 消費需要→企業売上 | 専用CSV未記載 | C04-9.csv | 03/05:業種月・需要と売上 |
| H04-E04 | 企業売上→資金繰り | C04-9.csv | 専用CSV未記載 | 07:企業期・売上と資金残高 |
| H04-E05 | 経済維持策→企業売上 | C03-1.csv | C04-9.csv | 08:企業パネル・受給と売上 |
| H04-E06 | 経済維持策→資金繰り | C03-1.csv | 専用CSV未記載 | 08:企業パネル・受給と資金 |
| H04-E07 | 資金繰り→企業存続 | 専用CSV未記載 | C04-1.csv、C04-4.csv | 07:企業追跡・資金と存続 |
| H05-E01 | 経済活動→雇用 | [全国四半期実質GDP候補](../data/analysis_ready/H05_REAL_GDP_QUARTERLY_CANDIDATE_20261218.csv) | C02-2.csv、C02-6.csv、C02-15.csv | 05/07:四半期・実質GDPと雇用 |
| H05-E02 | 経済活動→労働時間 | [全国四半期実質GDP候補](../data/analysis_ready/H05_REAL_GDP_QUARTERLY_CANDIDATE_20261218.csv) | 専用CSV未記載 | 05/07:四半期・GDPと時間 |
| H05-E03 | 労働時間→賃金 | 専用CSV未記載 | 専用CSV未記載 | 07:同一労働者又は業種月・時間と賃金 |
| H05-E04 | 雇用→世帯所得 | C02-2.csv、C02-6.csv、C02-15.csv | C05-4.csv、C05-9.csv | 07:同一世帯・雇用と所得 |
| H05-E05 | 賃金→世帯所得 | 専用CSV未記載 | C05-4.csv、C05-9.csv | 07:同一世帯・賃金と所得 |
| H05-E06 | 生活支援→世帯所得 | 専用CSV未記載 | C05-4.csv、C05-9.csv | 08:世帯パネル・受給と所得 |
| H05-E07 | 生活支援→生活困窮 | 専用CSV未記載 | C05-8.csv | 08:世帯パネル・受給と困窮 |
| H05-E08 | 世帯所得→生活困窮 | C05-4.csv、C05-9.csv | C05-8.csv | 07:世帯・所得と独立困窮尺度 |
| H06-E01 | 経済的損失→支援アクセス | 専用CSV未記載 | 専用CSV未記載 | 07:適格企業/世帯・損失と申請 |
| H06-E02 | 経済的損失→生活・企業転帰 | 専用CSV未記載 | C05-8.csv、C04-1.csv、C04-4.csv、C02-2.csv、C02-15.csv | 07:企業/世帯追跡・事前損失と転帰 |
| H06-E03 | 制度設計→支援アクセス | 専用CSV未記載 | 専用CSV未記載 | 08/07:制度差・適格者と申請 |
| H06-E04 | 支援アクセス→実受給 | 専用CSV未記載 | C03-1.csv | 01/07:適格者・申請と実受給 |
| H06-E05 | 実受給→資金・所得維持 | C03-1.csv | 専用CSV未記載 | 08:受給前後・比較群と資金/所得 |
| H06-E06 | 資金・所得維持→生活・企業転帰 | 専用CSV未記載 | C05-8.csv、C04-1.csv、C04-4.csv、C02-2.csv、C02-15.csv | 07:同一主体・資金と後続転帰 |
| H07-E01 | 実休校→学習機会 | C01-9.csv | 専用CSV未記載 | 09/08:学校地域時点・休校と授業時間 |
| H07-E02 | 実休校→生活・交流環境 | C01-9.csv | H03-7.csv、C07-9.csv | 08/07:児童追跡・休校と交流 |
| H07-E03 | 代替学習支援→学習機会 | 専用CSV未記載 | 専用CSV未記載 | 08/07:学校/児童・支援利用と学習 |
| H07-E04 | 家庭資源→学習機会 | C05-4.csv | 専用CSV未記載 | 07:児童・事前家庭資源と学習 |
| H07-E05 | 家庭資源→生活・交流環境 | C05-4.csv | H03-7.csv、C07-9.csv | 07:児童・事前資源と交流 |
| H07-E06 | 学習機会→学力・教育機会 | 専用CSV未記載 | C01-1.csv、C01-12.csv、C01-16.csv | 07/08:児童・事前学力と後続得点 |
| H07-E07 | 生活・交流環境→児童健康・発達 | H03-7.csv、C07-9.csv | H03-1.csv、H03-16.csv | 07:児童・事前健康と後続健康 |
| H07-E08 | 生活・交流環境→学力・教育機会 | H03-7.csv、C07-9.csv | C01-1.csv、C01-12.csv、C01-16.csv | 07:児童・事前学力と交流 |
| H08-E01 | 感染不安→予防協力 | 専用CSV未記載 | 専用CSV未記載 | 07:同一人・不安と協力尺度 |
| H08-E02 | 感染不安→差別・排除 | 専用CSV未記載 | B02-9.csv | 07:同一人・不安と差別尺度 |
| H08-E03 | 社会規範→予防協力 | 専用CSV未記載 | 専用CSV未記載 | 07:同一人・規範と協力 |
| H08-E04 | 社会規範→差別・排除 | 専用CSV未記載 | B02-9.csv | 07:同一人・規範と差別 |
| H08-E05 | 社会的信頼→予防協力 | 専用CSV未記載 | 専用CSV未記載 | 07:同一人・信頼種別と協力 |
| H08-E06 | 社会的信頼→社会的孤立 | 専用CSV未記載 | 専用CSV未記載 | 07:同一人追跡・信頼と孤立 |
| H08-E07 | 予防協力→健康・権利 | 専用CSV未記載 | A02-14.csv、H01-1.csv、H02-3.csv、H02-11.csv、B02-9.csv、B02-6.csv、B03-9.csv | 07/05:健康はH01、権利は独立測定 |
| H08-E08 | 差別・排除→申告忌避 | B02-9.csv | 専用CSV未記載 | 07:同一人・差別経験と申告 |
| H08-E09 | 差別・排除→社会的孤立 | B02-9.csv | 専用CSV未記載 | 07:同一人・差別と孤立 |
| H08-E10 | 差別・排除→健康・権利 | B02-9.csv | A02-14.csv、H01-1.csv、H02-3.csv、H02-11.csv、B02-9.csv、B02-6.csv、B03-9.csv | 07:同一人・差別と独立転帰 |
| H08-E11 | 申告忌避→健康・権利 | 専用CSV未記載 | A02-14.csv、H01-1.csv、H02-3.csv、H02-11.csv、B02-9.csv、B02-6.csv、B03-9.csv | 07:同一人・申告と後続転帰 |
| H08-E12 | 社会的孤立→健康・権利 | 専用CSV未記載 | A02-14.csv、H01-1.csv、H02-3.csv、H02-11.csv、B02-9.csv、B02-6.csv、B03-9.csv | 07:同一人・孤立と健康/権利 |
| H09-E01 | 感染状況→面会・隔離制限 | E00-1.csv | P01-18.csv、B02-1.csv、B02-11.csv | 09/07:施設時点・流行と制限 |
| H09-E02 | 感染状況→医療逼迫 | E00-1.csv | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | 05/09:H01/H02同一指標 |
| H09-E03 | 面会・隔離制限→交流・参加機会 | P01-18.csv、B02-1.csv、B02-11.csv | C07-9.csv | 08/07:施設・制限と交流 |
| H09-E04 | 例外・支援措置→交流・参加機会 | P01-23.csv、B02-4.csv、B02-12.csv、B01-11.csv | C07-9.csv | 08/07:施設・例外と交流 |
| H09-E05 | 例外・支援措置→自己決定・権利 | P01-23.csv、B02-4.csv、B02-12.csv、B01-11.csv | B02-6.csv、B03-9.csv | 07:患者・例外と同意/権利 |
| H09-E06 | 例外・支援措置→医療者安全・健康 | P01-23.csv、B02-4.csv、B02-12.csv、B01-11.csv | B01-7.csv | 07:職員・保護措置と健康 |
| H09-E07 | 交流・参加機会→自己決定・権利 | C07-9.csv | B02-6.csv、B03-9.csv | 07:患者・交流と独立権利尺度 |
| H09-E08 | 医療逼迫→資源配分 | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | B03-1.csv、B03-10.csv | 07:施設・逼迫と配分 |
| H09-E09 | 資源配分→自己決定・権利 | B03-1.csv、B03-10.csv | B02-6.csv、B03-9.csv | 07:患者・配分と治療機会 |
| H09-E10 | 医療逼迫→医療者安全・健康 | A01-1.csv、DERIVED-BED-OCCUPANCY.csv | B01-7.csv | 07:職員・逼迫と健康 |
| H10-E01 | 事前流行→政策選択 | E00-1.csv、E00-7.csv | P01-2.csv、P01-6.csv、P01-7.csv、P01-8.csv、P01-10.csv、P01-12.csv、P01-18.csv、P01-20.csv、P01-22.csv | 05/07:県時点・先行流行と政策 |
| H10-E02 | 事前流行→H01–09便益 | E00-1.csv、E00-7.csv | 専用CSV未記載 | 07/09:既存便益モデルの事前流行 |
| H10-E03 | 事前流行→H01–09損失 | E00-1.csv、E00-7.csv | 専用CSV未記載 | 07/09:既存損失モデルの事前流行 |
| H10-E04 | 政策選択→H01–09便益 | P01-2.csv、P01-6.csv、P01-7.csv、P01-8.csv、P01-10.csv、P01-12.csv、P01-18.csv、P01-20.csv、P01-22.csv | 専用CSV未記載 | 08/09:既存便益の政策別推定 |
| H10-E05 | 政策選択→H01–09損失 | P01-2.csv、P01-6.csv、P01-7.csv、P01-8.csv、P01-10.csv、P01-12.csv、P01-18.csv、P01-20.csv、P01-22.csv | 専用CSV未記載 | 08/09:既存損失の政策別推定 |
| H10-E06 | 支援・例外→H01–09便益 | P01-23.csv、C03-1.csv、B02-4.csv、B02-12.csv | 専用CSV未記載 | 08/07:既存便益の支援別推定 |
| H10-E07 | 支援・例外→H01–09損失 | P01-23.csv、C03-1.csv、B02-4.csv、B02-12.csv | 専用CSV未記載 | 08/07:既存損失の支援別推定 |
| H10-E08 | 集団属性→H01–09便益 | A05-1.csv、A05-2.csv、X01-1.csv、X01-3.csv、X01-4.csv、X01-5.csv、X01-12.csv、X01-13.csv | 専用CSV未記載 | 07:既存便益の属性別推定 |
| H10-E09 | 集団属性→H01–09損失 | A05-1.csv、A05-2.csv、X01-1.csv、X01-3.csv、X01-4.csv、X01-5.csv、X01-12.csv、X01-13.csv | 専用CSV未記載 | 07:既存損失の属性別推定 |
| H10-E10 | H01–09損失→持続・回復 | 専用CSV未記載 | 専用CSV未記載 | 02/05:同一転帰・解除前後と比較期間 |
追加候補7件は未承認のため正式表に混入しない。次工程は上流H10-E01/H01-E01の既存政策・感染・人流入力を照合し、立証条件を満たす実測観測を確定する。分析再開は明示指示後。新台帳なし、Notion未更新。
- 2026-12-19T00:03:35.115+09:00 独立監査追補：[DOT334](../data/audits/DOT-AUD-20261219-334_H05_QUARTERLY_GDP_VINTAGE_REPLAY.json)。H05-E01/E02は全国四半期GDPの候補を明示。X01-19の年度・成長率・物価系列は別。分析停止・候補扱いは不変。

## 第224段階：H10-E01/H01-E01 上流実測入力確定
記録日時（JST）：2026-12-19T00:02:32.072+09:00
研究統合管理ファイル及び第223段階を参照。既存2CSV全行を地域日キーで検査。政策上下限一致を確定日候補とし、不一致は除外。先行陽性報告は同県の暦日差で照合（欠測補間なし）。開始・終了は隣接両日上下限一致のみ。開始前7日と開始日含む7日について政策状態・人流・陽性数の全観測を確認。以下は入力適格性のみ、効果推定なし。
```json
{
  "pref": {
    "rows": 7755,
    "unique": 7755,
    "widthErrors": 0,
    "prefs": 47,
    "dates": 165,
    "period": [
      "2020-01-16",
      "2020-06-28"
    ],
    "exact": 7708,
    "ambiguous": 47,
    "complete": 7708,
    "policy": {
      "0": 6253,
      "1": 1455
    },
    "missingMobility": 0,
    "missingCases": 0,
    "lags": [
      {
        "days": 1,
        "prior": 7661,
        "priorAndMobility": 7661
      },
      {
        "days": 7,
        "prior": 7379,
        "priorAndMobility": 7379
      },
      {
        "days": 14,
        "prior": 7050,
        "priorAndMobility": 7050
      },
      {
        "days": 28,
        "prior": 6392,
        "priorAndMobility": 6392
      }
    ],
    "starts": {
      "2020-04-16": 40,
      "2020-04-07": 7
    },
    "ends": {},
    "eventsWith7days": 47,
    "permission": {
      "NOT_AUTHORIZED": 7755
    }
  },
  "national": {
    "rows": 889,
    "unique": 889,
    "period": [
      "2020-05-10",
      "2022-10-15"
    ],
    "complete": 889,
    "regime": {
      "pre_20220926": 869,
      "transition_20220926": 1,
      "post_20220926": 19
    },
    "quality": {
      "HOLD_MIRROR_UNVERIFIED": 889
    },
    "permission": {
      "NOT_AUTHORIZED": 889
    }
  },
  "sources": [
    {
      "name": "H01_EMERGENCY_STAYHOME_CASES_PREF_DAY_CANDIDATE_20261218.csv",
      "sha": "c4ddc71e268a24bd5e1636d22efc7859cf753152"
    },
    {
      "name": "H01_GOOGLE_MOBILITY_POLICY_EPI_NATIONAL_DAY_CANDIDATE_20261218.csv",
      "sha": "9063ad635a7aefa6fc4a34ec1b5e3a5d3f381a59"
    }
  ]
}
```
県日系列は2020年前半のみ、全国一斉指定日は時点固定効果で識別不能、政策選択には開始イベント単位の比較が必要。stayhomeの定義は原典照合未完了、全国Google系列と同一尺度としない。全国系列は報告制度を分離し、ミラー未検証のため許可しない。次工程は既存政策原典とstayhome出典の照合、開始イベント比較群・事前期間の確定。分析停止、許可変更なし、新規台帳なし、Notion未更新。


## 第225段階：比較群確定候補と精度重視の補完方針
記録日時（JST）：2026-12-19T00:04:33.354+09:00
ユーザー指示：確度の高い分析に必要な不足データは積極的に補完する。既存データ優先は追加取得禁止を意味しない。全仮説で期間・比較群・分母・交絡・直接転帰・属性粒度・推定精度を確認し、不足時は取得を優先する。
P01-6既存統一CSVの2020年区間から解除境界を下限・上限として独立再構築し県日CSV全行照合。4月7日先行指定群と4月16日後発群の比較可能期間を抽出。事前28日は暫定感度検討用。政府原典そのもの及びstayhome定義は未照合。
```json
{
  "intervals": 47,
  "mismatch": 0,
  "group": [
    "28",
    "12",
    "11",
    "27",
    "13",
    "14",
    "40"
  ],
  "windows": [
    {
      "start": "2020-01-16",
      "end": "2020-04-06",
      "treated": 574,
      "comparison": 3280,
      "missing": 0
    },
    {
      "start": "2020-03-10",
      "end": "2020-04-06",
      "treated": 196,
      "comparison": 1120,
      "missing": 0
    },
    {
      "start": "2020-04-07",
      "end": "2020-04-15",
      "treated": 63,
      "comparison": 360,
      "missing": 0
    }
  ],
  "sourceBlob": "c7cf1ac73e5029c6bbb7d9e90396e12f50976cea",
  "joinBlob": "c4ddc71e268a24bd5e1636d22efc7859cf753152"
}
```
追加取得優先：都道府県人口（感染率分母、既存人口系列優先）、検査数・陽性率、地域別感染日次・人流の2021–22年延長、地域別政策強度、ワクチン・変異株・季節性。2020年4月比較は後発群指定前まで、平行トレンド未検証、因果推定なし。新規台帳なし、分析許可変更なし、Notion未更新。


## 第226段階：都道府県人口分母の実数値結合
記録日時（JST）：2026-12-19T00:07:49.157+09:00
既存 data/analysis_ready/priority_population_denominator_20261216.csv（Blob 59fc6ec3f3ae639167f8e8b523b701aad54f80c1）の2020年10月1日総人口候補47県を data/analysis_ready/H01_EMERGENCY_STAYHOME_CASES_PREF_DAY_CANDIDATE_20261218.csv（Blob c4ddc71e268a24bd5e1636d22efc7859cf753152）に結合。10万人当たり新規陽性報告数=報告数×100000/人口。固定年人口は観測日より後のため近似分母、事前人口による感度確認が必要。原典再照合未実施、感染実数とは区別。2021–22人口候補も存在するが地域別日次系列の延長未実施。分析停止・許可変更なし・Notion未更新。
成果：data/analysis_ready/H01_EMERGENCY_STAYHOME_CASES_POPULATION_PREF_DAY_CANDIDATE_20261219.csv
```json
{
  "rows": 7755,
  "prefectures": 47,
  "unique": 7755,
  "populationSum": 126146099,
  "populationRows": 141,
  "readback": true,
  "blob": "34faafd2ac9012d20260a81941ce08f52af708a9",
  "commit": "7c60a36a594b2f848633dbccefed7dcb01337e74"
}
```


## 第227段階：県週長期パネル結合（再実行）
記録日時（JST）：2026-12-19T00:15:43.802+09:00
入力：data/analysis_unified/rh10/collection_v1/P01-6.csv Blob=c7cf1ac73e5029c6bbb7d9e90396e12f50976cea；data/analysis_unified/rh10/collection_v1/P01-7.csv Blob=3fdbea4e2e6090d601929e89d7450a159b3a844c；data/analysis_ready/priority_population_denominator_20261216.csv Blob=59fc6ec3f3ae639167f8e8b523b701aad54f80c1；data/analysis_ready/H01_GOOGLE_MOBILITY_FDMA_PREFECTURE_WEEK_CANDIDATE_20261218.csv Blob=6a0e4939062bf79d8f9232d288e9530131242754
24列入力を列名参照に修正。宣言88・重点89区間、人口141件を結合。週内指定日数上下限を保持、既知初回非指定日は排他的、未知解除境界は下限除外・上限包含。区間外0は既存記録に基づく候補、原典網羅性未確認。週開始年10月人口を近似分母とした。人流6系列を保持。日次延長未実施、報告制度分離、分析停止・許可変更なし、Notion未更新。
成果：data/analysis_ready/H01_POLICY_MOBILITY_CASES_POPULATION_PREF_WEEK_CANDIDATE_20261219.csv Blob=34cbd188d77917c248a8a9be602e216df3a3fd1d 読み戻し一致=true
```json
{"rows":5922,"unique":5922,"years":{"2020":1598,"2021":2444,"2022":1880},"uncertain":47,"missingCases":0,"completePre":5709,"emergencyWeeks":370,"priorityWeeks":527}
```


## 第228段階：地域週次先行流行・季節性補完
記録日時（JST）：2026-12-19T00:18:52.979+09:00
入力 data/analysis_ready/H01_POLICY_MOBILITY_CASES_POPULATION_PREF_WEEK_CANDIDATE_20261219.csv Blob=34cbd188d77917c248a8a9be602e216df3a3fd1d、data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv Blob=0dae8df9d72180557741ebf540c9a326896b55c2。県別同一報告制度内の1～4週前人口10万人当たり報告数、4週平均、既存暦sin/cosを追加。欠測補完なし。全国接種回数・変異株標本を県別値として複製せず、地域別接種率・検査数・陽性率・変異株の取得を保留。E00-12は2024年標本、E00-13は2024年時点累積が中心で対象期間不一致。季節項は週固定効果と共線、同時投入不可。分析停止・許可変更なし、Notion未更新、新規台帳なし。
成果 data/analysis_ready/H01_POLICY_MOBILITY_CASES_PREF_WEEK_LAG_SEASON_CANDIDATE_20261219.csv Blob=87dfc19f0e5d4943996ddb10d1107a1fce53e7a0 読戻し一致。行数=5922、ラグ別有効=5781/5734/5687/5640、4週完備=5640。

- 2026-12-19T01:01:48.413+09:00 独立監査追補（第224～226段階の人流入力）：[DOT-AUD-20261219-336](../data/audits/DOT-AUD-20261219-336_H01_STAYHOME_ORIGINAL_REPLAY.json)。著者保存原本v2の `stayhome` と県日候補7,755/7,755一致、人口付加版は共通列不変。2020年1月6–31日を基準とする外出の百分率偏差の符号を反転した指標。Google住宅地滞在時間とは別。引用v1・保存v2を区別し、HOLD・分析停止は維持。

- 2026-12-19T01:30:58.578+09:00 独立監査追補（第53・227–228段階のGoogle人流）：[DOT-AUD-20261219-337](../data/audits/DOT-AUD-20261219-337_H01_GOOGLE_MOBILITY_OFFICIAL_REPLAY.json)。公式ZIPの日本3年分46,752行と既存ミラーは全バイト一致。県週5,922行×6分類の35,532セルを原本から再計算しすべて一致、有効日数も全件一致。7日揃わない76セルは空欄のまま（公園72・交通駅4）。 第53段階の「公式配信との原本バイト同一性未照合」はこの3ファイルに限り解消。利用条件・HOLD・分析未許可とは別。新規原本公開なし。

- 2026-12-19T02:01:04.655+09:00 独立監査追補（第227段階の指定日数）：[DOT-AUD-20261219-338](../data/audits/DOT-AUD-20261219-338_H01_WEEKLY_POLICY_BOUNDS_REPLAY.json)。上下限の県週5,922件全数一致。「宣言370週」は下限で正、上限で正は375週。差の5県週は5/25解除週（下限0、上限1）。重点527週は上下限共通。全国指定のゼロと地方措置なしは別。分析停止・HOLDは維持。

- 2026-12-19T02:32:46.716+09:00 独立監査追補（第55段階のFDMA列）：[DOT-AUD-20261219-339](../data/audits/DOT-AUD-20261219-339_H01_FDMA_WEEKLY_WORKBOOK_REPLAY.json)。消防庁の保存原本から県週5,922件と全国126週の対象本部数・数値本部数・件数を全数再計算して一致。3/7週の秋田市の空欄は維持。 52本部の公表件数は全国全本部の件数ではない。県全域・搬送困難率に読み替えず、分析未許可を維持。

- 2026-12-19T03:00:42.670+09:00 独立監査追補（第226段階の人口付加）：[DOT-AUD-20261219-340](../data/audits/DOT-AUD-20261219-340_H01_DAILY_CENSUS_PROXY_REPLAY.json)。県日7,755件の陽性報告数・固定人口分母・10万人当たり報告数・宣言上下限が一致。明示的な報告0は5,705件。 2020年10月1日人口は観測後の代理分母。2019年人口の別版は出典確認のみで採用・分析なし。


## 第229段階：地域別交絡要因の原典候補確定
記録日時（JST）：2026-12-19T07:57:08.601+09:00
第228段階及びDOT336–340を確認。既存変数台帳E00-12/13は対象期間・地域粒度不足。追加調査：厚労省 https://www.mhlw.go.jp/stf/covid-19/open-data.html のPCR検査人数は報告定義変更・遡及計上（2022-06-13）・2022-09-27システム上のゼロに注意。県別累積表 https://www.mhlw.go.jp/content/10906000/001052019.pdf は秋田239.3%等、分子分母の捕捉範囲が異なるため真の陽性率として採用不可。VRS仕様 https://www.mhlw.go.jp/content/001238245.pdf と https://www.digital.go.jp/news/snKVI9rx を確認。県別接種日詳細NDJSONを優先（候補URL https://data.vrs.digital.go.jp/vaccination/opendata/latest/prefecture.ndjson、現時点の配信可否未確認）。集計日別累積CSVは接種日と区別。接種回次・年齢・地域・分母を確認後に週末累積接種率候補を算出。変異株県週原典未確定。今回実数値追加0、原典候補・除外条件のみ記録。分析停止・許可変更なし、Notion未更新、新規台帳なし。


## 第230段階：既存県別VRS原本の再発見・取得方針訂正
記録日時（JST）：2026-12-19T07:58:00.327+09:00
旧配信先 https://data.vrs.digital.go.jp/vaccination/opendata/latest/prefecture.ndjson の直接取得は実行環境のDNS失敗。配信終了とは断定しない。GitHub tree全件（truncated=false）を確認し、既存 data/raw/vrs/001244169.zip（4,791,183 bytes）と data/analysis_unified/rh10/collection_v1/E00-13_age_daily_vrs_20240409/MANIFEST.json を再発見。原典 https://www.mhlw.go.jp/content/001244169.zip 。既存manifestによれば原本830350行、県別集約496928行、47県、接種回次1–7、medical_worker=false、死亡フラグ両区分、年齢3区分、計423899226回。第229段階の地域粒度不足は既存詳細系列に限り訂正。全国日次DOT275とは別原本。県別圧縮集約 H01_VRS_prefecture_age_daily.csv.gz（1996781 bytes）を次回優先使用し、原本との照合、日付定義・欠測規則・分母の適合確認後、県週接種回数及び人口当たり累積記録回数候補を結合する。医療従事者除外のため全住民接種率と呼ばない。今回manifestとファイル存在確認のみ、圧縮本体再展開・実数値結合未実施。分析停止・許可変更なし、Notion未更新、新規台帳なし。


## 第233段階：県別VRS gzip完全展開
記録日時（JST）：2026-12-19T08:01:05.760+09:00
第231–232段階の展開障害を解消。入力 data/analysis_unified/rh10/collection_v1/E00-13_age_daily_vrs_20240409/H01_VRS_prefecture_age_daily.csv.gz Blob=847f4ccad459c3aa7572fe1724357d4e3ccbb5fb。展開14913605 bytes、gzip ISIZE一致、CRC32=4020652647一致、496928行（manifest一致）。先頭2021-04-12、末尾2024-03-30。列 date,prefecture,age,dose,deceased,count。原典 https://www.mhlw.go.jp/content/001244169.zip 。manifestでは医療従事者除外、欠測は空欄でゼロではない。今回原本ZIPとの独立再照合・全行数値検査・週次集計・結合は未実施。次は全行キー・数値・総数423899226照合後、県週別観測記録件数を回次別に集計し、欠測と部分観測を区別する。分析停止・許可変更なし、Notion未更新、新規台帳なし。


## 第234段階：VRS全数検査・県週回次別集計
記録日時（JST）：2026-12-19T08:02:10.706+09:00
第233段階の入力Blob 847f4ccad459c3aa7572fe1724357d4e3ccbb5fbを再展開。496928行、複合キー重複0、空欄0、列数・日付解析・件数形式異常0、47県、年齢3区分、回次1–7、死亡フラグ2区分。総件数423899226（manifest一致）。月曜始まり県週回次別に年齢・死亡フラグを合算し、観測日のみ集計、欠測ゼロ補完なし。出力 data/analysis_ready/H01_VRS_PREF_WEEK_DOSE_OBSERVED_CANDIDATE_20261219.csv、commit 7ea0503b2507cac899915f21c49a4d2e2281a3e9。読み戻し結果 {"rows":31813,"sum":423899226,"n":496928,"days":{"1":281,"2":462,"3":774,"4":1275,"5":2156,"6":4684,"7":22181},"keys":31813,"sha":"df147f56cf077ed078472b565653293044035ae3"}。原典 https://www.mhlw.go.jp/content/001244169.zip 。原典ZIP独立照合、5,922県週パネル結合、接種率推定未実施。観測日数は全区分の完全性を保証しない。分析許可変更なし、Notion未更新。


## 第235段階：VRS県週パネル回次別結合
記録日時（JST）：2026-12-19T08:03:16.453+09:00
入力Blob VRS=df147f56cf077ed078472b565653293044035ae3、県週パネル=34cbd188d77917c248a8a9be602e216df3a3fd1d。県週キー5922×7回次=41454行の縦持ち補助CSV data/analysis_ready/H01_VRS_POLICY_PANEL_PREF_WEEK_DOSE_CANDIDATE_20261219.csv、Blob bf002afc6826c8ed214ff08f1576d29a051fe46f、commit 6cce851ae82a00dd4eb9b5795232ffd2a1b214d9、全内容読み戻し一致。県週観測3666、原本開始前2256、開始後全回次欠測0。回次別観測3666/3525/2115/939/41/0/0、7日観測3360/3235/1967/862/0/0/0、件数97724739/97171347/82727196/37016141/102/0/0。週次欠測は空欄、累積は観測件数のみを加算し既観測累積を維持（真の累積ではない）、初回観測以前は空欄。前週末累積及び当該週人口10万人当たり件数を算出。医療従事者除外、人口は年次代理分母、接種率と呼ばない。元パネル全列の複製はせず県週キーで結合可能な補助表。原典ZIP独立照合未実施、分析停止・許可変更なし、Notion未更新。次は県別検査人数の期間・定義・原典取得を優先。


## 第236段階：県別検査累積差分候補
記録日時（JST）：2026-12-19T08:04:39.234+09:00
既存E00-4原本2系列は全国、統一CSVは北区12週のみ。追加取得 https://github.com/kaz-ogiwara/covid19/blob/master/data/prefectures.csv Blob=48b34017dd8b8954886253eda1cadef6dfbf48b7、15412行、47県、peopleTested数値15289行、末尾2021-01-30。県週パネル重複期間2020-05-11～2021-01-24の37週×47県について前日曜・当週日曜の累積候補差分を保存。{"UNVERIFIED_CUMULATIVE_DIFFERENCE":1733,"NEGATIVE_REVISION":6}。負差分保持、検査実施週の真値・陽性率とは認定しない。成果 data/analysis_ready/H01_TOYOKEIZAI_TESTED_PREF_WEEK_CANDIDATE_20261219.csv Blob=7e6c656f06b47c4a08a856c0e07fa60a7a3e5c30 commit=be10ffeddf9d0a7e1a4ac252ba4dab3daec131ad 読戻し=true。厚労省 https://www.mhlw.go.jp/content/10906000/001090081.pdf は捕捉範囲不一致、秋田247.9%。週別直接集計の例 https://www.mhlw.go.jp/content/10906000/001033866.pdf は対象期間外。次は公式週別PDFの対象期間探索と差分照合、2021-02以降補完。分析停止・許可変更なし、Notion未更新。


## 第237段階：厚労省県週PCR実施件数の直接取得
記録日時（JST）：2026-12-19T08:05:53.908+09:00
原典 https://www.mhlw.go.jp/content/10906000/000877418.pdf、掲載元 https://www.mhlw.go.jp/stf/newpage_23287.html 。2021-12-27～2022-01-02、回答締切2022-01-06、公表2022-01-07、暫定値。47県47行、合計195293で原典一致。成果 data/analysis_ready/H01_MHLW_PCR_PREF_WEEK_CANDIDATE_20261219.csv Blob=72c5dfbdcceeb199a6b4d6a2f97b4725dc39f5df commit=ae5c554c14465ce1969bca2aa1befd3df331dc35 読戻し=true。人数と件数は別系列、陽性率算出なし。既存東洋経済系列との重複なし、直接照合未実施。対象内残88週、異種候補を含む期間カバー38/126週。次は日別報道発表の週次PDFリンクを探索し直接集計系列を拡張。分析停止・許可変更なし、Notion未更新。


## 第238段階：国立保健医療科学院アーカイブから県週PCR追加
記録日時（JST）：2026-12-19T08:06:59.585+09:00
原典転載 https://h-crisis.niph.go.jp/wp-content/uploads/2022/02/000896611.pdf、2022-01-31～02-06、回答締切02-10、公表日未確認のため空欄。47県合計1073516原典一致。既存CSV data/analysis_ready/H01_MHLW_PCR_PREF_WEEK_CANDIDATE_20261219.csv に追記、計94行、commit=5f3ed20af2c4e13726b5fc0c77814f661e896af5 読戻し=true。追加候補 https://h-crisis.niph.go.jp/wp-content/uploads/2022/03/000911500.pdf (02-28～03-06) と https://h-crisis.niph.go.jp/archives/282675/ (01-24～01-30) を発見、未抽出。異種系列込み39/126週、残87週、公式直接系列2/126週。分析停止・許可変更なし、Notion未更新。


## 第239段階：県週PCR追加取得
記録日時（JST）：2026-12-19T08:07:42.058+09:00
原典転載 https://h-crisis.niph.go.jp/wp-content/uploads/2022/03/000911500.pdf、2022-02-28～03-06、回答締切03-10、公表日未確認。47県合計997494原典一致。既存CSV data/analysis_ready/H01_MHLW_PCR_PREF_WEEK_CANDIDATE_20261219.csv 計141行、重複0、9列、commit=1eae11ab0464bebbe6978c0571d7a7ae978dd248、読戻し=true。01-24～01-30候補 https://h-crisis.niph.go.jp/archives/282675/ はアクセス不能、未取得。異種系列込み40/126週、残86週、公式直接系列3/126週。分析停止・許可変更なし、Notion未更新。


## 第240段階：県週PCR追加取得
記録日時（JST）：2026-12-19T08:08:41.868+09:00
原典転載 https://h-crisis.niph.go.jp/wp-content/uploads/2022/09/000980965.pdf、2022-08-15～08-21、回答締切08-25、公表日未確認。47県合計1173741原典一致。既存CSV data/analysis_ready/H01_MHLW_PCR_PREF_WEEK_CANDIDATE_20261219.csv 計188行、重複0、9列、commit=6e18d650ea3bd9d5773eeebc1fbe978312aeff55、読戻し=true。08-08～08-14原典 https://h-crisis.niph.go.jp/wp-content/uploads/2022/08/000977686.pdf は掲載元 https://h-crisis.niph.go.jp/archives/317583/ で確認、公表08-19、PDFアクセス不能。対象外12月2週は除外。異種系列込み41/126週、残85週、公式直接系列4/126週。掲載一覧の一括取得は未達。分析停止・許可変更なし、Notion未更新。


## 第241段階：検査系列の定義境界再確認
記録日時（JST）：2026-12-19T08:09:17.110+09:00
第91回ADB資料 https://h-crisis.niph.go.jp/wp-content/uploads/2022/07/20220722104139_content_10900000_000967338.pdf#page=57 により2022-04-04以降のADB検査件数はPCR件数に抗原検体採取人数を加えた系列と確認。PCR単独週次資料とは区別する。 https://h-crisis.niph.go.jp/wp-content/uploads/2023/04/20230407114045_content_10900000_001069223.pdf#page=6 は陽性者数・検査件数比が報告遅延等で100%超となる旨を明記。2022-01-24～01-30のPCR単独資料は https://h-crisis.niph.go.jp/archives/282675/ の検索索引で2022-02-11掲載を確認したが本文取得不能、数値未取得。新規数値0、公式4/126週、異種込み41/126週のまま。一括取得未達。分析停止・許可変更なし、Notion未更新。


## 第242段階：ADB複数週資料の取得経路確認
記録日時（JST）：2026-12-19T08:10:06.011+09:00
厚労省 https://www.mhlw.go.jp/content/10900000/000970018.pdf#page=47 および https://www.mhlw.go.jp/content/10900000/000945975.pdf#page=44 に2020-03-30～08-02の18週の県別表を確認。前者の検索抽出では全国・北海道18週のみ数値表示、全47県の完全抽出未達。対象パネルとの重複12週（05-11～08-02）、564県週候補。 https://www.mhlw.go.jp/content/10900000/000983440.pdf#page=50 も同種。 https://www.mhlw.go.jp/content/10900000/001005814.pdf#page=6 は抗原追加03-21、000945975は03-28と記載。第241段階の04-04一律適用不可、資料別定義保持。新規保存数値0、公式直接PCR4/126週、異種込み41/126週のまま。次はPDF全ページ表抽出、後続期間の同種表探索。分析停止・許可変更なし、Notion未更新。


## 第243段階：2021年前半のADB検査系列候補拡張
記録日時（JST）：2026-12-19T08:10:48.079+09:00
原典 https://www.mhlw.go.jp/content/10900000/000803139.pdf#page=32 （2020-11-23～2021-03-21、17週）と https://www.mhlw.go.jp/content/10900000/000928851.pdf#page=49 （2021-03-01～06-20、16週）の検索抽出を確認。重複3週の全国・北海道の件数および比率12セル一致。合計30週、1410県週候補、既存未取得期間21週987県週。検索結果は全国・北海道のみ完全表示のため全県抽出未達。2022年資料000948573等の検索要約に年誤認（2021-12-27の既取得195293件と一致する列を2020年と表記）を確認、年は原表確認必須。新規数値保存0、公式直接4/126週、異種込み41/126週のまま。分析停止・許可変更なし、Notion未更新。


## 第245段階：既存陽性率復元成果の適用範囲確認
記録日時（JST）：2026-12-19T08:12:31.369+09:00
既存 .github/workflows/recover-positivity-pdf-20261208.yml と data/audits/positivity_pdf_20261208/manifest.json を確認。原典 https://www.mhlw.go.jp/content/10900000/000983452.pdf、3512683 bytes、既存manifest読戻し一致、33・34頁は画像主体（抽出語3/2）。data/processed/E00_4_KITA_POSITIVITY_IMAGE_VERIFIED_20261209.csv は東京都北区のみ12週（2022-06-06～08-22）、都道府県への転用不可。data/audits/E00_4_POSITIVITY_DEFINITION_AUDIT_20261208.json は累積比率の分母不一致を既にHOLD判定。第244段階の取得経路障害を踏まえ、既存復元処理の取得・ハッシュ・保存方式は再利用可能だが対象30週の原本は確認したツリーに該当ファイルなし。新規実数値0、公式4/126週、異種込み41/126週。次は対象PDFの取得専用処理を準備し、実行権限と結果を確認する。分析停止・許可変更なし、Notion未更新。


## 第246段階：ADB検査PDF一括取得ワークフロー実装
記録日時（JST）：2026-12-19T08:13:52.606+09:00
.github/workflows/recover-adb-testing-pdfs.yml を新規実装、commit=3f1437c58331c849e713f94865046b68e8604429、読み戻し完全一致。対象000803139 p32、000928851 p49、000970018 p47、000945975 p44、000983440 p50（厚労省content/10900000）。取得・PDF形式・64MiB上限・SHA256保存後照合・座標付き文字・画像・JST manifest、個別失敗記録、30日artifact、contents readのみ。原典既知ハッシュとの独立照合は未実装。push実行照会結果={"workflow_runs":[{"id":50408457717,"name":"Recover ADB testing PDFs","status":"in_progress","conclusion":null,"run_number":1,"jobs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50408457717/jobs","logs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50408457717/logs","workflow_id":459849373}]}。実行成功・原本取得未確認、実数値追加0。公式4/126週、異種込み41/126週。次は実行状況確認と成果物抽出、起動されない場合は手動実行可否確認。分析停止・許可変更なし、Notion未更新。


## 第247段階：ADB原本取得成功・独立ZIP検査
記録日時（JST）：2026-12-19T08:15:10.008+09:00
run 50408457717/job 155528547732 SUCCESS。artifact 17276471378、56903177 bytes、SHA256（GitHub報告）9030751950fec95031c4efa1aef97a5307bd8e5f00d752991662189671ce6d57、期限2027-01-18 08:13:56 JST。ZIP実体取得、16ファイル、CRC全件PASS、manifestのPDF SHA256 5/5独立再計算一致。原典取得時刻2026-12-19T08:13:56.818502+09:00。座標語数1766/1664/1876/1876/1876、計9058。全5ページに検査実施件数・陽性者数/検査件数の表を確認。後3資料の冒頭全国数値が同一で重複資料の可能性あり。次は座標表抽出、期間・定義・全国値照合、重複排除。実数値追加0、正式分析停止維持、Notion未更新。原本は期限付きartifactであり恒久保存未完了。


## 第248段階：ADB対象5ページ全数抽出・重複監査
記録日時（JST）：2026-12-19T08:17:14.150+09:00
artifact 17276471378 のPDFをpdftotext -layoutで再抽出。000803139 p32 2020-11-23開始17週、000928851 p49 2021-03-01開始16週、000945975 p44 / 000970018 p47 / 000983440 p50 は2020-03-30開始18週の再掲載。各48地域行（全国+47県）、全87週の県合計と全国値一致。4176地域週（全国含む）から重複1872を除き2304、重複値不一致0。県のみ2256行48週、対象パネル期間内1974行42週。日付年は曜日と歴史的期間に基づく。2022年3月28日以降の抗原検査追加の原典注記を確認。比率は真の陽性率ではない。CSV恒久保存・既存パネル結合は未完了、正式分析停止維持。


## 第251段階：ADB生成CSV実体検査・転送制約
記録日時（JST）：2026-12-19T08:20:40.318+09:00
会話成果物 H01_ADB_TESTING_PREF_WEEK_CANDIDATE_20261219.csv 実体128974 bytes、SHA256=5ad2ea10500da7399eb5982234017f78b92a89c5ea7e80a76e670c604d0791f9。2256行7列、48週各47県、2020-03-30～2021-06-14、欠測0、重複0、対象期間1974行。Files経由では1000行に切り詰められ、県コード先頭ゼロも消失するため転送に不採用。GitHub恒久保存未完了。次は既存Actions取得処理にCSV生成・保存工程を追加するか、完全なバイト転送経路を確保する。分析停止維持。


## 第252段階：ADB CSV再現・恒久保存処理実装
記録日時（JST）：2026-12-19T08:24:06.784+09:00
原典5PDFからpdftotext -layoutで独立再生成、2256行、全国合計全一致、重複値不一致0、既存CSVとバイト完全一致 SHA256=5ad2ea10500da7399eb5982234017f78b92a89c5ea7e80a76e670c604d0791f9。既存 .github/workflows/recover-adb-testing-pdfs.yml にcheckout、poppler、抽出、固定SHA256検証、対象CSVのみgit commit/pushを追加。contents writeに変更。commit=302a95abc085727d0501de0a181897c9d4ebe9f3、読戻し一致。実行照会={"workflow_runs":[{"id":50409906995,"name":"Recover ADB testing PDFs","status":"queued","conclusion":null,"run_number":2,"jobs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50409906995/jobs","logs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50409906995/logs","workflow_id":459849373}]}。恒久保存は実行成功・CSV読戻しまで未確定。次は実行確認と既存パネル結合。分析停止維持。


## 第253段階：検査系列別結合・不足範囲確定
記録日時（JST）：2026-12-19T08:25:33.330+09:00
既存5922県週キーに東洋経済1739行と厚労省PCR188行を別列で左結合、負の累積差6件は品質フラグ付き保持、欠測は空欄、NOT_AUTHORIZED。成果 data/analysis_ready/H01_TESTING_SOURCE_SEPARATE_PREF_WEEK_CANDIDATE_20261219.csv 5922行、commit 96302ac6e2fdcdf7c1b79ad6c2a4c35b0aca4b74、読戻し完全一致。ADB予定42週1974行のうち東洋経済重複21週987行、3系列の候補和集合62週2914行、未補完64週3008行（2021-06-21以降、既取得4週除く）。ADB恒久保存run 50409906995は実行中、未結合。系列定義の混合禁止、正式分析停止維持。次はADB保存確認・結合、2021年6月以降の不足原典を優先。


## 第254段階：ADB恒久保存確認・3系列実数値結合
記録日時（JST）：2026-12-19T08:27:12.825+09:00
run 50409906995/job 155533421029 SUCCESS。ADB CSV 2256行、blob ee713acc832a650ab4c57beed6d903a9f1b27f15、キー重複0、件数・比率欠測0。既存 H01_TESTING_SOURCE_SEPARATE_PREF_WEEK_CANDIDATE_20261219.csv にADB件数・公表比率・原典IDの3列を追加、5922行、1974行結合、東洋経済重複987行、3系列和集合2914行62週、未補完3008行64週。commit 6779e598382aebc8e04ef4b1e9df03fbdb189dd4、読戻し完全一致。比率は真の陽性率ではなく系列混合禁止。分析許可変更なし。次は2021-06-21以降のADB原典補完。今回原本PDF恒久保存は未確認、CSVのみ確認。


## 第255段階：ADB追加26週原典候補・取得処理
記録日時（JST）：2026-12-19T08:28:22.772+09:00
原典候補 https://www.mhlw.go.jp/content/10900000/000928851.pdf#page=50 (16週)、https://www.mhlw.go.jp/content/10900000/000940726.pdf#page=48 (18週)、https://www.mhlw.go.jp/content/10900000/000892283.pdf#page=47 (16週)。2021-06-21～12-19の26週1222県週候補、年は原典再確認必要。既存取得処理を再利用した追加workflow .github/workflows/recover-adb-testing-extension.yml commit 02b6cbe6608dd2ac048015b5e425ed960eded136、読戻し一致。原典別2350行を保持、全国合計検証、既存CSV上書きなし。実行照会 {"workflow_runs":[{"id":50410478668,"name":"Recover ADB testing PDFs","status":"in_progress","conclusion":null,"run_number":1,"jobs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50410478668/jobs","logs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50410478668/logs","workflow_id":459860273}]}。新規実数値未確定、充足62/126週維持、分析停止維持。次は実行結果と原典年・県順・重複数値照合。


## 第256段階：検査系列の重複実数値照合・残存範囲確定
記録日時（JST）：2026-12-19T08:29:24.102+09:00
run 50410478668/job 155535367648 起動確認、artifact未生成。既存 H01_TESTING_SOURCE_SEPARATE_PREF_WEEK_CANDIDATE_20261219.csv 全5922行再読込、東洋経済累積差とADB件数の重複987行中完全一致7、不一致980、負差4。別定義のため代替・混合不可。欠測3008行、追加26週成功後の残1786行38週（2021-12-20、2022-01-03～10-03のうち既取得4週を除く）。現時点新規実数値0、62/126週維持。分析停止維持。


## 第257段階：ADB追加原典取得・抽出成果の独立検証
記録日時（JST）：2026-12-19T08:30:31.160+09:00
run 50410478668 SUCCESS。原典artifact 17277046941（3 PDF、51830032 bytes）、抽出artifact 17276138779（14428 bytes、SHA256 5d23bea7823e7274f11745500337b8efc5cce0d394b582dd9d32b9f31b8e6d2c）を取得しZIP CRC・SHA一致。抽出2350行、1222固有都道府県週、重複1128行の件数・比率不一致0。2021-06-21～12-13週。原典ID 000928851 p50、000940726 p48、000892283 p47。実行ログで50表週の全国合計一致確認。原典ZIPの独立再抽出と既存パネルへの永続結合は未実施。結合後の異種系列充足見込み4136/5922（88/126週）。分析停止維持。


## 第258–259段階：ADB追加統合・全数読戻し確認
記録日時（JST）：2026-12-19T10:50:28.655+09:00
workflow commit 77a15c5ac2f5790af44a5117b47411bae4c644b1、run 50427625412/job 155592984772 SUCCESS。追加1222県週の永続保存確認。全数再照合 {"sourceRows":3478,"sourceUnique":3478,"panelRows":5922,"panelUnique":5922,"mismatch":0,"permissions":["NOT_AUTHORIZED"],"sourceBlob":"079c1dd97a17fdc6bd60506fbce34ce7cb20b122","panelBlob":"2de108f77df97be2e2de7b208047e7c024f801de"}。ADB3196/5922、厚労省PCR188、東洋経済1739、異種和集合4136/5922（88/126週）、不足1786行38週。欠測ゼロ補完なし、系列混合禁止、分析停止維持。次は2021-12-20以降の不足原典取得。前段階の管理正本更新失敗を今回補記。


## 第260段階：2022年前半ADB検査原典取得処理
記録日時（JST）：2026-12-19T10:51:55.240+09:00
原典 https://www.mhlw.go.jp/content/10900000/000977535.pdf#page=53 および https://www.mhlw.go.jp/content/10900000/000964383.pdf#page=52 。2021-12-20開始18週846県週、既取得PCR3週141件、新規和集合705件見込み。既存workflow更新 commit 8907d304c7e3f5735a0a66bbce96950d2486bf2a、読戻し一致。全国合計・重複一致・先頭3週全国値・結合件数検査を設定。実行照会 {"workflow_runs":[{"id":50427955779,"name":"Recover ADB testing PDFs","status":"queued","conclusion":null,"run_number":3,"jobs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50427955779/jobs","logs_url":"https://api.github.com/repos/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/50427955779/logs","workflow_id":459860273}]}。実数値保存未確認、現時点4136/5922維持。抗原追加境界は原典別確認、系列混合禁止、分析停止維持。


## 第261段階：残存期間原典探索・定義再確認
記録日時（JST）：2026-12-19T10:53:12.294+09:00
2022-04-25以降の原典探索。https://www.mhlw.go.jp/content/10900000/000955783.pdf#page=17 は3月21日以降PCR件数に抗原検体採取人数を追加と明記。https://www.mhlw.go.jp/content/10900000/001015872.pdf#page=1 は2022年11月までのグラフを収録するが全47県週次数表未確認。グラフからの推測抽出禁止。実行状態 [{"id":155594065309,"status":"in_progress","conclusion":null}]。新規数値未確定、4136/5922維持。分析停止維持。


## 第262段階：2022年前半ADB永続保存・全数照合
記録日時（JST）：2026-12-19T10:54:11.110+09:00
run 50427955779 SUCCESS。全数再照合 {"source":4324,"sourceUnique":4324,"panel":5922,"panelUnique":5922,"mismatch":0,"adb":4042,"union":4841,"missing":1081,"missingWeeks":["2022-04-25","2022-05-02","2022-05-09","2022-05-16","2022-05-23","2022-05-30","2022-06-06","2022-06-13","2022-06-20","2022-06-27","2022-07-04","2022-07-11","2022-07-18","2022-07-25","2022-08-01","2022-08-08","2022-08-22","2022-08-29","2022-09-05","2022-09-12","2022-09-19","2022-09-26","2022-10-03"],"permissions":["HOLD","NOT_AUTHORIZED"],"sourceBlob":"4ec3dbc9890be0454596c098f944926a82413cfc","panelBlob":"054f90f73394c45bf1b87709bc53b0a4f128bc16"}。追加846県週、異種和集合増705件。系列混合・欠測補完なし。原典PDF独立再抽出未実施。分析停止維持。


## 第263段階：2022年4月末原典追加取得処理
記録日時（JST）：2026-12-19T10:57:02.151+09:00
原典 https://www.mhlw.go.jp/content/10900000/000937640.pdf#page=54 の14週表から未取得4/25週のみ47県抽出する処理を既存workflowに設定。全国値照合、既存キー非重複、読戻し検査。commit c1b2d1323db4bba531523f100f30817baa8776f5、実行照会 {"workflow_runs":[]}。他の検索資料000940725 p7、000942843 p6、000990084 p6、000992296 p6 は主要11県のみの表で全県補完不可。新規数値保存未確認、4841/5922維持。分析停止維持。


## 第264段階：追加47県週永続保存確認
記録日時（JST）：2026-12-19T10:58:35.065+09:00
run 50428479093/job 155595796898 SUCCESS。パネル5922行、固有5922、ADB4089、異種和集合4888、残1034（22週、2022-05-02～10-03、8/15週除く）。blob 467240605fd443ec9e1aea234452e362433a49e4。原典独立再抽出未実施。系列混合禁止、分析停止維持。


## 第265段階：主要11県ADB部分補完
記録日時（JST）：2026-12-19T10:59:45.539+09:00
原典 https://www.mhlw.go.jp/content/10900000/000992296.pdf#page=6 の検索抽出から2022-08-22、08-29、09-05各11県、33県週を既存パネル別3列に追加。commit 3e7f82fe75623665c22f677c7c86faba835e1c2c。5922行維持、異種候補和集合4921/5922、残1001。全県週104のまま、部分3週。原典PDF独立再抽出未実施、比率100%超保持、分析停止維持。000942844、000955784、000922116は既取得期間、001014453はグラフのみ確認。


## 第266段階：主要11県7–8月追加補完
記録日時（JST）：2026-12-19T11:01:31.473+09:00
原典 https://www.mhlw.go.jp/content/10900000/000977553.pdf#page=6 および https://www.mhlw.go.jp/content/10900000/000979769.pdf#page=6 。重複22県週44数値一致、固有44県週追加。既存別系列列に保存、commit a441eab6b4e98565b7d599c2acabc230d6e7edb7。異種和集合 4965/5922、残957。3/21以降抗原検体採取人数を追加、比率100%超保持、PDF独立再抽出未実施、分析停止維持。


## 第267段階：主要11県6–7月・9月補完
記録日時（JST）：2026-12-19T11:03:16.676+09:00
原典 https://www.mhlw.go.jp/content/10900000/000970017.pdf#page=5 および https://www.mhlw.go.jp/content/10900000/001000566.pdf#page=6 。66県週132数値追加、既存値上書きなし、commit 39f325d49d6f930837cd7e5e1d755059e7140f80、読み戻し true。異種和集合 5031/5922、残891。9/26全数届出変更、原典の陽性者数は9/26まで自治体発表、以後HER-SYS。PDF独立再抽出未実施、分析停止維持。


## 第268段階：主要11県5月補完
記録日時（JST）：2026-12-19T11:04:42.990+09:00
第86回ADB原典 https://www.mhlw.go.jp/content/10900000/000945974.pdf#page=6 の表から5/2、5/9、5/16の33県週66数値追加。既存値上書きなし、commit f40b6e47c6df58dab10a5f96c2826153ba8eb4a8、読み戻し true。異種和集合 5064/5922、残858。PCRと抗原混合指標、公表比率は真の陽性率ではない。PDF独立再抽出未実施、分析停止維持。


## 第269段階：5–6月検査部分補完
記録日時（JST）：2026-12-19T11:05:56.633+09:00
原典 https://www.mhlw.go.jp/content/10900000/000955783.pdf#page=6 および https://www.mhlw.go.jp/content/10900000/000964382.pdf#page=6 の検索抽出から5週27県週54数値追加。commit 880335c58d977c8d9c450cf578dabf4a9f783c78、読戻し true。異種和集合 5091/5922、残831。全県表未取得、PDF独立再抽出未実施、分析停止維持。


## 第270段階：最終未取得週の部分補完
記録日時（JST）：2026-12-19T11:07:12.055+09:00
原典 https://www.mhlw.go.jp/content/10900000/001005814.pdf#page=6 から10/3週11県22数値追加。全国760258件、27.4%。commit aa5f0b5abdc97dcc7a15ac9e6cbeaab5d37a00fa、読戻し true。異種和集合5102/5922、残820、全126週に少なくとも1県。全県原典未取得、独立PDF再抽出未実施。全県候補 https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00035.html のExcel版は比率指標の可能性があり検査件数の収録未確認。分析停止維持。


## 第271段階：6指標Excel原本一括検査
記録日時（JST）：2026-12-19T11:08:36.425+09:00
厚労省 https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00035.html の2022年5–10月Excelを列挙、原本・SHA256・全シート全セルをartifactに保存するworkflowを追加。commit b37310373562e7e812b2727598ba540bfa623440。検査件数収録未確認、数値追加なし、5102/5922維持、分析停止維持。


## 第272段階：6指標Excel全原本検査
記録日時（JST）：2026-12-19T11:10:40.768+09:00
run 50429713706 SUCCESS、artifact 17285159330、27/27原本取得、ZIP CRC PASS、原本SHA256 27/27一致。比率列1269/1269数値、対象週末2022-04-24～10-23（5/1重複、5/8以降連続）。検査実数列なし、陽性者数の対象週も異なるため逆算禁止。原典注記は真の陽性率ではない。別系列CSV抽出workflow更新 d38c2baf091309df76e84002fbe9da88bc6f0ac5。重複週は検証対象、現時点で保存未確認。実数充足5102/5922維持、分析停止。

追記：5/1週の異なる公表版を保持するため一意キーを週・県・公表日へ変更。commit 66345c27c97243887466ece56e0a9a0344c8d7cb。1269公表版行、1222固有県週（26週）。


## 第273段階：残存検査実数欠測の全数再集計
記録日時（JST）：2026-12-19T11:12:19.975+09:00
既存検査別系列パネル blob 409dac2fd46c7dcf5ac70ff9aa0baf46f8b4b2c9 の5922行を再集計。異種和集合5102、欠測820、22週。5/23・5/30・6/6各42、6/13・6/20各41、その他17週各36。5–6月の5週で208件、その他612件。全県原典取得を優先し、比率から逆算しない。run 50429972814 は checkout 実行中、比率CSV保存未確認。数値追加なし、分析停止維持。


## 第274段階：公表検査比率CSV保存確認
記録日時（JST）：2026-12-19T11:13:45.015+09:00
run 50429972814 は並行更新によるpush拒否でfailure。ただし対象CSV data/analysis_ready/H01_MHLW_CASE_TEST_RATIO_PREF_WEEK_CANDIDATE_20261219.csv を現行branchから取得、blob 41c8a33eee9958a0c25c68d9bdae45e4b37f168d、1269行、9列、数値異常0、公表版キー1269、県週キー1269、27週、全NOT_AUTHORIZED。前段階の26週1222との不一致は原典日付照合が必要。週・公表日別件数 {"2022-04-18|2022-04-24|2022-05-02":47,"2022-04-25|2022-05-01|2022-05-10":47,"2022-05-02|2022-05-08|2022-05-13":47,"2022-05-09|2022-05-15|2022-05-20":47,"2022-05-16|2022-05-22|2022-05-27":47,"2022-05-23|2022-05-29|2022-06-03":47,"2022-05-30|2022-06-05|2022-06-10":47,"2022-06-06|2022-06-12|2022-06-17":47,"2022-06-13|2022-06-19|2022-06-24":47,"2022-06-20|2022-06-26|2022-07-01":47,"2022-06-27|2022-07-03|2022-07-08":47,"2022-07-04|2022-07-10|2022-07-15":47,"2022-07-11|2022-07-17|2022-07-22":47,"2022-07-18|2022-07-24|2022-07-29":47,"2022-07-25|2022-07-31|2022-08-05":47,"2022-08-01|2022-08-07|2022-08-15":47,"2022-08-08|2022-08-14|2022-08-19":47,"2022-08-15|2022-08-21|2022-08-26":47,"2022-08-22|2022-08-28|2022-09-02":47,"2022-08-29|2022-09-04|2022-09-09":47,"2022-09-05|2022-09-11|2022-09-16":47,"2022-09-12|2022-09-18|2022-09-26":47,"2022-09-19|2022-09-25|2022-10-03":47,"2022-09-26|2022-10-02|2022-10-07":47,"2022-10-03|2022-10-09|2022-10-14":47,"2022-10-10|2022-10-16|2022-10-21":47,"2022-10-17|2022-10-23|2022-10-28":47}。比率から実数逆算禁止、実数5102/5922維持、分析停止。


## 第275段階：公表比率抽出処理・県週結合監査
記録日時（JST）：2026-12-19T12:56:43.747+09:00
既存workflow inspect-mhlw-six-indicators.yml は原典Sheet1[6][12]から対象週末を抽出、公表日と区別、SHA256検査を実装。artifact 17285159330 の存在確認。原本セル独立再読込未実施、26/27週差は保留。現行検査実数パネル d05b874da6dc9bd5e8b5c1be8b2a1f91b4d117a4 と比率CSV 41c8a33eee9958a0c25c68d9bdae45e4b37f168d の県週キー全数照合 {"panel":5922,"ratio":1269,"matched":1175,"outside":94,"countUnion":5130,"ratioOnly":792,"neither":0,"ratioAboveOne":34,"allRatioAboveOne":34}。比率のみの行は実数充足に算入しない。原典日付確定まで比率の正式結合・分析停止。新規台帳なし。


## 第276段階：Excel原典独立セル監査実装
記録日時（JST）：2026-12-19T12:58:34.238+09:00
既存 inspect-mhlw-six-indicators.yml に原本直接再読込、SHA256、M7原文、県名・M9:M55数値、対象週末、100%超件数の全数照合を追加。commit 2390ba1e6be7718efda1a8514d7e828186f77bb4、workflow読み戻し一致。実行状況 [{"id":50440574092,"status":"in_progress","conclusion":null}]。原典監査結果未確定、実数新規追加なし、5130/5922維持、比率逆算禁止、分析停止維持。


## 第277段階：原典独立セル監査確定・期間訂正
記録日時（JST）：2026-12-19T13:00:46.666+09:00
run 50440574092/job 155635616180 SUCCESS。原本27、SHA256全一致、M7対象週末・県名・M列比率1269行全一致。2022-04-24～10-23の27固有週を確定、第272段階の26週1222件記述を訂正。100%超34件は原典値維持。原本artifact 17290495770、監査artifact 17290062127。現行CSV再集計 {"panel":5922,"ratio":1269,"uniqueRatio":1269,"missing":792,"ratioOnly":792,"above100":34,"by":{"2022-05-02":36,"2022-05-09":36,"2022-05-16":36,"2022-05-23":36,"2022-05-30":36,"2022-06-06":36,"2022-06-13":36,"2022-06-20":36,"2022-06-27":36,"2022-07-04":36,"2022-07-11":36,"2022-07-18":36,"2022-07-25":36,"2022-08-01":36,"2022-08-08":36,"2022-08-22":36,"2022-08-29":36,"2022-09-05":36,"2022-09-12":36,"2022-09-19":36,"2022-09-26":36,"2022-10-03":36}}。実数逆算禁止、異種系列別保持、分析停止維持。新規台帳なし。


## 第278段階：週間PCR実数原典追加特定
記録日時（JST）：2026-12-19T13:04:01.673+09:00
厚労省報道発表の週間PCR総実施件数リンク掲載を確認。2022-05-02 https://www.mhlw.go.jp/stf/newpage_25686.html 、05-30 https://www.mhlw.go.jp/stf/newpage_26248.html 、06-13 https://www.mhlw.go.jp/stf/newpage_26502.html 、06-27 https://www.mhlw.go.jp/stf/newpage_26704.html 、07-04 https://www.mhlw.go.jp/stf/newpage_26850.html 。5週235県週候補、欠測180件補完見込み。PDF本体・全国合計・数値未確認、実数5130/5922維持。PCR単独系列保持、比率逆算禁止、分析停止維持。


## 第279段階：週間PCR原典一括取得処理
記録日時（JST）：2026-12-19T13:06:04.586+09:00
既存 recover-adb-testing-extension.yml を取得専用に更新。第278段階5報道発表ページのPDFリンク列挙、PCR検査関連PDF取得、SHA256、全ページテキスト、県別表画像、原典URLと失敗理由をartifact保存。commit a7392f1f58a75905a588887c297c1837ac8e7b0a、読み戻し一致。run [{"id":50441288380,"status":"in_progress","conclusion":null}]。原典取得結果・対象週・全国合計未確認、実数5130/5922維持。既存CSV変更なし、分析停止維持。


## 第280段階：原典取得失敗の確定・直接取得への切替
記録日時（JST）：2026-12-19T13:07:21.246+09:00
run 50441288380/job 155637919912 は処理SUCCESSだが5ページ全404、PDF 0、artifact 17290433439（397 bytes）。第278段階のURL有効性未確認、180件は見込みのみ。既知の公的アーカイブPDF https://h-crisis.niph.go.jp/wp-content/uploads/2022/08/000977686.pdf を直接取得するよう既存workflow更新、空取得時は失敗扱い、ログはalways保存。commit 2dcb54b02e2f4e6b48327750d87aefc5d6b84f44。実数5130/5922維持、欠測792、分析停止維持。


## 第281段階：直接取得結果と残存欠測の全数再確認
記録日時（JST）：2026-12-19T13:09:06.985+09:00
run 50441431581/job 155638389147 はHTTP403、原本0件、空取得失敗判定正常、artifact 17290437049（354 bytes）保存成功。アクセス制限を迂回せず当該経路は保留。既存 H01_TESTING_SOURCE_SEPARATE_PREF_WEEK_CANDIDATE_20261219.csv 全5922行を4検査実数列で再集計、5130収録、792欠測。欠測は2022-05-02〜10-03の22週（08-15除外）各36都道府県。異質な指標の和集合であり同一定義の分析可能率ではない。新規数値なし、分析停止維持。今後は既存原典と正式関係の必要性を再評価し、同一取得失敗の反復を避ける。


## 第282段階：正式84関係と検査調整変数の優先順位再評価
記録日時（JST）：2026-12-19T13:10:41.328+09:00
正式仮説正本の10関係列を全確認、件数8+6+9+7+8+6+8+12+10+10=84。検査・報告定義はH01調整要素であり主要ノードではない。感染報告を直接扱う9関係（H01-E02/E03/E04、H02-E01、H09-E01/E02、H10-E01/E02/E03）は測定偏りに注意、他の関係も間接影響あり。検査実数パネル5922行、制度変更前5828行、系列別全期間1739/188/4089/242、変更前1739/188/4089/220、異種和集合5108/5828、欠測720。M01/M03/M04等の報告数記述候補と真の感染・因果推定を区別。M05/M06/M07/M08/M09は目的に応じ測定変化・交絡・比較可能性を評価、検査件数は一律必須でも十分でもない。検査補完を保留し、主要ノードの直接測定不足（H02医療需要・受診控え、H03医療中断・孤立、H07実休校・学習機会等）を優先候補とする。正式関係の昇格なし、分析停止維持、新規台帳なし。


## 第283段階：正式84関係の最新充足監査・第1バッチ
記録日時（JST）：2026-12-19T13:14:56.932+09:00
第215/223段階の84ID全数一致。L0不足、L1資料、L2数値、L3共通観測、L4手法適格、L5正式分析。今回のL3候補は数値対の存在のみ、代理・定義・独立性・期間・手法適格未確定。旧分類を残し未再検証を明示。L4/L5新規確定0。M06偏相関、M08 DID、M09固定効果を方法論正本で確認。
|ID|関係|今回の判定|根拠|
|---|---|---|---|
|H01-E01|政策→予防行動|L3候補|5922 数値対（代理・定義・適格性保留）|
|H01-E02|予防行動→感染規模|L3候補|5922 数値対（代理・定義・適格性保留）|
|H01-E03|感染規模→重症化|L3候補|126 数値対（代理・定義・適格性保留）|
|H01-E04|ワクチン→感染規模|L1以上・未再検証|専用URL（旧登録）|
|H01-E05|ワクチン→重症化|L1以上・未再検証|専用URL（旧登録）|
|H01-E06|重症化→医療逼迫|L3候補|125 数値対（代理・定義・適格性保留）|
|H01-E07|重症化→死亡|L3候補|126 数値対（代理・定義・適格性保留）|
|H01-E08|医療逼迫→死亡|L3候補|125 数値対（代理・定義・適格性保留）|
|H02-E01|感染規模→医療需要|L0|未充足（旧登録）|
|H02-E02|医療需要→医療逼迫|L0|未充足（旧登録）|
|H02-E03|医療供給能力→医療逼迫|L1以上・未再検証|専用URL（旧登録）|
|H02-E04|医療逼迫→診療機会喪失|L1以上・未再検証|専用URL（旧登録）|
|H02-E05|受診控え→診療機会喪失|L0|未充足（旧登録）|
|H02-E06|診療機会喪失→診断・治療遅延|L1以上・未再検証|専用URL（旧登録）|
|H03-E01|行動制限→医療中断|L0|未充足（旧登録）|
|H03-E02|行動制限→社会的孤立|L1以上・未再検証|専用URL（旧登録）|
|H03-E03|経済困窮→社会的孤立|L1以上・未再検証|専用URL（旧登録）|
|H03-E04|経済困窮→精神健康|L1以上・未再検証|専用URL（旧登録）|
|H03-E05|医療中断→身体健康|L1以上・未再検証|公表関連（旧登録）|
|H03-E06|社会的孤立→精神健康|L1以上・未再検証|専用URL（旧登録）|
|H03-E07|社会的孤立→身体健康|L1以上・未再検証|専用URL（旧登録）|
|H03-E08|社会・医療支援→医療中断|L1以上・未再検証|公表関連（旧登録）|
|H03-E09|社会・医療支援→社会的孤立|L1以上・未再検証|専用URL（旧登録）|
|H04-E01|行動制限→消費需要|L3候補|36 数値対（代理・定義・適格性保留）|
|H04-E02|感染不安→消費需要|L1以上・未再検証|専用URL（旧登録）|
|H04-E03|消費需要→企業売上|L3候補|48 数値対（代理・定義・適格性保留）|
|H04-E04|企業売上→資金繰り|L1以上・未再検証|専用URL（旧登録）|
|H04-E05|経済維持策→企業売上|L1以上・未再検証|専用URL（旧登録）|
|H04-E06|経済維持策→資金繰り|L1以上・未再検証|専用URL（旧登録）|
|H04-E07|資金繰り→企業存続|L1以上・未再検証|専用URL（旧登録）|
|H05-E01|経済活動→雇用|L1以上・未再検証|結合候補（旧登録）|
|H05-E02|経済活動→労働時間|L1以上・未再検証|結合候補（旧登録）|
|H05-E03|労働時間→賃金|L1以上・未再検証|専用URL（旧登録）|
|H05-E04|雇用→世帯所得|L1以上・未再検証|専用URL（旧登録）|
|H05-E05|賃金→世帯所得|L1以上・未再検証|専用URL（旧登録）|
|H05-E06|生活支援→世帯所得|L1以上・未再検証|限定代理（旧登録）|
|H05-E07|生活支援→生活困窮|L1以上・未再検証|限定代理（旧登録）|
|H05-E08|世帯所得→生活困窮|L1以上・未再検証|専用URL（旧登録）|
|H06-E01|経済的損失→支援アクセス|L0|未充足（旧登録）|
|H06-E02|経済的損失→生活・企業転帰|L1以上・未再検証|限定代理（旧登録）|
|H06-E03|制度設計→支援アクセス|L0|未充足（旧登録）|
|H06-E04|支援アクセス→実受給|L1以上・未再検証|公表集計（旧登録）|
|H06-E05|実受給→資金・所得維持|L1以上・未再検証|限定代理（旧登録）|
|H06-E06|資金・所得維持→生活・企業転帰|L1以上・未再検証|公表関連（旧登録）|
|H07-E01|実休校→学習機会|L1以上・未再検証|限定代理（旧登録）|
|H07-E02|実休校→生活・交流環境|L1以上・未再検証|専用URL（旧登録）|
|H07-E03|代替学習支援→学習機会|L1以上・未再検証|限定代理（旧登録）|
|H07-E04|家庭資源→学習機会|L1以上・未再検証|公表集計（旧登録）|
|H07-E05|家庭資源→生活・交流環境|L1以上・未再検証|専用URL（旧登録）|
|H07-E06|学習機会→学力・教育機会|L1以上・未再検証|公表集計（旧登録）|
|H07-E07|生活・交流環境→児童健康・発達|L1以上・未再検証|専用URL（旧登録）|
|H07-E08|生活・交流環境→学力・教育機会|L1以上・未再検証|専用URL（旧登録）|
|H08-E01|感染不安→予防協力|L1以上・未再検証|専用URL（旧登録）|
|H08-E02|感染不安→差別・排除|L1以上・未再検証|専用URL（旧登録）|
|H08-E03|社会規範→予防協力|L1以上・未再検証|専用URL（旧登録）|
|H08-E04|社会規範→差別・排除|L1以上・未再検証|専用URL（旧登録）|
|H08-E05|社会的信頼→予防協力|L1以上・未再検証|公表関連（旧登録）|
|H08-E06|社会的信頼→社会的孤立|L0|未充足（旧登録）|
|H08-E07|予防協力→健康・権利|L1以上・未再検証|専用URL（旧登録）|
|H08-E08|差別・排除→申告忌避|L1以上・未再検証|限定代理（旧登録）|
|H08-E09|差別・排除→社会的孤立|L1以上・未再検証|専用URL（旧登録）|
|H08-E10|差別・排除→健康・権利|L1以上・未再検証|専用URL（旧登録）|
|H08-E11|申告忌避→健康・権利|L1以上・未再検証|限定代理（旧登録）|
|H08-E12|社会的孤立→健康・権利|L1以上・未再検証|専用URL（旧登録）|
|H09-E01|感染状況→面会・隔離制限|L1以上・未再検証|専用URL（旧登録）|
|H09-E02|感染状況→医療逼迫|L3候補|5921 数値対（代理・定義・適格性保留）|
|H09-E03|面会・隔離制限→交流・参加機会|L1以上・未再検証|専用URL（旧登録）|
|H09-E04|例外・支援措置→交流・参加機会|L1以上・未再検証|専用URL（旧登録）|
|H09-E05|例外・支援措置→自己決定・権利|L1以上・未再検証|専用URL（旧登録）|
|H09-E06|例外・支援措置→医療者安全・健康|L1以上・未再検証|専用URL（旧登録）|
|H09-E07|交流・参加機会→自己決定・権利|L1以上・未再検証|専用URL（旧登録）|
|H09-E08|医療逼迫→資源配分|L1以上・未再検証|専用URL（旧登録）|
|H09-E09|資源配分→自己決定・権利|L1以上・未再検証|専用URL（旧登録）|
|H09-E10|医療逼迫→医療者安全・健康|L1以上・未再検証|専用URL（旧登録）|
|H10-E01|事前流行→政策選択|L3候補|5781 数値対（代理・定義・適格性保留）|
|H10-E02|事前流行→H01–09便益|L1以上・未再検証|再利用登録（旧登録）|
|H10-E03|事前流行→H01–09損失|L1以上・未再検証|再利用登録（旧登録）|
|H10-E04|政策選択→H01–09便益|L1以上・未再検証|再利用登録（旧登録）|
|H10-E05|政策選択→H01–09損失|L1以上・未再検証|再利用登録（旧登録）|
|H10-E06|支援・例外→H01–09便益|L1以上・未再検証|再利用登録（旧登録）|
|H10-E07|支援・例外→H01–09損失|L1以上・未再検証|再利用登録（旧登録）|
|H10-E08|集団属性→H01–09便益|L1以上・未再検証|再利用登録（旧登録）|
|H10-E09|集団属性→H01–09損失|L1以上・未再検証|再利用登録（旧登録）|
|H10-E10|H01–09損失→持続・回復|L3候補|390 数値対（代理・定義・適格性保留）|
数値対検査（物理行、実効nではない）：
```json
{"H01-E01":{"n":5922,"file":"H01_POLICY_MOBILITY_CASES_PREF_WEEK_LAG_SEASON_CANDIDATE_20261219.csv","sha":"87dfc19f0e5d4943996ddb10d1107a1fce53e7a0","columns":["emergency_days_lower","residential_week_mean"]},"H01-E02":{"n":5922,"file":"H01_POLICY_MOBILITY_CASES_PREF_WEEK_LAG_SEASON_CANDIDATE_20261219.csv","sha":"87dfc19f0e5d4943996ddb10d1107a1fce53e7a0","columns":["residential_week_mean","weekly_positive_reports_per_100k"]},"H10-E01":{"n":5781,"file":"H01_POLICY_MOBILITY_CASES_PREF_WEEK_LAG_SEASON_CANDIDATE_20261219.csv","sha":"87dfc19f0e5d4943996ddb10d1107a1fce53e7a0","columns":["prior_1week_reports_per_100k","emergency_days_lower"]},"H01-E03":{"n":126,"file":"H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv","sha":"0dae8df9d72180557741ebf540c9a326896b55c2","columns":["new_positive_reports_sum","severe_daily_mean"]},"H01-E06":{"n":125,"file":"H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv","sha":"0dae8df9d72180557741ebf540c9a326896b55c2","columns":["severe_daily_mean","transport_difficulty_52_departments_sum"]},"H01-E07":{"n":126,"file":"H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv","sha":"0dae8df9d72180557741ebf540c9a326896b55c2","columns":["severe_daily_mean","death_report_increment_sum"]},"H01-E08":{"n":125,"file":"H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv","sha":"0dae8df9d72180557741ebf540c9a326896b55c2","columns":["transport_difficulty_52_departments_sum","death_report_increment_sum"]},"H09-E02":{"n":5921,"file":"H01_GOOGLE_MOBILITY_FDMA_PREFECTURE_WEEK_CANDIDATE_20261218.csv","sha":"6a0e4939062bf79d8f9232d288e9530131242754","columns":["new_positive_reports_week_sum","transport_difficulty_reported_agencies_sum"]},"H04-E01":{"n":36,"file":"H04_EXTENDED_FIVE_VARIABLE_MONTHLY_CANDIDATE_20261218.csv","sha":"601ef1d317de83ce4866eccf05dee23a188c77a2","columns":["stringency_mean","real_consumption_yoy_pct"]},"H04-E03":{"n":48,"file":"H04_EXTENDED_FIVE_VARIABLE_MONTHLY_CANDIDATE_20261218.csv","sha":"601ef1d317de83ce4866eccf05dee23a188c77a2","columns":["real_consumption_yoy_pct","restaurant_sales_million_jpy"]},"H10-E10":{"n":390,"file":"H10_FDMA_POST_POLICY_RECOVERY_CANDIDATE_20261218.csv","sha":"47eab69bfdf2b0ea64e4b6990ea9e2ff984a7ca0","columns":["pre4_mean","post_mean"]}}
```
集計 {"L3候補":11,"L1以上・未再検証":66,"L0":7}。残り66候補の実体検証と7不足の再評価が必要。分析停止、新規台帳なし。


## 第284段階：正式84関係の最新充足監査・第2バッチ
記録日時（JST）：2026-12-19T13:17+09:00（会話基準時刻、分精度）
既存7 CSVの全物理行を検査。列数一致、空欄除外、有限数値対のみ集計。代理指標・異なる母集団・集計粒度・原典再検証・実効標本数は未確定。年次2点は記述候補のみ。支援決定額は実受給ではない。L3候補は正式充足を意味しない。
```json
[{"id":"H02-E03","n":1933,"file":"H02_GMIS_FDMA_PREFECTURE_COMMON_NUMERIC_20261217.csv","sha":"0b53fec40aaf9b0f42f589cd28fe26e0e83b1f89","columns":["gmis_reported_ready_beds","fdma_selected_hq_weekly_count"]},{"id":"H04-E04","n":16,"file":"H04_EXTENDED_SIX_VARIABLE_QUARTERLY_CANDIDATE_20261218.csv","sha":"30da7cf26791a337f5973ef0dc3243b92f6853be","columns":["sales_yoy_pct","small_di"]},{"id":"H04-E07","n":16,"file":"H04_EXTENDED_SIX_VARIABLE_QUARTERLY_CANDIDATE_20261218.csv","sha":"30da7cf26791a337f5973ef0dc3243b92f6853be","columns":["small_di","bankruptcies"]},{"id":"H04-E05","n":31,"file":"H04_H06_EIGHT_VARIABLE_MONTHLY_PROXY_20261218.csv","sha":"b41340da6d0ca1c943bcd52748ad83b9eb484a25","columns":["support_decision_amount_100million_jpy_proxy","sales_yoy_pct"]},{"id":"H04-E06","n":19,"file":"H04_H06_EIGHT_VARIABLE_MONTHLY_PROXY_20261218.csv","sha":"b41340da6d0ca1c943bcd52748ad83b9eb484a25","columns":["support_decision_amount_100million_jpy_proxy","fsa_stable_pct"]},{"id":"H05-E01","n":36,"file":"H05_MONTHLY_ECONOMY_EMPLOYMENT_WAGE_CANDIDATE_20261218.csv","sha":"6f6ad30d5de8befbeb1fdb5bc30c95939700c5e3","columns":["real_consumption_yoy_pct","employment_10000"]},{"id":"H05-E03","n":36,"file":"H05_MONTHLY_HOURS_WAGE_JOIN_20261218.csv","sha":"b8eee5ffc9fbe170f8afb66642e8ca6936c964fe","columns":["total_hours","real_wage_index"]},{"id":"H05-E02","n":32,"file":"H05_QUARTERLY_GDP_HOURS_WAGE_JOIN_20261218.csv","sha":"5ec7549d7fb446bd198547127085e0ea78367dc2","columns":["real_gdp_billion_chained_2020_yen","total_hours_monthly_mean"]},{"id":"H05-E04","n":2,"file":"H05_GDP_EMPLOYMENT_WAGE_INCOME_POVERTY_COMMON_20261217.csv","sha":"170e99477658b003ee2606e35208826a58a15817","columns":["unemployment_rate_pct","household_mean_nominal_income_10k_yen"]},{"id":"H05-E05","n":2,"file":"H05_GDP_EMPLOYMENT_WAGE_INCOME_POVERTY_COMMON_20261217.csv","sha":"170e99477658b003ee2606e35208826a58a15817","columns":["real_wage_cash_earnings_2020_100","household_mean_nominal_income_10k_yen"]},{"id":"H05-E08","n":2,"file":"H05_GDP_EMPLOYMENT_WAGE_INCOME_POVERTY_COMMON_20261217.csv","sha":"170e99477658b003ee2606e35208826a58a15817","columns":["household_mean_nominal_income_10k_yen","relative_poverty_new_pct"]}]
```
追加L3候補 11、累計 22/84、L1以上未再検証 55、旧L0 7、L4/L5新規0。分析停止維持、新規台帳なし。


## 第285段階：正式84関係の最新充足監査・第3バッチ
記録日時（JST）：2026-12-19T13:20:10.547+09:00
既存8 CSVの実体取得、計285物理データ行。H03-E04: H03_POVERTY_SUICIDE_INCOME_CALENDAR_YEAR_JOIN_20261217.csv (a381ddf2f4f3260cc138e2e9160193989c1d56a1) 年次2数値対、精神健康の代理、自殺死亡は精神疾患有病率ではない。L3候補追加1。H03-E03: H03_H08_JACSIS_INCOME_ISOLATION_PUBLISHED_20261218.csv 6所得階級（不明含む）、公表集計。H03-E05: H03_CARE_ACCESS_DISEASE_WORSENING_OR_20261218.csv 28モデル行（全てが対象曝露ではない）、公表OR。H03-E06: H03_JACSIS_ISOLATION_MENTAL_HEALTH_PUBLISHED_20261218.csv 8効果量。H03-E08: H03_CORONAWORK_SOCIAL_SUPPORT_INTERRUPTION_OR_20261218.csv 5効果量（支援代理含む）。H07-E04: H07_POVERTY_HOUSEHOLD_STUDYTIME_CROSSTABS_20261217.csv 84集計行（他の集計含む）。H07-E08: H07_LIFESTYLE_ACHIEVEMENT_PUBLISHED_20261218.csv 144集計行、生活習慣代理。H03_H08_CONTACT_LONELINESS_CROSSTAB_2023_20261218.csv 8集計行は交流頻度と孤独感であり政策・健康の直接関係ではない。公表集計・効果量6関係は別枠の実体確認、L3へ昇格しない。原典独立照合未実施。累計L3候補23、今回公表資料実体確認6、残るL1以上未再検証48、旧L0 7、計84。L4/L5新規0。分析停止、新規台帳なし。


## 第286段階：正式84関係の最新充足監査・第4バッチ
記録日時（JST）：2026-12-19T13:22:24.890+09:00
既存11 CSV、495物理行取得（8+4+13+197+40+108+96+6+14+3+6）。H06-E02: SINGLE_MOTHER_FINANCIAL_OUTCOMES 108行、雇用形態別貯蓄等の限定代理。H06-E05: FIRM_SUPPORT_PSM_DID 40行中現金比率等、公表効果量。H08-E03: NORMS_PREVENTIVE_BEHAVIOR 6行中規範係数3行。H08-E05: GOVERNMENT_TRUST_PREVENTIVE_SCORE 3行、政府信頼は限定代理。H08-E08: DISCLOSURE_RELUCTANCE 6行、仮想意向の周辺集計のみ、直接結合なし。H08-E10: DISCRIMINATION_HEALTH 14行、PTSD・苦痛の公表効果量。以上6関係を公表資料実体確認別枠に追加（直接関係充足ではない）。H06-E04: SUPPORT_ACCESS_SURVEY 96行、HOUSEHOLD_CASH_BENEFIT 13行、SPECIAL_LOAN_EVALUATION 197行は母集団一致未確認につき未再検証枠維持。H06-E06直接関係未確認。JACSIS_BEHAVIOR_ENDPOINTS 8行、SOCIAL_PARTICIPATION_SUPPORT_ANNUAL 4行は単独集計。H09専用CSVは今回のanalysis_ready一覧で確認できず、他ディレクトリ探索未実施。原典独立照合なし。累計L3候補23、公表資料実体確認12、L1以上未再検証42、旧L0 7、計84。L4/L5新規0。分析停止、新規台帳なし。


## 第287段階：正式84関係の最新充足監査・第5バッチ
記録日時（JST）：2026-12-19T13:24:22.493+09:00
既存17 CSV計347物理行（H02/H07 8ファイル300行、H09関連統一CSV9ファイル47行）を取得し、正式仮説の関係定義とヘッダー・先頭レコードを照合。全行数値監査ではない。H07-E05: INCOME_BREAKFAST 15行（生活環境の限定代理）、E06: COMPARABLE_ACHIEVEMENT_STUDYTIME 73行（学習時間別得点の公表集計）、E07: CHILD_HEALTH 31行（身体活動等と健康の公表OR）を公表資料実体確認別枠に追加。H07 HOME_LEARNING_PROVIDER 13行は提供予定/実施で児童学習機会との直接結合なし。EDUCATION_SPENDING_SCORE 84行、PARENT_SES_SCORE 66行は家庭資源と得点の補助資料。H02 HBCR 12行は政策と登録比で正式関係の直接測定ではない。TAKAKUBO 6行は受診減少等と疾病悪化の公表ORで診断遅延の直接測定ではない。H09関連 B02-1 4行、B02-4 2行、B02-6 7行、B02-12 2行、B03-1 2行、B03-10 6行、B03-9 3行、B01-7 7行、B01-11 14行（計47行）。B03-1定性資料、B02-4/B02-12同一出典重複候補、各調査母集団不一致・直接関係未確認につきH09新規昇格なし。既存H09-E02は維持。累計L3候補23、公表資料実体確認15、L1以上未再検証39、旧L0 7、計84。L4/L5新規0。原典独立照合なし、分析停止、新規台帳なし。


## 第288段階：正式84関係の最新充足監査・第6バッチ
記録日時（JST）：2026-12-19T13:26:07.957+09:00
既存5 CSV計279物理行取得（126+126+9+3+15）。H01_POLICY_GOOGLE_MOBILITY_EPI_FDMA_VRS_WEEKLY_CANDIDATE_20261218.csv blob fd630f76b8b5dc1b1cbe3605a7177caf1e4e6427 全126行、週キー重複0、列数異常0。H01-E04/E05は接種件数と陽性報告・重症者数の有限数値共通観測、各接種回78週（制度変更前76）、前週2/3回77週（変更前75）、2021-04-12〜2022-10-03週開始。L3候補2追加。接種率・免疫保有率ではない、ゼロと未観測の区別、変異株週定義、年齢、交絡、効果遅延の適格性未確定。変異株統合126行は同一週パネルの拡張で独立標本ではない。H03_CORONAWORK_TREATMENT_INTERRUPTION_OR 9行は経済状況・感染状況と治療中断の公表OR、H03_CHRONIC_CARE_INTERRUPTION 3行は2020対2019のHRでありH03-E01行動制限の直接測定ではない。H04_CONSUMPTION_POLICY_CASES_RESTAURANT 15行は感染報告と消費でH04-E02感染不安の直接測定ではない。これらは補助資料、昇格なし。累計L3候補25、公表資料実体確認15、L1以上未再検証37、旧L0 7、計84。L4/L5新規0。原典独立照合なし、正式分析停止、新規台帳なし。


## 第289段階：正式84関係の最新充足監査・第7バッチ
記録日時（JST）：2026-12-19T13:27:52.444+09:00
H10再利用9関係を対象に既存5 CSV計6185物理行（5922+126+48+79+10）取得。3 CSV全行有限数値対検査、列数異常0。H10-E02 前週感染報告/当週感染報告5781（最終9/19週、報告制度境界）、E04 宣言日数/感染報告5922、厳格度/死亡126、E05 厳格度/救急困難125、厳格度/飲食店倒産36、E07 支援決定額代理/飲食店倒産31。E02/E04/E05/E07は部分的数値結合候補として記録、便益・損失全体の測定ではなく正式関係の昇格なし。E03事前流行と損失の時間差結合、E06支援と便益、E08/E09集団属性別便益損失は今回未確定。RH10_POLICY_UNEMPLOYMENT_INPATIENT_PROXY_BATCH07 79行、H04_H06_H10_FISCAL_YEAR_GUARANTEE_ECONOMY_CANDIDATE 10行はヘッダー・先頭確認のみ。H10-E01/E10既存候補維持。集計L3候補25、公表資料実体確認15、未再検証枠37（うちH10部分確認4、全体充足未確定）、旧L0 7、計84。L4/L5新規0。原典独立照合なし、正式分析停止、新規台帳なし。次はH10の未確定5関係に必要な時間差・集団別・支援別データを確認し、H01–09の既存未確認関係を優先する。


## 第290段階：正式84関係の最新充足監査・第8バッチ
記録日時（JST）：2026-12-19T13:29:37.402+09:00
既存6 CSV計3433物理行取得。H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv (0dae8df9d72180557741ebf540c9a326896b55c2) 全126週、重複週0、列数異常0。H10-E03部分候補：前1/2/3/4週陽性報告×救急困難の有限数値対124/121/120/119、制度変更前122/121/120/119。死亡報告増分125/122/121/120、変更前123/122/121/120。時間差列の既存値を使用、独立再計算なし。感染自体の損失と政策損失を区別し、M05等の適格性・交絡・自己相関未確定。H01_VRS_AGE_EPI_DAILY_STRUCTURAL_JOIN 757行、H01_VRS_AGE_POPULATION_SNAPSHOT_JOIN 2403行、RH10_POLICY_UNEMPLOYMENT_INPATIENT_PROXY_BATCH07 79行、H07_OUT_OF_SCHOOL_STUDY_TIME 60行、H06_H10_GUARANTEE_WITHOUT_GUARANTOR 8行はヘッダー・先頭確認のみ。年齢別転帰、支援受給者別転帰、学習機会と政策の同一単位結合は未確定。H10-E06/E08/E09未確定維持。H10部分確認累計5、L3候補25、公表資料実体確認15、未再検証枠37（部分確認5含む）、旧L0 7、計84。L4/L5新規0。原典独立照合なし、正式分析停止、新規台帳なし。次はH01–09の未確認関係、特にH02/H07の直接測定不足を優先し、候補確認の反復でなく不足補完へ移行する。


## 第291段階：H07直接測定補完
記録日時JST：2026-12-19T13:30:49.100+09:00
REQ-037の既存変数正本に記録されたDot原典照合（2026-12-18 16:40:58 JST、ベネッセ表4-1-1）を再利用し、data/analysis_ready/H07_HOME_STUDYTIME_ATTENDANCE_STATUS_PUBLISHED_20261219.csv に4公表集計行を保存。通常135人62.1分、分散482人112.9分、休校619人148.6分、全体1236人125.3分。群人数合計1236、加重平均125.26分（丸め125.3）。全体は独立群ではない。2020-05-22〜24全国小学生母親Web調査、自宅学習（宿題・その他・オンライン含む）。H07-E01実休校と学習機会の直接関連公表集計候補、個票・地域時系列なし、因果・正式L3昇格なし。原典独立再照合なし。CSV読み戻し一致=true、Blob=96f51d355c654a840f5dda20fbfada61fc9a5cb4。出典 https://benesse.jp/berd/up_images/research/COVID19_research_digest_1217_2.pdf#page=10。H02未補完、正式分析停止、新規台帳なし。次はREQ-007/008の直接集計補完。


## 第292段階：H02既存直接測定の登録・H07リンク補完
記録日時JST：2026-12-19T13:32:42.898+09:00
Terada既存CSV data/analysis_unified/rh10/collection_v1/SUP-H02-TERADA.csv 96行全数検査、27列・割合丸め許容0.051ポイント異常0、Blob 2c6e0d43535e8118da41337fbf3344b847bbe49d。受診見送り269/1554 (17.3%)、男性80/629、女性189/925。理由144/269接触回避、87/269受診意欲なし、33/269病院要請。解除後検診受診は病院取消45/55、自己取消58/172、期間不明。JACSIS data/analysis_unified/rh10/collection_v1/SUP-H02-JACSIS.csv 4行、予定受診回避1367/7747、入院手術延期161/7747、薬不足379/7747、悪化414/7747。個人共同分布なし。REQ-007/008/037の既存正本リンク3件補完、取得状態・分析許可不変、重複CSV新設なし。原典独立再照合なし、H02-E05正式昇格なし、L3候補25/84維持。次は受診控えと診療機会喪失の同一標本共同分布または公表関連推定の補完。


## 第293段階：受診回避と疾患悪化の既存公表関連推定値の照合
記録日時JST：2026-12-19T13:34:23.705+09:00
既存 data/analysis_ready/H03_CARE_ACCESS_DISEASE_WORSENING_OR_20261218.csv 28行及び H02_TAKAKUBO_LONGITUDINAL_PUBLISHED_ESTIMATES_20261217.csv 6行を取得。後者6行は前者のTakakubo同一推定値と一致し独立証拠として重複計上しない。Takakubo 514人、悪化26人、受診減少178人、調整OR3.49 (1.37–8.92), p=.009、薬剤入手困難0.88 (0.23–3.36), 遠隔診療1.27 (0.32–5.11)。Yoshida 7747人、悪化414人、受診回避1367人、調整OR2.65 (2.03–3.46), 入院手術延期3.32 (2.02–5.45), 薬不足3.04 (2.15–4.29)、各p<.001。出典 https://pmc.ncbi.nlm.nih.gov/articles/PMC11239260/ Table3、https://pmc.ncbi.nlm.nih.gov/articles/PMC9037356/ Table3。H03-E05既存公表証拠の再確認、H02の診療機会喪失と疾患悪化を区別し直接診断遅延・共同分布未取得。原典独立再照合なし。新規分析・新規CSV・正式昇格なし、L3候補25/84維持。次は診断遅延そのものの測定と受診回避との共同分布を優先し、既存推定値の反復取得を避ける。


## 第294段階：受診遅延期間・がん進行度の追加原著調査
記録日時JST：2026-12-19T13:35:49.430+09:00
既存資料で不足する直接期間測定を補完するため原著抄録を追加確認。https://pmc.ncbi.nlm.nih.gov/articles/PMC11286375/ （2024、単施設大腸がん手術235人、2019-04〜2020-03 n124、2020-04〜2021-03 n111）：下血・腹部症状患者の発症から受診31対115日 p<.001、受診から紹介13対19日 p=.092、便潜血陽性25.0対13.5% p=.027、術前不完全腸閉塞23.4対41.4% p=.003、病期・生存有意差なし。期間差84日。期間測定の対象サブ群人数・分布は未抽出、全235人を期間測定の分母にしない。https://doi.org/10.2188/jea.JE20220347 （Ota 2024、約400病院99992人、2018–2020）：進行大腸がんOR 2020年7月1.31 CI1.13–1.52、9月1.16 CI1.00–1.35（丸め値）。https://pmc.ncbi.nlm.nih.gov/articles/PMC9384600/ （735病院、2016–19対2020）：全国がん登録では大腸がん進行度上昇を確認せず、反対証拠として保持。H02-E06補助公表資料候補、発症→受診と発症→確定診断を区別、個人の受診控え有無×診断遅延×病期の共同分布なし、異なる研究の連結禁止。抄録数値を既存正本に記録、表全数抽出未実施、新規台帳なし、正式分析停止、L3候補25/84維持。次は単施設原著表からサブ群人数・期間分布・病期別人数を取得し、既存変数管理正本との対応を確定する。


## 作業順序の是正（第295段階以降）
記録日時JST：2026-12-19T13:39:13.213+09:00
ユーザー指示：仮説間ネットワークの最上流から順に補完・分析する。最上位計画3.13を再確認。正式接続 H08→H01/H02/H03、H01→H02、H02→H03/H09、H06→H04/H05、H04→H05、H05→H03/H07、H09→H03、H10は全領域横断。入次数0はH08とH06でありH01は感染経路の上流だが全体の最上流ではない。H02補完を停止、既存成果保持。順序候補H08→H01→H02→H09→H06→H04→H05→H07→H03→H10（独立枝H06の開始順はユーザー確認待ち）。各仮説の必要変数・共同観測・方法適格性を確定し、分析結果を記録してから依存先へ進む。正式分析開始の個別許可は従来条件を維持し確認する。新規台帳なし。


## 第295段階：現実世界に即した仮説間ネットワークの確定・実行順序変更
記録日時JST：2026-12-19T13:42:24.569+09:00
ユーザー指示に基づき第220段階の時間分割案を採用。第295段階以前のH08/H06起点の実行順序案を置換。最上位計画3.13 main commit 1c95c2e457e04427b612cfe018e50e68b0deac30、仮説正本 acquisition branch commit a08bcb921190edae66a3eebd6aafcaa9e689bcb4、両方読み戻し完全一致。起点は事前流行・属性・既存資源、政策と流行の時点間反応、自発的行動と政策を分離、H06支援前損失→受給→後続H04/H05転帰。H07政策直接経路・H05所得経路、H03医療中断/孤立/困窮、H10は全領域直接横断。実行列 H01（H08予防協力/H10先行流行・属性の必要入力のみ含む）→H08→H02→H09→H04支援前→H05支援前→H06→H04/H05支援込み最終評価→H07→H03→H10。独立枝の順序は実行管理上の選択、仮説内84関係は維持、L3候補25/84変動なし。H02以降の補完を保留し、次はH01の8関係別共同観測・不足変数・M01–M09適格性、特に検査報告定義、先行流行、予防行動、接種率/年齢別転帰を優先。必要な入力のみ補完し正式分析は明示許可後。新規台帳なし、Notion未更新、今回外部原典追加調査なし（既存第220段階の設計記録を再利用）。


## 現実世界に即した時間依存ネットワークの採用・作業順序確定
記録日時JST：2026-12-19T13:44:18.784+09:00
ユーザー指示に基づき、mainの最上位計画3.13に既に記載された2026-12-19T13:41:59.107+09:00改訂を読み取り、実行正本の旧H08/H06最上流優先案を置換する運用とする。起点は事前流行・社会的条件、政策/自発的行動は流行に反応し後続流行へ作用する。経済支援も支援前損失→受給→支援後転帰の時間差を区別し、予防的支援も認める。実行順はH01（H08予防協力・H10事前流行/属性の必要入力のみ先行補完）→H08→H02→H09→H04支援前→H05支援前→H06→H04/H05支援後再評価→H07→H03→H10。教育等の独立経路を強制的に経済経由としない。既存10仮説84関係維持、矢印は未検証、異母集団の因果連結禁止。次はH01の8関係の不足補完と方法適格性確定、正式分析は従来の明示許可条件維持。H02作業停止、既存成果保持。最上位計画は既存改訂を採用し今回上書きしない。新規台帳なし。


## 第296段階：H01全8関係の調整変数共通観測監査
記録日時JST：2026-12-19T13:46:44.393+09:00
既存2パネル全6048行を検査、列数異常・キー重複0。都道府県週次 H01_POLICY_MOBILITY_CASES_PREF_WEEK_LAG_SEASON_CANDIDATE_20261219.csv blob 87dfc19f0e5d4943996ddb10d1107a1fce53e7a0、全国週次 H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv blob 0dae8df9d72180557741ebf540c9a326896b55c2。全期間/9月26日制度変更前/変更前かつ既存調整列有限数値の共通行：E01 5922/5828/5640、E02 5922/5828/5640、E03 126/124/120、E04 78/76/76、E05 78/76/76、E06 125/123/119、E07 126/124/120、E08 125/123/119。E01/02調整列は前週・前4週平均陽性率、季節sin/cos。E03–08は前週・前4週平均陽性数、delta/omicron比、季節sin/cos。E04/05は第2回接種件数を使用、接種率ではない。調整列は候補の欠測監査のみで因果調整セットとして確定しない（媒介・共線性・時点順序に注意）。変異株週定義、FDMA原典照合、年齢別転帰・接種率、検査定義、直接予防行動が未確定。正式M01–09適格性は未確定、分析許可なし。次は年齢別接種率と転帰の共通期間及び直接予防行動の既存資料を優先し、必要に応じ不足補完。新規台帳なし、外部調査なし。第291段階の加重平均記載訂正：公表群平均による再計算154784.7/1236=125.23034分、125.2に丸められ、公表全体125.3との差約0.07分。丸め・調査重み等の理由は未確認、原公表値は変更しない。


## 第296段階：H01制度変更前の政策・行動・感染・検査の実数値結合
記録日時JST：2026-12-19T13:47:42.558+09:00
H01限定。方法論v1.2正本確認（M01記述、M02基準年比較、M03 Pearson、M04 Spearman、M05時間差、M06偏相関、M07線形重回帰、M08差の差、M09固定効果）。入力3 CSV全行列数・キー重複異常0：政策人流感染ラグ5922行 Blob 87dfc19f0e5d4943996ddb10d1107a1fce53e7a0、検査出典別5922行 ec9826cb0db5b34c1ebd8ed2e58d8c71f12e1b75、公表症例検査比1269行 41c8a33eee9958a0c25c68d9bdae45e4b37f168d。制度変更前124週×47県=5828行、2020-05-11〜2022-09-19週開始、検査キー欠落0。非負有限検査数は東洋経済1733（負値6は補正候補として原値保持）、厚労省PCR235（旧記録188から増加、追加取得履歴は未再照合）、ADB4089、特定県220。いずれか非負数値5142/5828=88.23%、欠686、全県充足週103。出典別の前週感染・住宅滞在共同観測1687/235/4042/220、4週先行感染平均等の共同観測={"toyokeizai_cumulative_difference":{"negative":6,"all":1548,"regions":47},"mhlw_pcr_test_events":{"negative":0,"all":235,"regions":47},"adb_test_events":{"negative":0,"all":3901,"regions":47},"adb_selected_pref_test_events":{"negative":0,"all":220,"regions":11}}。公表症例検査比1081行、直接検査数へ逆算しない。政策下限上限不一致47行。保存 data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv Blob 325e299eb9dfce065b621c394a5375c0232ee3a9 commit d3fd5fbe962813adaa55fbfa78a7c86720bd3b79、作成時読み戻し完全一致。定義混合禁止、負値・欠測をゼロにしない、住宅滞在は予防協力の代理、検査数は報告過程の測定要素（政策による検査変化・選択バイアスに注意）、4週ラグ列独立再計算なし。H01-E01/E02の候補改善、M01/03/04/05/06/07/09の検討用、M02比較基準/M08平行トレンド未確定、正式適格性・因果・分析許可未確定。L3候補8/8維持（全体25/84）、新規管理台帳なし。次は出典別検査系列の適合性と政策曝露変動・比較可能期間を確定、次いでVRS接種率と年齢別転帰の不足補完。H02以降停止。


## 第297段階：年齢別接種率・転帰の全行監査
記録日時JST：2026-12-19T13:49:32.359+09:00
既存2 CSV全行監査：[{"n":"H01_VRS_AGE_EPI_DAILY_STRUCTURAL_JOIN_20261217.csv","sha":"16ba3bd929674f6774b921f6301ebd795f108dbc","rows":757,"bad":0,"keys":757,"pre":532,"denominator":0,"pairs":{"le64_1":[757,532],"le64_2":[736,511],"le64_3":[524,299],"ge65_1":[756,532],"ge65_2":[735,511],"ge65_3":[523,299]},"ageOutcomeColumns":[]},{"n":"H01_VRS_AGE_POPULATION_SNAPSHOT_JOIN_20261217.csv","sha":"cc1d382e93b603097242eee465a96d7175ec3b6b","rows":2403,"bad":0,"valid":2403,"maxRecompute":4.440892098500626e-16,"maxPublished":0.0003196234442047752,"series":["age_at_publication","autumn_2023","pediatric_product"],"keys":2403,"regions":48}]
日次接種件数は全国全齢の転帰と結合されているが年齢別転帰列なし。日次分母なし。R5人口の公表時点スナップショットは日次分母に転用しない。接種件数と累積接種率を区別、死亡者除外系列と全員系列を混合しない。次は同時期年齢別感染・重症・死亡と年齢別人口の既存原典を探索し定義整合を確認。正式分析なし、L3候補昇格なし、新規台帳なし、外部原典再照合なし。


## 第298段階：年齢別転帰・人口分母の既存原典探索
記録日時JST：2026-12-19T13:52:05.942+09:00
RESEARCH_INDEX、変数正本、既存データディレクトリ14箇所を参照。A05-2既存監査は日本人人口304行（2017–2024年）、総人口21432行（2017–2020年）、計21736行。今回冒頭5行とBlob 4579240c428a81b84b739d1cc42a1e722afeb23b を確認、全行再監査ではない。日本人人口を全住民接種分母に転用しない。既存原本候補 data/raw/a05/population/estat-a05-population-46357554591.zip（表0004021108/0003448231）、data/raw/a05/annual/estat-a05-annual-46355050132.zip（data/metadata/a05_annual_candidate_crosswalk.csv）、data/raw/a05/monthly/estat-a05-monthly-46359877992.zip（表0004011640）。各README確認、ZIP内部未確認。data/raw/mhlw/covid19 は全国等の新規陽性CSVのみ、data/raw/e00 は累積死亡CSVとIDWRディレクトリ。今回探索範囲で年齢別COVID感染・重症・死亡の同時期直接系列を特定できず、全リポジトリ不存在とは判定しない。次は既存年次クロスウォーク・月次historicalを確認、必要なら厚労省アドバイザリーボード年齢別資料と総務省人口推計の2021–2023年総人口を追加調査し記録。新規数値取得0、正式分析なし、L3変更なし、新規台帳なし。


## 第299段階：年齢別総人口の年次補完
記録日時JST：2026-12-19T13:53:35.048+09:00
既存年次クロスウォーク8年24表はtitle_match_only、月次historical ZIP 23052557 bytes、内部未確認。追加調査で総務省2022/2023人口推計の年齢3区分を取得、2021は2022前年差から復元。全国総人口（外国人含む）、千人、各10月1日。2021 14785/74504/36214、2022 14503/74208/36236、2023 14173/73952/36227。64歳以下は前2区分和89289/88711/88125。保存 data/analysis_ready/H01_AGE_TOTAL_POPULATION_ANNUAL_2021_2023_CANDIDATE_20261219.csv 12行（直接公表6、前年差復元3、合計算出3、うち2021合計も復元由来）、commit 77e17ceb081cc670ae93eb57a8ed6c473ce6a33d、Blob 8ce9a4cea581da24509bf1a2f5ad00fdd416108a、読み戻し true。年次分母候補のみ、日次分母・接種適格人口ではない。厚労省 https://www.mhlw.go.jp/content/10601000/000938033.pdf#page=53 に2022-04-19累積陽性・死亡の10歳階級表を確認、60代が65歳境界を跨ぐため按分禁止。https://covid19.mhlw.go.jp/public/aboutdata.html は少数秘匿・自治体非公表を明記。次は65歳境界の直接転帰系列を探索、月次人口の確定値取得。正式分析なし、L3変更なし、管理台帳新設なし。


## 第300段階：65歳境界のHER-SYS転帰と月次人口補完
記録日時JST：2026-12-19T13:54:50.986+09:00
既存索引・引継ぎ・analysis_ready一覧確認後追加調査。data/analysis_ready/H01_HERSYS_AGE_VACCINATION_OUTCOMES_PUBLISHED_20261219.csv 6行、2021年6月HER-SYS、65歳未満45812陽性35死亡、65歳以上6931陽性282死亡、全52743/317。65歳以上未接種5387/232、1回857/26、2回112/1。接種別合計6356/259、全高齢者との差575/23は分類不明（未接種に算入禁止）。公表致死率保持。陽性者条件付き、感染予防効果・重症化率ではない。data/analysis_ready/H01_AGE_TOTAL_POPULATION_MONTHLY_CANDIDATE_20261219.csv 28行、2021年10月〜2022年3月および2022年9月の7月、全国総人口千人、直接21・算出7。2021年10月15歳未満は今回直接14784、前段復元14785との差1千人を記録し直接値優先候補、年次CSV未変更。2022年4〜8月等未取得。別資料 https://www.mhlw.go.jp/content/10900000/001144459.pdf#page=13 は60歳未満/60・70代/80歳以上の重症化率・致死率5期間、65歳境界不一致のため結合せず。正式分析・L3昇格なし、新規台帳なし。次は月次人口欠月とHER-SYS同定義の複数期間、接種別母集団を補完。


## 第301段階：H01月次人口欠月補完
記録日時JST：2026-12-19T13:56:48.749+09:00
既存索引・引継ぎ確認後、総務省確定値2022年4〜8月を追加。既存 data/analysis_ready/H01_AGE_TOTAL_POPULATION_MONTHLY_CANDIDATE_20261219.csv に20行追加、計48行、2021-10〜2022-09の12月×4区分、重複キー0。直接15行・算出5行追加。保存commit a26a0d674ab49b2195abd743470c6bbc27d422cd、読み戻し一致 true。2021年接種開始期の人口は未補完。接種別母集団・同定義HER-SYS複数期間は今回未取得。正式分析・L3変更なし。次は2021年4〜9月人口及び年齢・接種別転帰を補完。


## 第302段階：2021年接種開始期人口補完
記録日時JST：2026-12-19T13:58:13.597+09:00
索引・引継ぎ・月次CSV全48行確認。2021年7〜9月の2020年国勢調査基準確定値を12行追加（直接9、算出3）、計60行・15月、重複0。出典202112/202201/202202人口推計各1頁。commit 9ca9629f8f2900c6208886253f5d1ba93e1e5544、読み戻し true。2021年4〜6月の202109/202110/202111月報は2015年国勢調査基準の旧推計のため不採用。2020年基準の改定値は未取得、次はe-Stat月次確定系列を優先。年齢・接種別転帰の追加なし、正式分析なし、L3変更なし、新規台帳なし。


## 第303段階：年齢別月次人口18月補完
記録日時JST：2026-12-19T13:59:37.392+09:00
索引・引継ぎ・既存CSV確認。総務省2021年人口推計 https://www.stat.go.jp/data/jinsui/2021np/pdf/2021np.pdf#page=30 の総人口年齢3区分から2021年4〜6月を追加（14908/74811/36136、14889/74733/36155、14866/74694/36163、千人）。2021年7〜10月の既存3区分とも一致。既存月次CSVに直接9・算出3行追加、計72行、18月×4区分全キー確認、重複・列数異常0。commit e8a941aafc3ba2032774dcbef5c2d207d94d250e、読み戻し true。e-Stat同基準表003 https://www.e-stat.go.jp/dbview?sid=0003443840 も特定。人口分母候補のみ完了、接種適格人口・接種別転帰未充足。次は既存VRS年齢別接種データと人口分母の結合及びHER-SYS接種別転帰補完を優先。正式分析なし、L3変更なし、新規台帳なし。


## 第304段階：年齢別接種件数と月次総人口結合
記録日時JST：2026-12-19T14:01:02.227+09:00
索引・引継ぎ確認。入力Blob 16ba3bd929674f6774b921f6301ebd795f108dbc, afdbbf26ebfda4e33b5b374c7e06d33c7a6c5ed7。全757/72行列数検査、共通日537（制度変更前532）、年齢2区分・接種回数・死亡フラグ別の観測セル2981行を保存 data/analysis_ready/H01_VRS_AGE_DAILY_TOTAL_POPULATION_RATE_CANDIDATE_20261219.csv。内訳 {"0-64|1|false":537,"65+|1|false":537,"0-64|2|false":516,"65+|2|false":516,"0-64|3|false":304,"65+|3|false":304,"0-64|4|false":129,"65+|4|false":129,"65+|5|false":6,"0-64|5|false":3}。空欄をゼロにせず、死亡フラグ別系列を合算せず、月初総人口を千人から人に変換、人口千人当たり観測接種件数を算出。接種適格人口・累積接種率ではない。年齢別転帰なし、HER-SYS追加未実施。commit e15060846b0dfa98526cc63270e88764a2538ef4、読み戻し true。正式分析なし、L3変更なし、新規管理台帳なし。次は死亡フラグ定義原典確認とHER-SYS同定義転帰補完。


## 第305段階：HER-SYS追加資料と定義変更の確認
記録日時JST：2026-12-19T14:03:56.834+09:00
索引・引継ぎ・既存HER-SYS 6行確認後追加調査。集計時点2022-01-24 https://www.mhlw.go.jp/content/10900000/000888039.pdf#page=72 、03-14 https://www.mhlw.go.jp/content/10900000/000922127.pdf#page=71 、04-04 https://www.mhlw.go.jp/content/10900000/000926428.pdf#page=71 、04-11 https://www.mhlw.go.jp/content/10900000/000928856.pdf#page=71 。2021年第48週から接種歴未入力を不明として分離（以前は未接種扱い）、重症は発生届時点で不完全、死亡は診断後60日以内で入力遅延・漏れ、接種から感染までの日数未考慮。集計時点を独立観測期間と扱わない。4月11日資料72頁画像取得失敗、数値未抽出、年齢区分整合未確認。VRS行政資料 https://cio.go.jp/sites/default/files/uploads/documents/covid19_vaccine_explanatory_meeting_21210310_1830.pdf#page=6 は住民票消除に伴う死亡フラグ更新（コード2）を確認、公開NDJSONのdeceasedとの厳密対応は未確認。死亡フラグを接種起因死亡と解釈しない。新規数値0、正式分析・L3変更なし、新規台帳なし。次は最新HER-SYS資料71–72頁の実数値取得を優先し、図のみなら精密値を捏造しない。直接予防行動の同資料75頁も候補。


## 第306段階：接種歴別陽性者数と分母の直接取得
記録日時JST：2026-12-19T14:05:05.309+09:00
索引・引継ぎ確認。4月11日PDF本体取得不可、代替厚労省資料 https://www.mhlw.go.jp/content/10900000/000937646.pdf#page=3 の2022-04-18〜24集計から検索で表示された2年齢区分5セルを保存 data/analysis_ready/H01_VACCINATION_STATUS_AGE_CASES_PUBLISHED_20261219.csv、commit 056db0a8d44582567f4ce18c99c3f4a8e74245d3、読み戻し true。再計算 [{"age":"0-11","status":"unvaccinated","recomputed":433.71444554600777,"published":433.7},{"age":"12-19","status":"unvaccinated","recomputed":352.2889016614912,"published":352.3},{"age":"12-19","status":"dose2_excluding_dose3","recomputed":263.134732411005,"published":263.1},{"age":"12-19","status":"dose3","recomputed":94.56140581289975,"published":94.6}]。0–11歳の接種別内訳は非掲載、ゼロ補完禁止。12–19歳接種歴不明13111、分母なし。5月2日参照、期間末分母、住民基本台帳人口とVRS使用。感染研資料の2021年第48週変更と厚労省ADB資料の2022-05-11提出分変更を区別（https://www.mhlw.go.jp/stf/kaiken/daijin/0000194708_00456.html）。他年齢・他週・重症死亡未取得。正式分析なし、L3変更なし、新規台帳なし。次は同表残余年齢と複数週の取得。


## 第307段階：接種歴別陽性者数3週全表取得
記録日時JST：2026-12-19T14:06:41.381+09:00
厚労省第83回ADB資料2-5 PDF物理2–4頁 https://www.mhlw.go.jp/content/10900000/000937646.pdf から2022-04-11〜05-01の3週、11年齢区分、123公表セル（追加118、分母あり93、不明30）を既存 data/analysis_ready/H01_VACCINATION_STATUS_AGE_CASES_PUBLISHED_20261219.csv に保存。旧5セル保持、率再計算最大差 0.04990979663801909、丸め許容超過 []。commit 7145db0e92a9554d66acc75dd10eb88f2c50dadb、読み戻し true。0–11歳非掲載区分は欠測、1回接種独立区分なし、期間末分母、接種歴不明、年齢不明除外、90歳以上小分母、報告遅延に留意。正式分析・L3変更なし。次は同定義後続ADB資料で週拡張、重症死亡補完。


## 第308段階：接種歴別陽性者数5週拡張
記録日時JST：2026-12-19T14:08:13.055+09:00
索引・引継ぎ確認。第84・85回ADB https://www.mhlw.go.jp/content/10900000/000940730.pdf#page=2 および https://www.mhlw.go.jp/content/10900000/000942849.pdf#page=2 から5月2〜15日の82セルを追加、既存 data/analysis_ready/H01_VACCINATION_STATUS_AGE_CASES_PUBLISHED_20261219.csv 計205行、5週、11年齢区分、率153件、不明50件、90歳以上未接種分母非掲載2件（陽性129/153）。重複・列数異常0、率最大再計算差 0.04990979663801909、丸め許容超過 []。commit 240318b398d2e656b69c96ce3dad6dd658ab0562、読み戻し true。基準人口超過時分母非掲載、欠測維持。公表時点の異なる反復観測で因果推論不可。重症死亡追加なし、正式分析・L3変更なし、新規台帳なし。次は5月16日以降の連続週拡張と重症死亡補完。


## 第309段階：接種歴別陽性者数6週拡張
記録日時JST：2026-12-19T14:09:39.922+09:00
索引・引継ぎ確認。第86回ADB資料2-4 https://www.mhlw.go.jp/content/10900000/000945978.pdf#page=2 の5月16〜22日全41セル追加。data/analysis_ready/H01_VACCINATION_STATUS_AGE_CASES_PUBLISHED_20261219.csv 計246行、率183件、最大丸め差0.04990979663801909、重複・列数異常・丸め超過0。90歳以上未接種126人、分母非掲載。接種歴不明60セル。commit 9aedc1bd34350679ae6d2d31f986d310e128253a、読み戻し true。第87回相当の5月23〜29日資料は未取得、5月30〜6月5日候補 https://www.mhlw.go.jp/content/10900000/000955788.pdf#page=2 は未抽出。重症死亡未取得。正式分析・L3変更なし、新規台帳なし。


## 第310段階：接種歴別陽性者数9週拡張
記録日時JST：2026-12-19T14:11:57.556+09:00
索引・引継ぎ確認。厚労省 https://www.mhlw.go.jp/content/10900000/000948578.pdf#page=2 および第88回資料 https://www.mhlw.go.jp/content/10900000/000955788.pdf#page=2 と #page=3 の3週123セル追加。5/23資料検索抽出の集計年表記2021は令和4年注記・前後資料と矛盾するため2022として暫定登録、原本画像確認残。data/analysis_ready/H01_VACCINATION_STATUS_AGE_CASES_PUBLISHED_20261219.csv 計369行、率273件、最大丸め差0.04990979663801909、重複・列数異常・丸め超過0。接種歴不明90、その他分母欠測6。commit 7e7028700d966098c3f5aaf7fe27b22ad5567961、読み戻し true。重症死亡未取得。正式分析・L3変更なし、新規台帳なし。


## 第311段階：大阪府接種歴別重症・死亡公表表取得
記録日時JST：2026-12-19T14:13:25.041+09:00
索引・引継ぎ確認後、厚労省第90回ADB大阪府健康医療部資料 https://www.mhlw.go.jp/content/10900000/000964398.pdf#page=22 全表取得。2022年6月陽性判明、転帰7月3日時点。7年齢等区分と総計×3接種歴=24行（総計3行は重複集計）、陽性40373、重症13、死亡33。全行の接種群合計及び全10数値列の年齢区分合計一致。分母ゼロ2セルの率欠測。未接種と不明は合算、2回以下接種群は1回を分離不可、追跡期間不均一、全国週次と混合不可。data/analysis_ready/H01_OSAKA_VACCINATION_AGE_SEVERE_DEATH_PUBLISHED_20261219.csv commit 7d8052e850ca4c9f8a59891e9736b83251ebce2e 読み戻し true。H01-E05補助公表集計、正式L3変更なし、分析未許可。全国6/13以降未取得、新規管理台帳なし。


## 第312段階：大阪府接種歴別転帰3月・4月追加
記録日時JST：2026-12-19T14:15:06.671+09:00
索引・引継ぎ確認。厚労省第81回資料 https://www.mhlw.go.jp/content/10900000/000931584.pdf#page=25 と第84回資料 https://www.mhlw.go.jp/content/10900000/000940739.pdf#page=30 の抽出テキスト全表から48行追加、既存CSV計72行・3月/4月/6月。各月10数値列の内訳合計・接種群合計一致。3月転帰基準日は明記確認できず空欄、4月5/8。画像取得失敗のため原本画像照合未実施。5月未取得。7月以降は6/30発生届変更により未接種・不明分離、4回接種区分追加（https://www.mhlw.go.jp/content/10900000/000990105.pdf#page=17）、単純連結不可。data/analysis_ready/H01_OSAKA_VACCINATION_AGE_SEVERE_DEATH_PUBLISHED_20261219.csv commit 51a8675412af753a2f0bbcbd6ec9886a5167768e 読み戻し true。正式分析・L3変更なし、新規台帳なし。


## 第313段階：大阪府変更後接種歴別転帰取得
記録日時JST：2026-12-19T14:18:02.100+09:00
索引・引継ぎ確認。第99回ADB資料17頁 https://www.mhlw.go.jp/content/10900000/000990105.pdf#page=17 の2022-06-25〜08-21陽性判明・8/21転帰集計40行追加、既存CSV計112行。陽性767228、重症224、死亡579、全16数値列年齢内訳及び接種群合計一致。6月既存期間と重複、月次独立観測として連結不可。6/30発生届変更後様式で集計、4回・3回・2回以下・未接種・不明の5区分。原典抽出テキスト確認、画像未照合。5月未取得。第5波28446人 https://www.mhlw.go.jp/content/10900000/000892299.pdf と第6波119109人 https://www.mhlw.go.jp/content/10900000/000929082.pdf の別地域資料候補特定、表未取得。data/analysis_ready/H01_OSAKA_VACCINATION_AGE_SEVERE_DEATH_PUBLISHED_20261219.csv commit ad9b40cb057b974d77933c42d2846c159c4187e1 読み戻し true。正式分析・L3変更なし、新規台帳なし。


## 第314段階：第5・6波接種歴別転帰公表表取得
記録日時JST：2026-12-19T14:19:47.214+09:00
索引・引継ぎ確認。第70回ADB https://www.mhlw.go.jp/content/10900000/000892299.pdf と第80回ADB https://www.mhlw.go.jp/content/10900000/000929082.pdf の抽出テキストから76行保存。第5波年齢合計28446/279/89、接種群・集約照合異常0。第6波年齢合計119038/483/371、本文119109との差71人の理由不明、全40行をNOT_AUTHORIZED_TOTAL_DISCREPANCY。既知接種群との差35639/111/89は直接公表値でなく未登録。第5波未接種・不明合算、第6波分離、重症指標は非重症死亡も含む。率再計算、分母0欠測。画像未照合。大阪府と別系列。data/analysis_ready/H01_ADB_WAVE5_WAVE6_VACCINATION_OUTCOMES_PUBLISHED_20261219.csv commit 98612a32721bd7665e80acc4b04c417be5d8e46b 読み戻し true。正式分析・L3変更なし、新規管理台帳なし。次は第6波差71人の原典画像照合と5月大阪府補完。


## 第315段階：第6波原典画像再照合
記録日時JST：2026-12-19T14:21:23.193+09:00
第80回ADB原典 https://www.mhlw.go.jp/content/10900000/000929082.pdf 物理1頁画像と既存CSV第6波40行の感染・重症または死亡・死亡の120セルを目視照合。原典本文119109、表の感染者合計119038。差の理由は原典に記載なし。年齢不明と断定不可。既存保留状態維持。大阪府5月資料は検索で直接該当表を確認できず、追加0行。正式分析・L3変更なし、新規台帳なし。次は第89回前後の大阪府提出資料を会議別に確認。


## 第316段階：大阪府5月欠月の会議別探索
記録日時JST：2026-12-19T14:23:20.697+09:00
厚労省会議索引 https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000121431_00348.html から第87・88・89回藤井先生提出資料を取得（https://www.mhlw.go.jp/content/10900000/000948593.pdf 19頁、https://www.mhlw.go.jp/content/10900000/000955801.pdf 31頁、https://www.mhlw.go.jp/content/10900000/000959362.pdf 18頁）。3資料の抽出テキストで「ワクチン接種歴」一致なし。画像全頁確認は未実施、該当表不存在とは断定しない。第89回資料6頁の日別陽性者数から5月合計78692（6/29時点）を算出、接種歴別・重症死亡別内訳なしのため既存接種別CSVへ追加しない。欠月探索を一旦保留し、次はH01直接予防行動及び年齢別転帰の既存資料充足確認へ移行する方針。正式分析・L3変更なし、新規台帳なし。


## 第317段階：直接予防行動の既存資料確認
記録日時JST：2026-12-19T14:24:56.161+09:00
索引・変数正本REQ-003/004確認。data/analysis_ready/H01_H08_JACSIS_BEHAVIOR_ENDPOINTS_20261218.csv 8行（8622人、2020/2023、外出等4行動）、H08_NORMS_PREVENTIVE_BEHAVIOR_PUBLISHED_20261218.csv 6行（1034人、手洗い係数3行うち1行ラベル矛盾保留）、H08_GOVERNMENT_TRUST_PREVENTIVE_SCORE_PUBLISHED_20261218.csv 3行（25482人、マスク高信頼96.6/低92.6%、社会的距離87.1/81.5%、調整済み割合）を全行確認。異なる標本を結合しない。REQ-003内閣官房 https://www.cas.go.jp/jp/seisaku/ful/bunkakai/corona19.pdf とREQ-004 https://www.jstage.jst.go.jp/article/jph/68/9/68_20-112/_pdf の直接取得は双方アクセス失敗。新規数値追加なし、原典未再照合。次は内閣官房資料の移転先・代替公表表を探索。正式分析・L3変更なし、新規台帳なし。


## 第318段階：直接予防行動公表値補完
記録日時JST：2026-12-19T14:26:58.322+09:00
索引・引継ぎ確認後、ESRI図表2 https://www.esri.cao.go.jp/jp/esri/content/e_dis383.pdf#page=8 から10行、Shimizu https://pubmed.ncbi.nlm.nih.gov/34894762/ から7行、CDC EID図1 https://wwwnc.cdc.gov/eid/article/29/9/pdfs/22-1754.pdf#page=5 から28行、計45行を取得・保存。抽出テキスト確認、画像未照合。ESRI手洗い・うがい複合、Shimizu自己申告CLIで確定感染ではない。CDC調査波の正確な実施日・標本数未確認。内閣官房旧URL https://www.cas.go.jp/jp/seisaku/ful/bunkakai/corona19.pdf#page=141 の月次マスクグラフ抽出テキスト確認、系列対応不明のため未転記。異なる調査を連結しない。data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv commit dff58050b53a555c74cfdacb3fbc4924573f97cf 読み戻し true。正式分析・L3変更なし、新規管理台帳なし。次は内閣官房グラフ画像照合とCDC調査期間確認。


## 第319段階：予防行動原著表の全14指標補完
記録日時JST：2026-12-19T14:29:01.912+09:00
Kusama DOI 10.3201/eid2909.221754 原著 https://wwwnc.cdc.gov/eid/article/29/9/22-1754_article とPDF物理3頁Table1から14指標×4波×人数・割合112行追加、計157行。各波期間・分母 2020-08-25_to_2020-09-30:24651; 2021-02-08_to_2021-02-26:22350; 2021-09-27_to_2021-10-29:27348; 2022-02-01_to_2022-02-28:28963。延べ103312、実人数41510、全4波11804、20–79歳、常時実施。既存図系列28行は別保持・未許可。2020社会的距離41.8対既存41.9、うがい44.0対44.1、図画像未照合。人数から割合再計算最大差0.05233289454438861pt、許容超過[["social_distance",0,0.052257514908120584],["surface_sanitation",2,0.05233289454438861],["avoid_close_talking",2,0.051543074447863546]]。内閣官房旧PDFアクセス不能。表抽出テキスト使用、画像未照合。data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv commit af20627f3442d6a0b17d072b084d370a98e9c4bf 読み戻し true。正式分析・L3変更なし、新規台帳なし。次は原著Table3社会属性別調整済み効果確認。


## 第320段階：社会属性別予防行動公表区分
記録日時JST：2026-12-19T14:31:06.407+09:00
索引・引継ぎ確認。原著HTML Table3 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-t3 の14×7全98セルを既存CSVへ原記号で追加。82,201回答（独立人数ではない）。区分頻度 {"+":38,"-":17,"+++":10,"NS":27,"---":1,"++":5}。+ 0〜5%、++ >5〜10%、+++ >10%、- >-5〜0%、-- -10〜-5%、--- <-10%、NS 非有意。年齢10歳階級、教育3階級、等価所得4階級の各1段階増加、人口密度上位20%対その他、女性対男性、JASTIS対JACSIS、調査波増加。正確な係数・CI・個別p値は表にない。数値変換禁止、H01/H08/H10補助資料のみ。data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv commit 042b0015a2f48fbe7e93f5e0ed305020812e35f1 読み戻し true。正式分析・L3変更なし、新規台帳なし。次は原著補足資料の正確な推定値の有無を確認。


## 第321段階：補足表5–7調整済み推定値（第1バッチ）
記録日時JST：2026-12-19T14:36:38.491+09:00
原著補足 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf を確認。14行動×4比較（波、JASTIS対JACSIS、女性対男性、低人口密度対上位20%）56推定値×4指標=224行追加。有意45/56、CI範囲外0。GEE/IPW公表値、103312延べ回答、単位pp、p不等号保持。Table3の順序尺度モデルと別扱い。年齢5・教育3・所得4比較の残り168推定値は次段階。画像未照合、参照頁は表の所在頁（複数頁にまたがる）。data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv commit 2f67430b4139e3f5f0312fbf74e9216732f8fcea 読み戻し true。正式分析・L3変更なし、新規台帳なし。


## 第322段階：補足表5–7残り168推定値取得
記録日時JST：2026-12-19T14:40:50.161+09:00
原著補足 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf 物理4–6頁から年齢70・教育42・所得56（未回答14含む）の168推定値×4=672行追加。有意数（未補正p<.05）59/23/32、CI範囲外0。比較基準20–29歳、中高卒、200万円未満。所得最上位は原表>600万円表記保持。延べ103312回答。抽出テキスト使用、画像未照合。前段階56と合わせ224推定値。CSV計1151行。data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv commit 2a825b33e3600b3ac7fdfc8cb9f05a31b7d02ca2 読み戻し true。正式分析・L3変更なし、新規台帳なし。次は補足表2の行動間phi係数91組をネットワーク補助証拠として取得。


## 第323段階：予防行動間φ係数91組の取得と検証
記録日時JST：2026-12-19T14:40:00+09:00（作業記録上の時刻。実保存秒は未取得）
既存第322段階までのCSV1151行及び方法論v1.2を確認し、Kusamaら（2023）のCDC原著補足 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf#page=2 （Appendix Table 2）をテキスト・PDF頁画像で照合。14種の予防行動の無方向の組合せ14×13/2=91組のφ係数を全件取得。対角14個の1.00は独立関係ではなく対象外、上三角NAも対象外。値は0.15〜0.71、全91値は正である。最大：social_distance×avoid_close_talking=0.71、次いでavoid_crowds×avoid_high_risk_contacts=0.59、avoid_travel×avoid_going_out=0.54。103312は延べ回答で独立人数ではない。原著掲載2桁値でありp値・95%CIはAppendix Table 2に掲載されない。行動間のφは因果・政策効果を示さず、重複する個人・調査波を独立観測に換算しない。
既存 data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv へ91行追加（合計1242行）。source=CDC_EID_APPENDIX_T2、measure=phi_with_{相手行動}、analysis_status=NOT_AUTHORIZED_PUBLISHED_ASSOCIATION。行キー91件一意、値域チェック0.15〜0.71、全14行動対の組合せ完備91/91。CSVコミット b4aaafd7689d0d34ce93f4e83602d7d910bcb4e1、GitHub読み戻し件数・一意性確認済。H01/H08/H10の補助関連に限定し、正式84関係・QA採用・正式統計分析の許可判定は変更なし、新規台帳なし。次は同補足Table 4の社会属性別記述割合と既存Table 3/Appendix Tables 5–7の独立照合、不一致があれば原典意味・原値を検証する。


## 第324段階：社会属性別予防行動実施割合280セル取得・初期照合
記録日時JST：2026-12-19T14:45:33.238+09:00
既存研究入口・第323段階正本・CSVを読み、Kusamaら（2023）CDC原著補足Appendix Table 4（https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf#page=3 、PDF物理3頁）を本文抽出と原著PDF頁画像で照合。全体1区分、性別2、20–79歳年齢階級6、最終学歴4、等価所得5（無回答含む）、居住都道府県人口密度2の計20区分×14種類の予防行動=280公表割合を読み取った。原表は小数第1位、単位%。14行動の原典分類は「3密」「個人衛生」「社会的接触回避」。すべて調整前の記述割合であり、GEE/IPW調整済み推定値との混同禁止。
既存 data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv にsource=CDC_EID_APPENDIX_T4、measure=compliance_percent_{原表区分識別子}、status=NOT_AUTHORIZED_PUBLISHED_UNADJUSTEDで280行追加（1242→1522行）。20×14の全キー一意・行数一致、値は15.6〜94.3%、全280行が0〜100%かつ数値、小数第1位の形。公表「103312」は4調査波の延べ回答件数であり独立人数でも各属性区分のnでもないので、属性別行のsample_n欄は空欄、全体14行のみ延べ回答数を付した。原表の高所得端点はPDF画像で「≥6.00 million JPY」と読め、テキスト抽出に「>6.00」表記の差があるため区分識別子をincome_ge_6m_jpyとし、厳密な境界の確定と補足表5–7との同一性は保留する。
性別についてTable 4の女性－男性の単純割合差は14行動すべて正（7.1〜17.7パーセントポイント）。原著Table 3の女性対男性の方向分類も全14行動正（+++ 10件、++ 4件）、方向一致14/14。既存Appendix Tables 5–7の女性対男性の調整済み差も14/14取得済みで全て正、ただし原表間の単純差は同一量でなく数値一致を要求しない。これらの結果は政策効果・因果立証ではなくH01/H08/H10の補助情報に限定。
保存コミット：39a96685d059dc7461671acc9b260d99e3c64e18。CSV GitHub読み戻し：blob a2a4a0a939282ea39cf7080bb86449b48bd1adf8、総1522行・Table 4 280行・20区分×14行動・重複0。新規管理台帳0件。正式84関係充足判定・分析許可・M01〜M09の正式実行・他の正本のQA判定は変更なし。
次段階：Table 4の高所得区分境界の原著表・脚注の意味確認、Table 3の原記号方向と調整済み差の対応を属性全体へ拡張したQA、過去Table 1で0.05ポイント超の3セルと報告済みの属性別集計1件差の独立再照合を優先する。必要な差だけ再確認し、既存ファイルへ追記する。


## 第325段階：Kusama原著表間の整合性・境界定義監査
記録日時JST：2026-12-19T14:47:53.814+09:00

対象：Kusama et al. (2023), DOI 10.3201/eid2909.221754。公式原著Table 1 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-t1 、Table 3 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-t3 、原著本文 https://wwwnc.cdc.gov/eid/article/29/9/pdfs/22-1754.pdf#page=3 、公式Appendix PDF https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf （物理3–6頁）を原著テキスト・PDF画像で確認。既存 data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv は1522行、読み戻しblob a2a4a0a939282ea39cf7080bb86449b48bd1adf8。原典の公表値に変更が必要と断定できないためCSV数値の修正・追加は行わない。

(1) Table 3（14行動×7属性＝98原記号）について原著HTMLの全98セルを独立照合：不一致0。原記号集計は正53（+38, ++5, +++10）・負18（-17, ---1）・非有意27。旧第320段階の「属性別表の負17・非有意28」との差1件は「調査方式の違い（JASTIS vs JACSIS）」列の手集計（旧：正2/負8/非有意4、正：正2/負9/非有意3）に帰属する。CSV原記号は修正不要。

(2) Table 3の直接比較可能な4種（調査波、JASTIS vs JACSIS、女性 vs 男性、人口密度）について各14行動、Appendix Tables 5–7の調整済み差224件のうち対応する56推定値で方向照合。4×14=56キー全件あり。Table 3非有意12件は方向判定から除外。非有意以外44件のうち36件同方向、8件逆方向。逆方向の8件はすべて「居住都道府県人口密度」：ventilation、social_distance、gargling、respiratory_hygiene、avoid_touching_face、avoid_travel、avoid_going_out、avoid_close_talking。Table 3は「高密度上位20%を低密度と比較」（脚注低密度基準）を示す一方、Appendix Tables 5–7は高密度が基準で「低密度－高密度」の差を示す。Appendix符号を反転して比較しても上記8件が逆方向で、全8件のAppendix側は各p<0.05。crowd_avoidanceはTable3の高密度＋に対しAppendix「低－高」が−1.5pp（p=0.065）；符号反転後は方向一致するが有意性は異なる。これは表間の実質的な整合性問題であり、原著による理由・推定条件は不明。恣意的な符号反転、CSV原値上書き、政策効果や因果結論への転用は禁止。Table3は順序尺度／傾向をまとめた表、Appendixは個別の数値推定値であり、別の対象比較に無理に同一量を仮定しない。

(3) 高所得境界：Appendix Tables 4–7のPDF画像では「≥6.00 million JPY」表記。原著本表Table 2のPDF画像も「≥6.00」。一方Table 3のHTML脚注には「>6.00」と記述。本文・公表表間の境界表記が一致しない。既存Appendix Table 4の measure=...income_ge_6m_jpy は補足資料表記と一致し、変更不要。Table3の元区分に6.00ちょうどを含むかどうかは公表文献から断定できず、厳密な統一・境界の再符号化は保留。

(4) 原著Table1の14行動×4波56セルの公表「Yes人数÷回答数」から1桁百分率の差を確認。公表値との差絶対値が0.05pp超のセルは4件（従来3件の記録を訂正）：2020 JACSIS social_distance 10317/24651→41.8522575% vs 公表41.8%；同年gargling 10859/24651→44.0509513% vs 公表44.0%；2021 JACSIS surface_sanitation 5648/27348→20.6523329% vs 公表20.6%；同年avoid_close_talking 12266/27348→44.8515431% vs 公表44.8%。差は各0.051〜0.053pp。原著Table1の全回答集計人数と4波人数の合計はmask 91377対91376、respiratory_hygiene 75845対75844、surface_sanitation 21378対21377、avoid_high_risk_contacts 61173対61174と4行動に±1件の差。原著Methodは記述統計も含めinverse probability weighting（IPW）使用と明記。独立丸め・重み付けなどの可能性があり理由確定不能、人数と率どちらも原文保持、補正・上書きなし。

(5) 研究影響：H01・H08・H10用の公表文献補助データのみ。人口密度の属性効果8件について表を横断した統一解釈は保留。正式84関係の充足判定・M01〜M09の正式統計分析・分析許可・QA採用判定は不変。CSV行数1522、今回追加0、管理台帳新設0。次は人口密度の符号の不一致について原著本文・モデル符号／著者訂正情報を確認し、必要なら学術上の資料間不整合として別記する。公表データを根拠なく修正しない。


## 第326段階：人口密度の参照群と方向整合性再検証
記録日時JST：2026-12-19T14:50:00.168+09:00
対象文献：Kusama et al., 2023, DOI 10.3201/eid2909.221754。CDC本文 https://wwwnc.cdc.gov/eid/article/29/9/22-1754_article 、原著Table 3 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-t3 、原著補足PDF https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf （Table 4＝PDF物理3頁、Tables 5–7＝物理4–6頁）。原著PDF物理4・5頁の画像でも参照群と値を確認した。

【再確認した原著表記】原著Table 3の見出しはHigh population density、脚注††は「高密度上位20% vs 低密度（参照群）」を明示。Appendix Tables 5–7の人口密度欄は逆に「High, top 20% = Referent」「Low, <80%」行に推定値を掲載。したがって表記上の比較方向は正反対。主文Methodでは都道府県人口密度を二値変数化し、GEE/identity link/Huber–White・IPWを使用、モデル係数の符号の特別な反転規則は記載なし。Main Table 3の説明は「方向と大きさの区分」であり別の順序ロジスティック回帰モデルとは認定できない。

【14行動の数値方向検証】既存Table 4（非調整）の「高密度－低密度」の割合差の符号と、Appendix Tables 5–7の「Low行」に掲載された調整済み差の符号は14件中13件一致。例：換気 +4.3pp と +4.9pp、社会的距離 +2.1pp と +2.7pp、うがい +7.3pp と +6.7pp、外出自粛 −3.5pp と −2.8pp。例外は手指消毒：生割合 −0.2pp とAppendix推定 +0.3pp、Appendix p=0.752の非有意。調整前後は別の量なので、この符号差単体は異常の証明ではない。しかし13/14が「高密度－低密度」の方向と整合し、表にある「低密度－高密度」の参照群指定とは系統的に逆方向となる可能性がある。参照群ラベルか推定値符号の原著掲載不整合の疑いが強いが、誤記の存在・修正先は未確定。原数値の自動符号反転を禁止。

【Table 3との関係・前段階の限定修正】第325段階で人口密度8件を「Table 3とAppendixの数値方向が食い違う」と扱ったのは、Appendixの印刷されたLow-vs-High基準群を字義通り適用した結果。推定値をそのまま見れば、この8件はTable 3の高密度の原記号方向及びTable 4の高密度－低密度の粗割合方向と一致する。したがって「8件が実質的に逆の関連を支持する」とは断定できない。残るcrowd_avoidanceはTable 3の高密度＋（有意）に対し、Table 4の高－低 −2.1pp、Appendix印字値 −1.5pp（p=0.065）で相違しており、標本・モデル・有意性の差を考慮し継続保留。

【標本・訂正情報】Main Table 3には82,201 responses、Appendix Tables 5–7には103,312 responsesとの記載があり、21,111件差。Table 3脚注には教育Otherや所得無回答の除外が書かれているが、差の完全な内訳・モデル完全一致は未証明。CDC本文、原著表、PubMedの書誌情報、2026-12-19のDOI・著者名・correction/erratum検索では、この疑義を明示的に解消する公式訂正文は確認できず、「公式訂正が存在しない」との断定はしない。

【GitHub更新】既存 data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv のAppendix Tables 5–7人口密度に対応する14行動×4指標（adjusted_difference、95%CI上下限、p値）=56既存行のanalysis_statusのみを NOT_AUTHORIZED_PUBLISHED_ESTIMATE_DENSITY_REFERENCE_UNRESOLVED に変更。既存のsource・measure名・値・出典URL・recorded_jstは保持、CSV総1,522行・新規行0。データ変更コミット6e2c8a7459950a99d0e1d42fad8c6d871b9f63ef、読み戻しblob 5aa0a65e8729b6827ecffa8cc9949850aaa6d0b6、全56行状態一致かつ内容全文一致。原著Table 3およびTable 4は未変更。H01/H08/H10補助文献の解釈は「人口密度効果の方向は参照群不一致のため一時保留」。正式84関係の充足判定、正式M01–M09実行許可、QA採用、109項目、最上位研究計画は不変。新規台帳作成0件。

【次工程】元データ／著者から人口密度の正確な変数符号と補足表の参照群ラベルの整合について根拠を入手できる場合だけ方向を確定する。新規資料の実取得まで、既存56行のHOLDを解除しない。必要なら同論文Appendix Table 8–10（潜在クラス・集団属性）の既公表値を、異なるモデル・異なる最終アウトカムとして限定的に収録する。新規統計分析は禁止。


## 第327段階：Kusama潜在クラス補足Tables 8–10全表取得
記録日時JST：2026-12-19T14:52:31.146+09:00
索引RESEARCH_INDEX.md・最新HEAD・既存CSV（1522行）・第326段階引継ぎ・方法論v1.2を確認後、原著Kusama et al. (2023) DOI 10.3201/eid2909.221754 のAppendix PDF https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf#page=7 （物理7頁 Tables 8/9）と https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf#page=8 （物理8頁 Table 10）を原著テキスト・PDF頁画像で照合。潜在クラス（LCA）について以下の公表値を既存 data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv に追加。
- Appendix Table 8：低遵守、個人衛生、社会的接触回避、包括的遵守、全回答の5群×14行動の実施割合70行（小数第1位、単位%）。値域は原表の数値のまま保存。全回答のマスク実施割合はTable 8で88.4%、既存Table 4の全回答88.5%と0.1pp差がある。両原値を区別し統一・補正しない。
- Appendix Table 9：潜在クラス4群+全回答の公表件数5行と、属性19区分×5群×（件数・割合）の190行、計195行。クラス別回答数=19509、24445、33282、26076、総計103312、加算一致。性別2、年齢6、学歴4、所得5、人口密度2の各属性軸について、各クラス列の分類合計はそのクラスの件数と一致（5軸×5列、異常0）。ただし各属性行についてクラス4群合計と公表「All participants」欄の差は10区分に各±1件：男性、女性、学歴4区分、所得最上位・所得無回答、人口密度低・高の計10区分。公表脚注の合計は103313と印字され、主表・4群合計の103312との差1件。独立した参加人数でなく、同一人複数波を含む延べ回答数。本文に41,510人の独立参加者が掲載。
- Appendix Table 10：3比較群（個人衛生、社会的接触回避、包括的遵守）×16説明変数（波、調査種別、性別、年齢5、学歴3、所得4、人口密度1）=48オッズ比と95%CI上下限・公表p値の計192行。低遵守クラスを参照群とする多項／潜在クラス所属の調整済みオッズ比であり、感染予防効果そのものを示さない。48/48でORが95%CI内部、48/48で公表p<.05と95%CIの1包含による二値有意判定が一致。公表p<.05は41/48件で、研究計画のBH-FDR再判定や独立統計分析を実施したものではない。所得高位群はTable 9の「≥6.00 million JPY」に対してTable 10が「≤6.00」と印字するため、Table 9の5群×2行=10行とTable 10の3群×4指標=12行を INCOME_BOUNDARY_UNRESOLVED とし、表記どおりのキーのまま改変せず保留した。既存Table 3/5–7の所得境界疑義と併記する。
CSV増分457行（Table 8：70、Table 9：195、Table 10：192）、1522→1979行。全457キー一意、必須列9列、各数値・標本群の範囲及びOR・CI・pの組構造チェック済。保存commit 1eec5f41942b2a5de67479a3214691b60d82a13e、blob b7d7d75fb70e36b5e0a51584161c6cd7199470b1。GitHubから再取得し行数・ソース別件数・属性軸5群の内訳・48ORのCI/p整合性を検証。補足表を複写した公表値であり、本研究の新規統計分析や新規の科学的立証ではない。LCAという原著のモデルは正式M01–M09に自動追加しない。

分類に伴う主要な注意：Table 8の4群は相互排他的分類であり、個別14行動の効果量とは独立な成果系列。年齢・学歴・人口密度の関連は因果関係ではない。H08/H10の属性別予防行動パターンに関する補助証拠とし、H01への仮説経路は「行動パターン」の観測補助と明示。第326段階の人口密度56行の参照群未解決HOLDは維持する。新規台帳0、正式84関係・研究計画・分析許可・QA採用状態不変。

次段階：Table 9脚注103313との差1件と属性別10か所の±1件不一致、Table 8/4のマスク率0.1pp差、Table 10の所得高位「≤6.00」の境界を原著著者訂正・モデル計算条件から追加確認。根拠が確定するまで公表原値の修正は禁止。必要に応じ同論文の潜在クラス別時点推移（主文Table 4やFig 4）を、回答波の構成変化・反復回答・重み付けを考慮した公表資料として取得する。


## 第328段階：Kusama潜在クラス波別割合追加と原著表記監査
記録日時JST：2026-12-19T14:54:27.105+09:00
既存RESEARCH_INDEX.md・最新GitHub HEAD・方法論v1.2・CSV1979行・第327段階引継ぎを確認。Kusama et al. (2023) DOI https://doi.org/10.3201/eid2909.221754 、CDC Appendix PDF https://wwwnc.cdc.gov/eid/article/29/9/22-1754-app1.pdf#page=7 （PDF物理7頁 Tables 8/9）、#page=8（物理8頁 Table 10）を原著頁画像で再確認。原文値の意味・取得状況と以下の疑義を評価。
(1) Table 9の表内合計と各クラス数は19509+24445+33282+26076=103312で一致。原著Table 9脚注の103313（本文・原著Table 2・同表合計・Appendix Table 10脚注103312と差1）は原著頁画像に明確に印字されている。脚注誤記の可能性が高いが著者の訂正文・実測原本は確認されず、脚注を書き換えない。新たな統計的証明の対象ではない。Table 9の19属性区分について、4クラスの各属性人数和と同表「All participants」欄の比較では、男性・女性・学歴4階級・高所得・所得無回答・低密度・高密度の計10区分で各±1件の不一致をGitHub正本から再現。いずれの属性軸でも各クラス列の区分人数の総和はクラスnと一致（5属性軸×5クラス=25検証、差0）。各±1差の原因は確認できず、「四捨五入」と断定しない。原著全数を保持し、調整用の残差配分をしない。
(2) 原著Table 9の高所得区分はPDF画像で「≥6.00 million JPY」、Table 10は「≤6.00 million JPY」と明示。このままなら「≤6.00」は同表の「<2.00」「2.00〜3.99」「4.00〜5.99」と区分が重複するため、参照先・方向と表記に疑義がある。Table 10が「≥6.00」の誤記との仮説は自然だが、著者確認・公式訂正なしでは断定不可。既存Table 9の10行とTable 10の12行の保留状態を継続し、公表値・カテゴリー名は修正しない。
(3) Appendix Table 8の全回答マスク遵守率88.4%、Table 4の88.5%と同じ対象n=103312だが0.1pp違う（原著画像でも確認）。推定母集団・丸め方法の詳細は原著資料に明示なく、どちらかを置き換えない。潜在クラスモデルに関して原著は14行動のうちφ>0.7の「社会的距離 vs 近距離会話」の後者をクラス同定から除外しており、Table 8の14項目表示は潜在クラス同定への投入14項目を意味しない。これを分析設計注記として保持。
(4) CDC本文 https://wwwnc.cdc.gov/eid/article/29/9/22-1754_article とFigure 3 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-f3 から、調査波別潜在クラス割合の表示値を追加。JACSIS2020：低22.1%、個人衛生20.0%、接触回避32.7%、総合25.2%（n24651）。JASTIS2021：21.6/21.7/31.1/25.6（n22350）。JACSIS2021：15.2/24.4/33.2/27.2（n27348）。JASTIS2022：17.4/27.6/31.8/23.2（n28963）。4波×4群=16原著表示値、各波合計100.0%。既存 data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv に追加し1979→1995行。Figure 3は全回答の波ごとの横断分布であり、4波回答者11804人のFigure 4サンキー図の個人内遷移率ではない。人数nを割合に乗じて整数人数の確定値を作らない。同一人重複、調査方式の違い（JACSIS/JASTIS）、調査対象構成変化、IPW、季節性により前後差を政策の因果効果としない。
(5) 公表数値の表記不一致の公式訂正情報をCDC記事、PubMed PMID 37487165、JASTIS研究成果ページ、著者・erratum/correction検索で調査。今回の調査範囲では明示的な訂正文を確認できなかったが不存在断定はできない。
保存CSVコミット 7358e738551d543e225289eb4382e76036bba53b、GitHub読み戻しblob 20a60d527f60dc86358d9be162370466ef1b1358、計1995行・新規Figure3 16行・全文一致。H08/H10への補助情報、H01の予防行動関連補助。正式84関係、原109項目、QA採用、方法論M01〜M09、正式統計分析許可は不変、新規管理台帳0件。
次の優先作業：原著Main Table 4の4潜在クラス×属性別の調整後確率差と信頼区間を取得すれば、Table 10のオッズ比とは異なる尺度で社会的格差を評価できる。ただし既存データとの重複・標本粒度・調整群を先に確認。Figure4は公表画像で個人別の正確な遷移件数が得られないため、図の幅から精密な遷移人数・率を捏造しない。


## 第329段階：原著Main Table 4の潜在クラス所属確率差
記録日時JST：2026-12-19T14:56:54.377+09:00
GitHub研究入口・研究引継ぎ第328段階・統一CSV1995行のGitHub HEADを確認後、Kusamaら（2023）CDC原著Main Table 4 https://wwwnc.cdc.gov/eid/article/29/9/22-1754-t4 を読み取り、本文Methods https://wwwnc.cdc.gov/eid/article/29/9/22-1754_article および本文PDF https://wwwnc.cdc.gov/eid/article/29/9/pdfs/22-1754.pdf とモデルの対応を確認。原著PDFの頁画像取得は今回ウェブスクリーンショットのアクセスエラーで完遂できず、Main Table 4の公表値の直接確認の正本は公式HTMLテーブル、本文PDFのテキスト抽出を補助資料とした。このアクセス制約を画像照合済みとは扱わない。

対象は「潜在クラスに属する調整済み予測確率の差」（percentage point, pp）であり、既存Appendix Table 10の多項ロジスティック回帰のオッズ比ORとは異なる尺度。原著は multinomial logistic regression + generalized estimating equations (GEE)、parametric g-formula による各クラス所属確率の絶対差と95%CI・公表p値を報告。因果政策効果ではない。比較基準はJACSIS、男性、20–29歳、中高卒、等価所得200万円未満、居住都道府県の低人口密度。調査波は1波増加当たりの差。

Main Table 4の16比較（per wave, JASTIS vs JACSIS, 女性 vs 男性, 年齢30–39/40–49/50–59/60–69/70–79 vs 20–29, 専門短大/大卒/Other vs 中高卒, 所得200–399万円/400–599万円/600万円超/無回答 vs 200万円未満, 高密度 vs 低密度）×4潜在クラス=64比較の公表値×各4指標（調整済み確率差、95%CI下限、上限、p値）=256行を既存 data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv に追記。source=CDC_EID_MAIN_T4、measure={比較名}_{adjusted_probability_difference_pp|ci95_lower_pp|ci95_upper_pp|p_value}、period=2020-2022、sample_n=103312（延べ回答、独立人員数ではない）。単位はppでありオッズ比・危険比・因果効果と混同しない。

例：波増加当たり低遵守−2.8pp（95%CI −3.3〜−2.3、p<.001）、個人衛生+2.6pp（2.1〜3.0、p<.001）。女性 vs 男性で低遵守−15.8pp（−17.0〜−14.7）、総合的遵守+10.7pp（9.2〜12.3）、両者p<.001。人口密度：高 vs 低で低遵守−0.3pp（p=.685）、個人衛生+1.3pp（p=.041）、接触回避−4.1pp（p<.001）、総合的遵守+3.1pp（p<.001）。これらMain Table 4の人口密度比較は低密度を参照群と明記しており、第326段階のAppendix Tables 5–7に関する参照群疑義56行を解除する根拠にはならない。

QA：64推定値すべてが95%CI下限≤推定値≤上限、64/64で公表p<0.05と「95%CIが0を跨がない」の二値判定整合。未補正p<.05の比較は40/64、非有意24。各説明変数ごとの4クラス確率差合計は絶対値0〜0.2pp（小数1桁表示の丸めと整合する範囲）、全16比較の合計絶対値最大0.2pp。64比較×4行=256一意キー、重複0。Appendix Table 10とはオッズ比の参照クラス・尺度が異なるため、同一数値・同一の有意結果数の一致を求めない。
原著HTMLのEducation Otherの値（+2.7,−3.7,−2.4,+3.4pp等）が行ラベルずれで「Equivalent income, million JPY」に位置するため、4クラス×4指標=16行を measure=education_other_unlabeled_line_vs_secondary...、status=NOT_AUTHORIZED_PUBLISHED_MARGIN_EDUCATION_LABEL_UNRESOLVED として保留。原著 Main Table 4 の高所得ラベルは「>6.00 million JPY」で、既存Appendix Table 9の「≥6.00」、Appendix Table 10の「≤6.00」と不一致。高所得群4クラス×4指標=16行にINCOME_BOUNDARY_UNRESOLVEDの保留状態を付した。このうち低遵守の区間はHTML上「–3.4 [–6.3 to –0.4)」と開始括弧のみ不一致のため追加でCI_PUNCTUATION_UNRESOLVEDを付与。数字は原表のまま保持し改変しない。

CSVは1995→2251データ行。保存コミット f779c9280fb162508ff0854ed002598ce9d9fd41、読み戻し blob b5fa440b66fc9d01ba09c77226ddaea2437b2ac5、総2251行、追加256行、16比較×4群×4数値、重複0確認。通常ステータス224行、表記保留32行。既存値変更0、新規台帳0。H08/H10の社会属性による予防行動パターンの補助文献に限定、H01は予防行動関連の観測補助のみ。正式84関係・M01〜M09正式統計分析許可・採用QA・方法論・最上位研究計画の状態変更なし。

次工程：Main Table 4の教育Other行が本当にOther教育群であるか公式表画像または別の正式掲載先で特定し、表記保留を解除できる場合のみ変更。上位所得区分について原著・補足資料の原典表記を保持し、著者訂正がなければ推測による境界再符号化は行わない。これ以上同論文の公表表を反復収集せず、H08/H10の仮説末端で必要な倫理アウトカムへの接続・既存84関係の不足と本研究の未取得変数を再点検し、補助文献と主たる実数値ネットワークを混同しない。


## 第330段階：正式H01全8関係の共同観測再集計・方法適格性監査
記録日時JST：2026-12-19T15:02:54.037+09:00
管理根拠：RESEARCH_INDEX.md→最上位計画3.13、docs/ETHICS_HYPOTHESES_VERIFICATION_VARIABLE_REGISTER_20261217.md のH01正式8関係、2026-12-19第295段階の実行順H01→H08→H02→H09→H04（支援前）→H05（支援前）→H06→H04/H05（支援後）→H07→H03→H10を再確認。第317–329段階でH08/H10潜在クラスの補助文献収集に過度に拡張した進行はH01実証段階の主要ノード結合・方法適格性より優先しない。今後はH01を完了確認するまでH08以降の独立作業へ移行しない。

既存3 CSVの原本をGitHubから再取得し、全行とキーで数値存在を独立再集計：
① data/analysis_ready/H01_POLICY_MOBILITY_CASES_PREF_WEEK_LAG_SEASON_CANDIDATE_20261219.csv Blob 87dfc19f0e5d4943996ddb10d1107a1fce53e7a0 47県×126週5922行（報告方式変更前5828行）、週×県キー重複0。
② data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv Blob 0dae8df9d72180557741ebf540c9a326896b55c2 全国126週（変更前124週）、週キー重複0。搬送困難は全国全体ではなく52消防本部に限定。
③ data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv Blob 325e299eb9dfce065b621c394a5375c0232ee3a9 変更前47県×124週5828行。原定義を混ぜず、いずれか1出典の非負有限検査件数がある5142行、どの出典もない686行を再確認。

正式H01-E01〜E08を原著概念の順序・意味で再点検。数値対の全期間／変更前／変更前かつ既存調整列有限の観測数は：
E01 政策→予防行動：5922／5828／5640 県週（emergency_days_lower×residential_week_mean; 調整列は先行4週報告陽性率＋季節sin/cos）。
E02 予防行動→感染規模：5922／5828／5640 県週（residential_week_mean×weekly_positive_reports_per_100k; 同調整列）。
E03 感染規模→重症化：126／124／120 全国週（new_positive_reports_sum×severe_daily_mean; 先行4週陽性報告平均＋季節）。
E04 ワクチン→感染規模：78／76／75 全国週（vrs_second_week_sum×new_positive_reports_sum; 調整列=前週第2回接種、先行4週感染、Delta/Omicron標本比、季節）。
E05 ワクチン→重症化：78／76／75 全国週（vrs_second_week_sum×severe_daily_mean; 同調整列）。
E06 重症化→医療逼迫：125／123／119 全国週（severe_daily_mean×transport_difficulty_52_departments_sum; 先行4週感染、変異株比、季節）。
E07 重症化→死亡：126／124／120 全国週（severe_daily_mean×death_report_increment_sum; 同調整列）。
E08 医療逼迫→死亡：125／123／119 全国週（transport_difficulty_52_departments_sum×death_report_increment_sum; 同調整列）。
これは第296段階の数値対の独立再検証であり、各関係を正式に立証した件数ではない。E04/E05の既存調整列をすべて必要とする場合75/76なのは接種開始週2021-04-12の前週VRS第2回接種欄が空欄だからであり、欠測をゼロにしない。

重要な残課題：
E01/E02 住宅滞在変化率は「直接マスク・手洗い・接触頻度」ではなく外出／予防行動の代理。第317–329段階の予防行動公表論文は全国調査・対象期間・母集団が異なり、県週の政策×直接行動×感染の実数値三変数結合とは見なせない。政策の上下限不一致47県週、変更前の下限曝露ゼロ5458・非ゼロ370県週を確認。報告件数の測定・検査差、感染増加が政策・自発行動を変える逆方向の反応、時間差が未確定。
E03/E05/E06/E07 「重症者数」は既存全国週次での日々の保有患者数の平均であって「新規重症化」ではない。E04/E05の第2回接種週次件数は接種率・免疫獲得済み人数・リスク分母ではない。既存HER-SYS/大阪府/第5・6波の接種歴別陽性・重症・死亡は年齢、観測期間、死亡追跡、接種歴不明等が異なる別公表集計であり全国週次への無根拠な横結合は禁止。E06/E08は52消防本部部分集計を全国患者・全国死亡の母集団へ無調整で揃えられない。E07/E08は重症化、医療逼迫、死亡報告日間の適切なラグと交絡調整が必要。
形式上のL3候補H01 8/8（84全体25/84の既存判定を維持）は利用可能な列があることの履歴分類に過ぎない。独立に成立した正式仮説0/8と同義ではなく、正式な充足・方法適格性は未確定で昇格0。QA採用・109項目・他仮説・M01–M09実行・分析許可を変更しない。

方法論v1.2の事前適格性監査：M01は定義・母集団を限定した記述候補、M02は2017–2019等の比較可能基準期が現パネルにないため保留。M03/M04は時系列の自己相関・非独立・公表元照合を前提として初めて探索候補。M05は先行して方向・ラグ幅・週境界を定める必要。M06/M07は先行流行、接種、年齢、変異株、報告方式、媒介の切分けが必要。M08は政策比較群・介入前推移・並行トレンド未確認で保留。M09はE01/E02の県週で地域・時点FEを検討できる可能性があるのみで、県間政策変動・曝露境界・ラグ・クラスタ推論を監査することが条件。全国週次E03–E08は地域FEを実行できず、時点FEと全国共通曝露の完全共線性にも注意。いずれも今段階で正式実行可とは認定せず、統計分析を開始していない。

既存管理チェックポイント management/ETHICS_PROGRESS_CHECKPOINT_20261217.json に stage330_h01_formal_edge_readiness を追加し、8関係の各候補観測数・変数・ブロッカー・M01–M09適格性メモ・ソースSHA・日本時間を記録した。コミット0fe13a4de7367081a3b825a4d5eee30ea7237ff4、読み戻しblob 70492b8616239752153659f72a9ec082698a81ce、8関係、本文全文一致。新規台帳0、データCSV数値変更0。

次段階：H01-E01/E02を最優先し、47県週の政策適用上下限の47不一致・直接予防行動と住宅滞在代理の意味差・陽性報告測定制度と検査元別の686欠測・時点反応のラグを監査し、可能なものだけ同粒度に改善する。E03–E08は重症化ストックと発生、接種免疫化の時間差、全国52消防本部母集団差を明示したまま補完。H08独立ターンへ移行しない。


## 第331段階：H01-E01/E02県週時間差結合と検査欠測の局在監査
記録日時JST：2026-12-19T15:05:56.907+09:00
研究入口RESEARCH_INDEX.md、実行順（H01→H08→H02→H09→H04前→H05前→H06→H04/H05後→H07→H03→H10）、仮説正本H01-E01/E02、第330段階チェックポイント、既存GitHub HEADを読み戻して着手。今回はH01の政策→予防行動・予防行動→感染規模に限定し、他仮説の独立研究・Kusama LCA追加文献収集なし、正式統計分析なし。

【実データ修正：新規台帳なし】
data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv の5,828県週・20列に次の8列を追加し28列化（元20列・全行順序・値は完全保持、増減0行）。
next_1week_residential_week_mean（同県の翌週住宅滞在変化率）、next_1week_positive_reports_per_100k（同県の翌週新規陽性報告率）、next_2week_positive_reports_per_100k（同県の翌々週新規陽性報告率）、prior_1week_residential_week_mean（同県の前週住宅滞在変化率）、next_1week_test_source_available_flag、next_2week_test_source_available_flag、current_test_source_available_flag、emergency_lower_upper_disagreement_flag。週開始日の7日/14日移動と県コード完全一致のみで結合し、2022-09-26報告方式変更を越える翌週値は空欄。該当観測が存在しないときはフラグも空欄、実在観測の全出典検査件数が欠測または非負有限でないときだけ0、利用可能な非負有限検査件数が1出典以上あれば1。異なる検査定義の数値を合算せず、出典系列も元列に保存。検査件数の有無は検査率の定義一致を意味しない。
新規列の非空セル件数（順に）5781/5781/5734/5781/5781/5734/5828/5828。未来範囲外空欄47または94県週。元5,828行×20列の全フィールド改変0。原本県週パネル data/analysis_ready/H01_POLICY_MOBILITY_CASES_PREF_WEEK_LAG_SEASON_CANDIDATE_20261219.csv blob 87dfc19f0e5d4943996ddb10d1107a1fce53e7a0 と前後週23,077セルを再照合し一致、差分0。実際の増設CSVの検査4列から3フラグ計17,484セルを再計算し全件一致。GitHub更新commit a118948e3e13d30f718d7bdd572e7140f424bda4、読み戻しblob f876ca863e33137d7f96146ba9d92ffd224f786c、全文一致PASS。

【政策上限・下限の定義確定範囲】47県週すべて終了境界の日数1日差。2020-05-11週39県、05-18週3県、05-25週5県に限定。既存 data/policy/verified/policy_intervals.csv blob cb070fc3f37f8b1988c8e0101f7cf89b80174cb7 に2020年緊急事態宣言のend_semantics=release_decision_boundary（解除決定日境界）と明記。上限を自動採用・下限を自動採用せず、47件はsensitivity対象のまま。期間境界の原典から一意に決定したものではない。

【検査データ欠測の局在】5828県週のうち4検査出典のいずれか非負有限データあり5142、全系列なし686。うち684は2022-05-02から2022-09-19に断続的にある19週×36県で、同期間の11都道府県に限定された選択的ADBデータ等の補完範囲と整合。残り2件は2020-08-10週の県コード29および2020-08-31週の県コード47。出典別非負有効行数は東洋経済1733、厚労省PCR235、ADB 4089、選択県ADB220（重複するため合算して「観測県週」とはしない）。2022年前半の未充足は無作為欠測とは扱わない。未収録の県を検査数0と解釈しない。検査のない686件でも陽性報告データは別に収録されるが、検査条件を加えた適格サブサンプルには含めない。

【時間差を付けた有限共同観測数（解析ではなく表構造監査）】
E01 政策t→住宅滞在t+1 は5781、政策上限下限一致5734、かつ先行4週陽性報告率あり5593。
E02 住宅滞在t→陽性報告t+1 は5781、t+2は5734。転帰週に検査出典値ありの候補はt+1で5095、t+2で5048。さらにt時点で先行4週陽性報告率がある候補は4907/4860。
3ノードの政策t→住宅滞在t+1→陽性報告t+2、転帰週に検査出典あり=5048、政策境界一致・事前4週陽性報告率を併せて条件付けると4860。うち政策t適用あり315、適用なし4545、118週で観測、両群混在35週。比較群共存だけでM08平行トレンド・外生性・事前指定のラグが証明されたわけではない。予防行動は住宅滞在の代理に過ぎず、直接マスク/手洗い/接触頻度データは同じ47県週の同一観測単位で結合していない。政策選択と自発行動の逆因果、世代構成、検査選択、報告日遅延、季節性・自治体間の相関を補正済と扱わない。

【方法論v1.2および進捗】M01限定記述候補、M02比較可能な2017–2019基準年なし、M03/M04相関は候補でパネル依存処理未確定、M05方向別ラグ幅・感染から届出までの遅延を要事前決定、M06/M07交絡集合・政策逆因果未確定、M08処置群割付と平行トレンド未確認、M09県＋週固定効果・クラスタ頑健標準誤差・地域内処置変動の実測設計未確定。数値の関係を検定しない。政策前の流行が政策へ、政策・自発行動が流行へ作用する双方向時点構造を遵守。

管理正本 management/ETHICS_PROGRESS_CHECKPOINT_20261217.json に stage331_h01_e01_e02_lag_testing_design を保存（commit 263636b17885e09ea820cc5c296f46d89c3231b3、blob 8ad78540813786ace7786573dff52471f1baf86c、全文読み戻しPASS）。H01-E01/E02はL3候補のまま、正式84関係・M01–M09適用許可・QA採用昇格0。新規台帳0件、原稿作成0件。次は同一県週の直接予防行動候補の実在確認と研究の必要要件に絞った欠測補完候補の確定。検査686件のうち選択的欠測684件について、原典定義・粒度が合致する既存原本が見つかった場合だけ実数値補完し、見つからない場合は欠測を維持する。他仮説H08以降には移行しない。


## 第332段階：H01-E01/E02既存ADB検査系列による576県週の候補補完
記録日時JST：2026-12-19T15:09:12.545+09:00
対象：H01-E01政策→予防行動、H01-E02予防行動→感染規模のみ。研究入口RESEARCH_INDEX.md、仮説正本、段階331チェックポイント・引継ぎとGitHubの最新HEADを確認。他仮説独立作業・統計分析なし。直接予防行動同一県週系列と検査欠測686県週を既存リポジトリのCSVから点検。

【既存原典候補の再利用】data/analysis_ready/H01_ADB_TEST_CONSTRUCTION_PREF_WEEK_CANDIDATE_20261219.csv（Blob 33cc4960bf73c6d96f59188b6d4cd5dd1d1a7876）は2022-04-18〜2022-08-22の19週×47都道府県=893県週の公表検査件数候補を1,504行収録。S/Tなど複数公表資料を持つ611キーについて同一県週の件数は全て一致、数値衝突0（同値は原典独立照合・同一定義を証明しない）。既存4出典の検査データと照合し、未収録に該当する576県週、既存のいずれかの件数と数字上同値270県週、異値47県週と分類。異値47件は2022-08-15開始週で、既存厚労省PCR系列とADB構成系列に差があるため別系列として保存し、上書き・合計・差分による定義統一を禁止。原典PDFの全面独立照合・S/T指標の意味上の同一性は今回実施できておらず、候補はNOT_AUTHORIZED_CONSTRUCTION_UNVERIFIED_SOURCE_DEFINITIONのまま。

【更新ファイルとQA】data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv を既存5,828行・28列から5,828行・38列へ10列追記。元28列と全行順は完全保持。追加した候補検査件数、掲載列S/T、原典PDF URL、原本SHA256、発表日、既存系列との同値/不一致/欠測補完区分、未許可品質状態、現週・翌週・翌々週の「旧4出典＋ADB構成系列」利用可否は明示的に別管理。元の4出典列・旧テスト可用フラグを変更せず、新規可用フラグは「検査件数が0ではない」を意味しない。GitHub commit e2e34d65da4146c57d62307682d7b2c1e9c5759c、更新Blob f493394d0fc7f66c167e273400517541ee09208b、保存後全バイト読み戻し一致PASS。情報源の原著PDF画像を今回直接監査したと誤記しない。

【欠測の縮減】旧4出典のいずれかに非負有限検査値あり5,142/5,828、欠測686。ADB構成数値も別列で許す「候補利用可否」は5,718/5,828へ576件増、残110件。残内訳は2020-08-10県29、2020-08-31県47が各1件、2022-08-29・09-12・09-19各36県週=108件。この改善は新規実測の取得ではなく、既に保存していた数値の県週キーによる再利用。候補データの原典・定義・地域粒度の最終採用QAは別途必要。
既存因果順にした政策(t)→住宅滞在(t+1)→陽性報告(t+2)、先行4週陽性報告率、政策上下限一致、転帰週検査出典ありという共通数値の候補サンプルは旧4出典4,860県週→候補系列含む5,436県週（+576）。うち政策曝露あり315、曝露なし5,121、全118週、同週に両群がある週35週。増加576県週は政策曝露なしの行であり、M08の処置群・対照群重なりや平行トレンドを改善したものではない。統計的関連・係数・有意差・因果効果は計算していない。選択的欠測と系列不一致があり、検査系列を一つの共通数値としてモデルへ強制投入することは禁止。

【直接予防行動】既存 data/analysis_ready/H01_H08_JACSIS_BEHAVIOR_ENDPOINTS_20261218.csv（2020/23の全国調査8行）、H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv（公表値2,251行・都道府県列なし）、H08_NORMS_PREVENTIVE_BEHAVIOR_PUBLISHED_20261218.csv（6行）、P01_6_P02_1_JOIN_CANDIDATE_20261215.csv（都道府県日次stayhome代理）を点検した範囲では、47県×同一週の直接マスク着用率・手洗い実施率・直接接触頻度は同時観測できない。これは限定した既存ファイルで未特定という意味であり、全リポジトリ・全公表資料の不存在を断言しない。住宅滞在変化率は外出系の代理でありマスク・手洗いにすり替えない。発表調査と県週疫学パネルを母集団一致なしに合体させない。

【管理記録・研究順序】management/ETHICS_PROGRESS_CHECKPOINT_20261217.json に stage332_h01_e01_e02_existing_testing_recovery を追加、commit 8590fabcca18a38aac4824733a5bb75ff9611806、読み戻しBlob b37eb010c0aa23198c0fb4c29fa0407971168c92、全文一致。正式H01-E01/E02・正式84関係の昇格0、方法論M01–M09実行許可なし、L3候補・QA採用・研究最上位計画の変更なし。新規台帳0。H08以降独立研究へ進まずH01継続。
次工程は既存ADB候補のS/T・公表系列の原典定義と7日区間の第三者照合を優先し、47件の検査定義差を明示したまま正式適用可否を確認する。残110県週は既存原典・追加原典で正確に取得できる場合のみ補完。H01-E01/E02で直接予防行動の同一県週データを優先探索し、見つからない場合は代理指標利用の限界を明示する。


## 第333段階：H01-E01/E02のADB検査定義確定と公表数値9セル再照合
記録日時JST：2026-12-19T15:12:49.580+09:00
RESEARCH_INDEX.md、最上位H01→H08実行順、第332段階チェックポイント、既存対象CSV全5,828県週を再取得して検証。研究対象はH01-E01/E02の検査系列定義・出典との対応、残り110県週の所在に限定。H08以降の独立分析・M01〜M09の正式分析を行っていない。

【公式一次資料の検査数定義：証拠と留保】
厚労省2022年9月7日第98回ADB「資料2-1」https://www.mhlw.go.jp/content/10900000/000987053.pdf#page=50 の都道府県別週別「検査実施件数」をウェブPDFテキストとして照合。原注によれば、退院時検査などを含む検査件数で、2022年3月28日以降に従来のPCR検査実施件数に「抗原検査実施（検体採取）人数」を加えた系列。なお2022年10月5日第101回資料 https://www.mhlw.go.jp/content/10900000/000997744.pdf#page=6 は「2022年3月21日以降」と記し、3月21日/3月28日の転換日の公表資料間の表記差は今回未解消（いずれも第332段階の抽出対象である5月以降にはPCR+抗原が適用される）。公表注記は「陽性者数/検査件数」をいわゆる陽性率と区別し、分子は新規陽性者の発表日、分母は退院時検査等も含む検査総数。検査報告遅延のため100%を超える場合もあり、陽性率という名称や感染発生者/検査件数という精密な比には変換しない。検査対象・施設の報告範囲が限定され、資料掲載後の数値更新もあり得る。『source_column=S/T』は既存抽出時の列位置ラベルでPCR/抗原の種類を表すのではない。

【原典テキスト再照合】第98回PDFの都道府県×週の公表表から2022年5月2日開始週の青森県3,944・岩手県6,021・宮城県12,792、8月15日開始週の北海道75,851・青森県13,078・岩手県17,989、8月22日開始週の北海道70,838・青森県11,696・岩手県16,767を抽出。合計9セルが既存 data/analysis_ready/H01_ADB_TEST_CONSTRUCTION_PREF_WEEK_CANDIDATE_20261219.csv の値および政策×移動×検査結合CSVの値と9/9で一致。検証資料は候補CSVが示す個別掲載回ではなく、後日の厚労省第98回PDFの同表に再掲された値であり、全893セルを各当時の掲載PDFで独立照合したものではない。ウェブでPDFのスクリーンショット取得を試みたがツールエラーとなり、公式PDFのパース済テキストと注記による検証に限った。値を画像で全数検査済と誤記しない。

【47件の既存PCR系列との不一致】2022-08-15週の47県で、既存厚労省PCR検査系列とADBのPCR+抗原検査を含む系列の数値が不一致。例：北海道ADB 75,851 対既存MHLW PCR 55,565。PCR単独とPCR+抗原の収録範囲差は不一致の合理的説明候補だが、後日改訂・収集時点差などの寄与も未確定。値を統合・差し引き・片方に置換しない。第332段階の同値270県週についても同値は同一定義を保証しない。検査分母の混合・全県一律の検査数補正を禁止。

【CSVの原本保持・QA状態】data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv の5,828行38列を維持し、追加ADB候補のある893県週に限りadb_constructed_data_statusを更新。公表後日のPDFで9セル照合済みは NOT_AUTHORIZED_ADB_METHOD_DEFINED_LATER_PDF_SPOTCHECK_PASS、残り884県週は NOT_AUTHORIZED_ADB_METHOD_DEFINED_VALUE_QA_PENDING。全893県週で元のNOT_AUTHORIZED_CONSTRUCTION_UNVERIFIED_SOURCE_DEFINITIONから変更。その他の全列・5,828県週の並び・値は完全一致。新しい数値0、行0、列0。GitHub保存commit 0624e19484cee52c69bb8f19ae9075ef042dc4a7、読み戻しblob 1cb7b1e337e05ea3944161b74ff352ea948b42c8、全文照合PASS。全数値の原典照合を実施していないため正式QA採用に昇格したものではない。

【残り110県週の補完可能性】2020-08-10奈良県（コード29）1、2020-08-31沖縄県（47）1、2022-08-29・2022-09-12・2022-09-19の36県週ずつ計108で構成。第99回（9/14）・第100回（9/21）・第101回（10/5）ADBの資料2-1が厚労省 https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000121431_00348.html と https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000121431_00395.html に掲載されていることを特定。第101回「資料1」https://www.mhlw.go.jp/content/10900000/000997744.pdf#page=6 は2022-09-05〜09-25の週別検査数があるが掲載は全国+選択11地域に限られ、既存不足36地域の全数値を埋めることができない。第99・100回資料2-1のPDF全文値取得・47県表の画像検査は今回未達のため新しい県週数値は追加せず、欠測110を維持。未取得を0とせず他地域値から推測しない。

【方法論と順序】予防行動の直接マスク・手洗い・接触測定に該当する同一県週の個票/集計を見つけたわけではなく住宅滞在代理のまま。H01-E01/E02の正式8関係のうち2関係はL3数値結合候補のままで、M01～M09の正式統計分析、検定、採用昇格、84関係状態変更を実行せず、H08ターンに移行しない。既存の主研究実行計画・変数管理CSV・原109項目は変更せず、新規台帳ゼロ。

管理更新：management/ETHICS_PROGRESS_CHECKPOINT_20261217.json の stage333_h01_adb_definition_and_sample_verification に、日本時間、全証拠URL、9セル、47差、変更対象893件、残110県週、未許可状態、分析規制を記録。コミットd12e70a8a9749f6c03f178564d6b9fea638c4252、読み戻しblob 54cc1e7a97ae6ec92cfd16befd098bd0e9a054eb、全文一致PASS。
次段階：H01-E01/E02のまま、第99/100/101回ADB資料2-1の47県×3週の公表表を画像・日付・単位付きで照合できる場合のみ残108県週を順次補完し、2020年2県週は別途原典確認。ADB候補893セルの全数値の異時点PDF比較と再掲更新差を監査する。研究の次の主要課題は直接予防行動の県週測定値の確保であり、検査の単純埋めだけで立証完了とはしない。


## 第334段階：H01-E01/E02残110県週の原典再確認と2020年2県週のPCR値補完
記録日時JST：2026-12-19T15:19:29.527+09:00
実行順H01→H08を厳守し、RESEARCH_INDEX.md・研究方法論v1.2・第333段階の進捗/引継ぎ/分析候補正本をGitHub最新HEADから取得。H01-E01/E02の検査数補完のみ実施。正式84関係・L3昇格・M01〜M09本分析は未許可のまま。

【2022年残108県週の原典調査】厚労省アドバイザリーボード第99回（2022-09-14）資料2-1 https://www.mhlw.go.jp/content/10900000/000990086.pdf および第100回（2022-09-21）資料2-1 https://www.mhlw.go.jp/content/10900000/000992297.pdf は検索・本文取得できたが、使用できるPDFパーステキストに必要な47県の週別検査数表の値が確認できず、PDFスクリーンショット取得もツール内部エラーで失敗。第101回資料の11地域選択的データでは残36県/週を補えない。2022-08-29、2022-09-12、2022-09-19の各36県（108県週）は原本に裏付けられた数値が確定できず、欠測を維持しゼロ/推測/全国按分を行わない。

【2020年2県週の出典確認・追加】厚労省2022-06-23のADB公表資料 https://www.mhlw.go.jp/content/10900000/000955784.pdf#page=47 に掲載された2020年の都道府県別週次「検査実施件数・陽性者数/検査件数」表（見出し8月3日〜12月6日）を原典PDFパース済表として確認。奈良県(コード29)2020-08-10〜08-16はPCR検査数1,404、沖縄県(コード47)2020-08-31〜09-06は3,513。PDFテキスト原表行にそれぞれ「奈良県 1651 1404 1338 1001 1276 796」「沖縄県 6293 4768 3915 2632 3513 3254」があり、週見出し位置と一致。原値は2020年の集計を2022年に後日掲載したもので、2022年のPCR+抗原検査数に換算・合算しない。PDF画像（screen）の取得はエラーとなり、画像上の目視照合は未実施、NOT_AUTHORIZED保持。従来同一セルの東洋経済累積差分が奈良−4,195、沖縄−480（異常値）と確認、既存列の負値・出典をそのまま保存、今回MHLWのPCR値は別系列として記録。

対象 data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv 5,828行×38列の末尾に7列追加し5,828行×45列に拡張。追記列：
mhlw_retrospective_2020_pcr_test_events、mhlw_retrospective_2020_source_url、mhlw_retrospective_2020_publication_date、mhlw_retrospective_2020_data_status、current_any_test_including_retro_flag、next_1week_any_test_including_retro_flag、next_2week_any_test_including_retro_flag。
原38列は全5,828行完全一致、過去のADB候補とPCR系列は一切上書き・混合せず。2019等へ補間・補外せず、同じ県の現週/翌1週/翌2週が存在する場合のみ新系列を含む「出典有無」を再計算、報告方式変更日の先は空欄を維持。新しい検査数2セル、全県週の新フラグ5,828/5,781/5,734セル。GitHubデータコミット78e33ce4267643211cfaaf3fa6becfc837fdaa2a、Blob462b8f331817b9999e4f7fb1c9ffe4f11dbe4479、全文保存後読み戻しPASS。元東洋経済の負値2件保持も確認。

変更前の4出典+ADB構成系列での可用件数5,718/5,828→2020年MHLW遡及2件を含めた可用件数5,720/5,828。未収録110→108県週、残り全件2022年8月29日・9月12日・9月19日各36県。元4出典系列のフラグは変更しない。E01/E02の政策(t)→住宅滞在(t+1)→陽性報告(t+2)の既存調整条件付き数値共同観測候補5,436→5,438県週（+2）。増えた曝露時点は2020-07-27奈良(29)、2020-08-17沖縄(47)の2件でどちらも政策適用下限0。共同観測の増加は新たな因果効果・検定の成立を保証しない。

進捗管理正本 management/ETHICS_PROGRESS_CHECKPOINT_20261217.json に stage334_h01_test_recovery を追加し、現存データのSHA、2実数値と原典、残108、検証制約、法令・制度の区別、分析不許可を記録。コミット114f007ad72c95593272d07ca7d52b6d3f8070a0、読み戻しBlob fdc83e400811839eae551dd8c483a15310bfd4f7、全文一致。新規管理台帳0、正式84関係昇格0、M01〜M09実行0、H08独立ターンへの移行0。
次の優先作業は、H01の直接予防行動を都道府県週次で測定した原典が存在するか調査し、ない場合は住宅滞在の代理性と測定誤差を明示して、残108県週は47県の原典検査件数が正確に取れるPDFまたは公開データだけで補完。第99/100回PDFについて表が見えない限り、元データを捏造しない。


## 第335段階：H01-E01/E02の直接予防行動原典調査と東京都2波4公表値の保存
記録日時JST：2026-12-19T18:54:25.529+09:00
研究正本：RESEARCH_INDEX.md、H01正式8関係正本、最上位方法論v1.2、既存進捗・第334段階引継ぎ・最新HEADを読んだ。研究実行順はH01→H08→H02→H09→H04支援前→H05支援前→H06→H04/H05支援後→H07→H03→H10。H01のE01（政策→予防行動）・E02（予防行動→感染）に必須の「直接予防行動」について、これまでの公表値の蓄積を全国47県週の直接測定があるという誤認にしないよう、原典・対象・期間・概念を具体的に審査した。第三者監査のmanagement/HANDOFF.md（2026-12-19 16:51 JST）では以下東京都iCDC原著2PDFの実バイトSHA-256・対象人数・原著記載項目が検証済み。今回独立PDFバイト検査は再実施せず監査済記録を再利用。

【東京iCDC 2回の独立直接観測値を既存CSVに収録】
2021年東京都感染症対策調査 https://www.hokeniryo.metro.tokyo.lg.jp/documents/d/hokeniryo/20210415_05-1#page=3：東京都居住20–79歳のウェブ割当標本10,000、調査期間2021-02-26～03-03、自己申告「いつも気をつけている」項目の「なるべくマスク着用」81.1%、「こまめな手洗い又は消毒液の使用」66.6%。既存監査PDF SHA256=94ffc695f73f85226574abc114933187e0744757ed33e7d653c50bf5fa2931d1。
2022年同調査 https://www.hokeniryo.metro.tokyo.lg.jp/documents/d/hokeniryo/20220421_11#page=4：東京都居住20–79歳ウェブ割当標本10,000、2022-03-15～03-25、「なるべくマスク着用」86.7%、「手洗い又は消毒液」67.8%。監査PDF SHA256=c3299aae63219ddcb6ff54501d9e9f6b2aff17ddaa18d4cceb977c3f100111f8。

新たに data/analysis_ready/H01_DIRECT_PREVENTIVE_BEHAVIOR_PUBLISHED_20261219.csv にsource=Tokyo_iCDC、period=実際の日付範囲、behavior=tokyo_age20to79_selfreported_mask_wearing 又は tokyo_age20to79_selfreported_handwash_OR_disinfect、measure=always_careful_percent、sample_n=10000、原典URL、記録日時JST、analysis_status=NOT_AUTHORIZED_TOKYO_SURVEY_MULTIDAY_NONWEEKLY_NO_DIRECT_PREFECTURE_WEEK_MATCHで4公表値を収録。元2,251行→2,255行、既存2,251行一切変更せず、4新キー一意。データコミット4145652e47285f013923220b1f90e900d9d1b875、Blob 3b276ccc9f36af3be869fffb53c689cbac6ce230、全文読み戻し一致PASS。2021/22の1万人×各2行は同一調査波の共通人数であり2行分を2万人と合算しない。2回の独立横断標本を同一人の追跡データと解釈しない。手洗い「又は」消毒の複合率を手洗い単独率に変換しない。自己申告意識/心がけと実際の継続マスク着用頻度を区別。

【県週の正しい意味の検査】2021調査期間は2021-02-22週と2021-03-01週、2022は2022-03-14週と03-21週にまたがる。2022年は東京都の重点措置最終日3/21を期間内に含み、同じ政策曝露の1週として集計不可。Tokyo限定2回×2項目の直接標本を47県×124週5,828県週のM05/M09用直接値として反復貼付・週毎への補間・政策日の代表値割当てはしない。全国パネルの住宅滞在率は接触・外出系の移動代理で、マスク/手洗いの直接測定とは異なる。4つの直接公表率はH01-E01/E02の測定妥当性の補助資料（対象/期間が限定）として保存し、正式関係の立証数値には含めない。

【その他の直接原典候補の実在確認・条件付き見送り】
LINE/厚労省「新型コロナ対策のための全国調査」公式 https://guide.line.me/ja/coronavirus-survey.html および厚労省 https://www.mhlw.go.jp/stf/newpage_10695.html とLINE詳細 https://research-platform.line.me/archives/35785304.html を確認。第1～5回の時点は2020-03-31～04-01、04-05～06、04-12～13、05-01～02、08-12～13。第1～4回は現行県週パネルの開始2020-05-11以前、第5回は期間内にあるが2日間だけ（全国LINE登録者15,393,822有効回答、非回答選択バイアス・速報値の未補正に注意）。質問に居住県があることだけで、全国47県の予防行動設問別の確定・週別公表数値が取得できたとみなさない。今回参照したLINE公式詳細の本文は設問4の回答がグラフ画像で、47県×行動別の実数表と原票を確認できず、件数・率を県週CSVへ転記しない。2020年の全国値「手洗いうがい又は消毒」85.6%、「近距離会話回避」32.8%は厚労省初回全国結果であり、県別・週別の直接測定には置換できない（他行動と混同禁止）。

Nakamuraら（2025） PLOS Global Public Health https://journals.plos.org/globalpublichealth/article?id=10.1371/journal.pgph.0004600 は大阪府・福岡県で2021～2023年に実施した10回の接触調査（各回1500人以上）。著者が公表している再現用GitHub正本 https://github.com/tomokanakamura/jp_contactsurvey のREADME・CSV/RDSツリー・Fig3/4のコードをGitHubコネクタで直接確認。RDSに調査時点×年齢群の頻度/接触時間の処理済みデータ、2023-02の回帰用処理済みRDS、原著図表再現Rコードが存在。Fig3/4はsurvey_timept×age.catで年齢別の大阪＋福岡をまとめた図示集計、各県の全年月週別行動普及率を直接与えず、元の個票全件はプライバシー制約により非公開。2県10調査波だけの補助出典であり47県週への全国化・補間・政策前後の因果推論を禁止。原著で公開データと記載されるのは主図再現の処理済みデータと一部回帰用変数で、個票全体は依頼制。

【現在のH01-E01/E02の結論・方法適格性】現在の県週パネル5,828行（2020-05-11～2022-09-19、47都道府県）に対応する直接のマスク・手洗い・接触頻度を47県×週単位で観測した実測数値を、今回確認した既存データと公表原典からは確定できなかった。「存在しない」の断定ではなく、「使用した資料の範囲では存在を確認できない」。住宅滞在率代理だけでH01-E01/E02の予防行動全般の政策効果を立証したと扱わない。第334段階の検査候補5,720/5,828、残108県週は今回数値変更せず。正式84関係の採用昇格ゼロ、M01–M09統計実施0、分析許可なし、H08独立ターンに移動せず、新規台帳0。

進捗管理正本 management/ETHICS_PROGRESS_CHECKPOINT_20261217.json に stage335_h01_direct_behavior_prefecture_survey_evidence として東京原著日付・標本・4値・出典・全候補の県週適合性・禁止事項・原本SHA・日本時間を保存。コミット4f06ad0b978f143c14f965a495c6a9787e847435、読み戻しBlob 9316ba24135dadf389678b4bf22ebcb3551e170f、全文一致PASS。

次段階はH01-E01/E02で、優先順：LINE第5回の都道府県別設問4に数値表が存在するかを原典画像または公式公開統計で確認（速報の非補正とサンプル重み留意）、Nakamura再現RDSの実際のprefecture・survey_timept列・県別集計が公表済みかを確認して地域・期間の測定適格性を判断。両者が直接47県週に結合できなければ住宅滞在という代理のみの限界を明記したまま、H01のE03以降の主要生命倫理アウトカム結合・交絡セットの不足に進め、H08の独立分析はしない。不要な補助文献を大量収集してH01の順序から逸れない。


## 第336段階：H01-E01/E02の大阪・福岡接触調査公開RDSの地域・時間粒度独立検査
記録日時JST：2026-12-19T18:58:17.754+09:00
対象：RESEARCH_INDEX.mdおよび仮説正本のH01-E01「政策→予防行動」とH01-E02「予防行動→感染規模」。管理チェックポイント第335段階の残題であるNakamuraら公開RDSに府県別・週次の直接予防行動が収録されるかを、著者公開の元バイトから検証した。H08独立研究・正式M01～M09統計推定は実施しない。

【出典と独立バイト検証】Nakamura et al. 2025 PLOS Global Public Health, DOI 10.1371/journal.pgph.0004600、原著 https://journals.plos.org/globalpublichealth/article?id=10.1371/journal.pgph.0004600 。2021年2月～2023年2月の大阪府・福岡県で計10回、各回1513～1721人の接触回数・接触時間を調査した横断研究。著者公開データ https://github.com/tomokanakamura/jp_contactsurvey のREADME、Figure3/4およびFigure2/Table3のRスクリプトを読み、公開RDS3本の元ファイルをGitHub fetch_file encoding=base64 で取得。取得バイトをメモリ上でbase64復号、GZIP/DEFLATE（Huffman展開）してR保存形式中のフィールド名文字列を走査。Rデータフレームを完全にシリアライズ復元し統計実行したわけではないため、構造と名前の監査の範囲を越えて主張しない。

1. RDS/Frequency_Contacts_byAge_Weekday_Weekend_2021-2023.RDS。Git blob ae16a956b59ededddd7d42f79393ca2b121efc81、圧縮77844バイト→解凍770922バイト。survey_timept、age.cat、grandtotal_contacts_wkday、grandtotal_contacts_wkend を確認。prefecture、Osaka、Fukuoka、mask、handwashing名は検出されない。Figure3の著者Rコードもsurvey_timept×age.catで集計し、府県別列を使用しない。従って府県週別の直接系列としてこの公開ファイルは採用できない。
2. RDS/Duration_Contacts_byAge_Weekday_Weekend_2021-2023.RDS。Git blob 236220483a206b21f47a49af4defaa2beecab2ce、圧縮98556→解凍770910バイト。survey_timept、age.cat、totalduration_wkday、totalduration_wkend を確認。prefecture・都府県名・mask・handwashingフィールドは検出されない。Figure4も年齢区分×調査波の接触時間を集計し、府県別・週次の直接観測ではない。
3. RDS/Feb2023_Contacts_Multivariable_Regression.RDS。Git blob 8cd2f69b15747de12315cd09978b540d16469500、圧縮19264→解凍354855バイト。prefecture、survey_timept、age.cat、mask.cat、handwashing_cat、workplace_locationの変数名を確認し、Figure2/Table3の著者Rコードでも説明変数として使われる。しかし調査時点は2023年2月単波であり、H01県週パネルの2020-05-11～2022-09-19の対象期間と重ならない。2023年の観測値を2021～22年に遡及させない。

【実際の適合性の結論】公開の10波頻度・時間データは対象府県キーを持たず、県別カラムのある回帰用標本は2023年2月のみで研究期間外。上記公開3本の範囲では47県×124週の同一県週に直接測定したマスク/手洗い/接触頻度を取得できない。東京都iCDCの2調査4公表値は複数週・1県のみとして前段階の2255行CSVに保留し、LINE第5回の47県別具体的な数値も未特定。全世界の非公開資料・著者原票の不存在は証明していない。Google住宅滞在変化率は予防行動全般の直接測定でなく外出・移動系の代理という未解決の測定差を保持する。E01/E02の5,828県週数値はL3代理候補で、正式関係昇格0。残108県週の検査欠測値も変更なし。新規CSV行0、台帳0、分析許可変更0、正式M01–M09実施0、H08への独立移行0。

【記録と引継ぎ】management/ETHICS_PROGRESS_CHECKPOINT_20261217.jsonにstage336_h01_nakamura_rds_publication_granularityを追加し、公表元のURL、3本のblob、解凍バイト長、構造判定、県週に対応しない理由、調査対象制限、JST日時を記録。commit 2805627d32ea3cbba3a460437f100860764b529d、読み戻し blob acadccdcec1dd960c80022109ca1f33258b53e5a、完全一致PASS。
次段階：H01内で正式関係の順序に沿い、H01-E03「感染規模→重症化」の変数定義・共同観測・発生とストックの違い・時間差・交絡を確認。新たな直接予防行動の原典が現れた場合にのみE01/E02へ戻り、不確かな県週外挿や同一でない定義の混合は行わない。

## 第337段階：提示資料とYouGov日本原本の取得
{
  "recorded_jst": "2026-12-19T19:13:17.347+09:00",
  "stage": 337,
  "scope": "H01 E01/E02 supplementary evidence; no formal analysis",
  "mhlw": {
    "url": "https://www.mhlw.go.jp/content/10900000/000948582.pdf#page=2",
    "values": [
      16.3,
      12.8,
      8.1,
      5.9
    ],
    "order": "2011 weekday/weekend; 2021-02 to 2022-03 weekday/weekend",
    "rows_added": 4,
    "total_rows": 2259,
    "commit": "afd11801090c2f0eed4cc62a21e5932eef30136e",
    "readback": "PASS",
    "limitations": "Different contact definitions; overlapping Nakamura survey, not independent; pooled Osaka/Fukuoka"
  },
  "nrc": {
    "url": "https://www.nrc.co.jp/report/260610.html",
    "period": "2023-03 to 2026-05",
    "status": "outside current panel; not transcribed"
  },
  "yougov": {
    "url": "https://github.com/YouGov-Data/covid-19-tracker/blob/master/data/japan.zip",
    "blob": "fe49ae48a058b901ec41a12058a9c0aa7fe345dd",
    "zip_bytes": 2388110,
    "entry": "japan.csv",
    "uncompressed_bytes": 32821025,
    "status": "ZIP acquired and central directory checked; CSV not yet decoded; date range, geography, response codes, weights and missingness not yet independently verified",
    "license": "educational and academic research only"
  },
  "next": "Decode YouGov Japan CSV, inspect codebook and aggregate weighted survey-wave direct behavior, without forcing prefecture-week granularity. Preserve existing main panel. No formal M01–M09."
}

## 第338段階：YouGov日本CSV全行展開・地域構造検査
{
  "stage": 338,
  "recorded_jst": "2026-12-19T19:14:55.277+09:00",
  "source": "https://github.com/YouGov-Data/covid-19-tracker/blob/master/data/japan.zip",
  "blob": "fe49ae48a058b901ec41a12058a9c0aa7fe345dd",
  "uncompressed_bytes": 32821025,
  "crc32": "e60d9771",
  "crc_match": true,
  "rows": 25997,
  "columns": 422,
  "malformed_rows": 0,
  "unique_record_ids": 25997,
  "region_counts": {
    "Kanto": 8998,
    "Kansai": 4615,
    "Chubu": 4422,
    "Kyushu": 2806,
    "Tohoku": 1756,
    "Chugoku": 1528,
    "Hokkaido": 1134,
    "Shikoku": 738
  },
  "region_missing": 0,
  "weight_empty_or_NA": 0,
  "fields": [
    "endtime",
    "qweek",
    "region",
    "weight",
    "age",
    "gender",
    "i12_health_1",
    "i12_health_2",
    "i12_health_3",
    "i12_health_4",
    "i12_health_5",
    "i12_health_6",
    "i12_health_7",
    "i12_health_8",
    "i12_health_9"
  ],
  "response_counts": {
    "i12_health_1": {
      "Always": 21682,
      "Frequently": 1749,
      "Sometimes": 1444,
      "Rarely": 496,
      "Not at all": 626
    },
    "i12_health_2": {
      "Always": 16921,
      "Frequently": 4959,
      "Sometimes": 2435,
      "Rarely": 591,
      "Not at all": 589,
      "blank_space": 502
    },
    "i12_health_9": {
      "Always": 2592,
      "Frequently": 2740,
      "Sometimes": 4631,
      "Rarely": 3898,
      "Not at all": 2962,
      "blank_space": 9174
    }
  },
  "limitations": "Question definitions require official codebook verification; counts are unweighted QA only. Whitespace-only responses excluded from valid denominators. Exact date range, wave sample counts, positive finite weights and regional representativeness not yet checked. Eight regions cannot be assigned to 47 prefectures. Container DNS failed; independent JS DEFLATE and CRC32 succeeded. No formal analysis or new ledger.",
  "next": "Verify codebook mappings, qweek/endtime range, valid weight distribution, and create national/8-region survey-wave weighted direct behavior candidate aggregates with denominators and missing counts; no formal M01–M09."
}

## 第340段階：YouGov日本49調査回・全国8地方12予防行動の回答ウェイト集計
{
  "stage": 340,
  "recorded_jst": "2026-12-19T19:21:30.398+09:00",
  "source_url": "https://github.com/YouGov-Data/covid-19-tracker/blob/master/data/japan.zip",
  "source_blob_sha": "fe49ae48a058b901ec41a12058a9c0aa7fe345dd",
  "codebook_url": "https://github.com/YouGov-Data/covid-19-tracker/blob/master/codebook.xlsx",
  "codebook_blob_sha": "b391f3b36e83f4942e46a6d9f4c9870f6a645365",
  "output_path": "data/analysis_ready/H01_YOUGOV_JAPAN_REGION_WAVE_WEIGHTED_CANDIDATE_20261219.csv",
  "output_blob_sha": "e73dfd8d7bec9a74d8869164f98d887c10b71742",
  "output_commit": "3d1ad24bf8ce1b6514ded35fe8d57a020b993960",
  "readback": "PASS_EXACT",
  "source_crc32": "e60d9771",
  "source_crc32_pass": true,
  "respondents": 25997,
  "unique_ids": 25997,
  "source_columns": 422,
  "source_csv_malformed_rows": 0,
  "waves": 49,
  "date_min": "2020-04-02",
  "date_max": "2022-03-23",
  "groups": {
    "national": 1,
    "regional": 8,
    "geo_wave": 441
  },
  "behavior_variables": [
    "i12_health_1",
    "i12_health_2",
    "i12_health_3",
    "i12_health_4",
    "i12_health_5",
    "i12_health_6",
    "i12_health_7",
    "i12_health_8",
    "i12_health_12",
    "i12_health_13",
    "i12_health_14",
    "i12_health_15"
  ],
  "output_rows": 5292,
  "output_columns": 19,
  "regions": {
    "Kanto": 8998,
    "Kansai": 4615,
    "Chubu": 4422,
    "Kyushu": 2806,
    "Tohoku": 1756,
    "Chugoku": 1528,
    "Hokkaido": 1134,
    "Shikoku": 738
  },
  "survey_weight_min": 0.545684515,
  "survey_weight_max": 2.662510766,
  "survey_weight_missing": 0,
  "survey_weight_invalid_or_nonpositive": 0,
  "survey_weight_total": 25996.999999488125,
  "unknown_behavior_codes": 0,
  "missing_behavior_answer": {
    "i12_health_2": 502,
    "other_selected_11": 0
  },
  "low_sample_cells_suppressed_lt30": 1339,
  "calculation": "weighted percentage = 100*(sum respondent weights for Always or Always+Frequently)/(sum respondent weights of valid answers); blank for valid_n<30. Nonweighted percentages separately recorded.",
  "date_interpretation": "DD/MM/YYYY HH:mm from endtime; wave dates use minimum and maximum observed respondent dates; qweek is survey wave, NOT ISO epidemiological week",
  "status": "NOT_AUTHORIZED; survey-wave regional/national descriptive QA candidate; no formal methods applied",
  "limitations": [
    "47 prefectures cannot be recovered from 8 regions",
    "survey wave unequal intervals and no interpolation",
    "some groups n<30 suppressed",
    "survey self-reports, selection and representativeness caveats",
    "full codebook mappings for all 12 variables not independently extracted from XLSX; raw codes retained and adoption held",
    "no join to Google mobility or cases; wave end/start not reallocated to calendar weeks"
  ],
  "next": "Use source codebook XLSX to verify selected question labels and date coverage, check per-wave/region counts and source weights, then align survey windows to 8-region mobility periods without inventing unobserved weekly values; remain NOT_AUTHORIZED."
}

### 第340段階追補：YouGov公式コードブック12項目の直接照合
{
  "recorded_jst": "2026-12-19T19:22:57.631+09:00",
  "source_codebook_url": "https://github.com/YouGov-Data/covid-19-tracker/blob/master/codebook.xlsx",
  "source_codebook_blob": "b391f3b36e83f4942e46a6d9f4c9870f6a645365",
  "mapping_verified_all_12": true,
  "variable_definitions": {
    "i12_health_1": "Worn a face mask outside your home",
    "i12_health_2": "Washed hands with soap and water",
    "i12_health_3": "Used hand sanitiser",
    "i12_health_4": "Covered your nose and mouth when sneezing or coughing",
    "i12_health_5": "Avoided contact with people who have symptoms or may have been exposed",
    "i12_health_6": "Avoided going out in general",
    "i12_health_7": "Avoided going to hospital or other healthcare settings",
    "i12_health_8": "Avoided taking public transport",
    "i12_health_12": "Avoided small social gatherings (not more than 2 people)",
    "i12_health_13": "Avoided medium social gatherings (3 to 10 people)",
    "i12_health_14": "Avoided large social gatherings (more than 10 people)",
    "i12_health_15": "Avoided crowded areas"
  },
  "final_data_sha": "e454a4325bac3156c7f5b17cd006e7e5278e094c",
  "data_commit": "e05eb078a5a572a0b6babf4245ede770382eab5c",
  "data_readback": "PASS_EXACT",
  "status_updated_rows": 3953,
  "low_n_suppression_rows": 1339,
  "limitations_remaining": [
    "representativeness by wave or small 8-region cells",
    "qweek denotes survey wave and may span multiple calendar weeks",
    "no formal analysis or prefecture-week join permitted"
  ]
}

## 第341段階：YouGov実回答日×全国人流・政策・疫学の構造結合
{
  "stage": 341,
  "recorded_jst": "2026-12-19T19:27:52.623+09:00",
  "objective": "H01 E01/E02 YouGov 49 survey waves national observed response dates aligned to official-sourced Google mobility and existing national daily policy/epidemiology candidates; linkage QA only",
  "survey_source": "https://github.com/YouGov-Data/covid-19-tracker/blob/master/data/japan.zip",
  "survey_original_blob": "fe49ae48a058b901ec41a12058a9c0aa7fe345dd",
  "survey_aggregate_path": "data/analysis_ready/H01_YOUGOV_JAPAN_REGION_WAVE_WEIGHTED_CANDIDATE_20261219.csv",
  "survey_aggregate_blob": "e454a4325bac3156c7f5b17cd006e7e5278e094c",
  "google_source_paths": [
    "data/analysis_ready/SUP_P02_GOOGLE_MOBILITY_JP_2020.csv",
    "data/analysis_ready/SUP_P02_GOOGLE_MOBILITY_JP_2021.csv",
    "data/analysis_ready/SUP_P02_GOOGLE_MOBILITY_JP_2022.csv"
  ],
  "google_source_blobs": [
    "41b359e828d938e16838ee35b7d39ad84465d384",
    "8c846565bb5f348445a882a5f910a97dd8edbcfc",
    "7c2dc90057bc462e98efe68f873af822784d6dc1"
  ],
  "policy_epi_source_path": "data/analysis_ready/H01_GOOGLE_MOBILITY_POLICY_EPI_NATIONAL_DAY_CANDIDATE_20261218.csv",
  "policy_epi_source_blob": "9063ad635a7aefa6fc4a34ec1b5e3a5d3f381a59",
  "output_path": "data/analysis_ready/H01_YOUGOV_WAVE_NATIONAL_MOBILITY_EPI_CANDIDATE_20261219.csv",
  "output_blob": "96134f5fc750e51cd2e5d3a86dcb568dc58c0a94",
  "output_final_commit": "3a97106700eb2ade82e7f1aac7f3a590ef8dbc1d",
  "readback": "PASS_EXACT",
  "respondents": 25997,
  "waves": 49,
  "period": [
    "2020-04-02",
    "2022-03-23"
  ],
  "wave_region": "Japan national only; 8 survey regions remain unjoined",
  "measurement_indicators": 12,
  "output_rows": 588,
  "output_columns": 58,
  "respondent_observed_days_wave_summed": 232,
  "waves_with_internal_nonresponse_calendar_days": 25,
  "full_google_mobility_waves": 49,
  "full_policy_epi_waves": 47,
  "full_case_reporting_waves": 47,
  "policy_epi_no_coverage_waves": [
    1,
    2
  ],
  "wave49_handwash_valid_n": 0,
  "wave49_handwash_missing_n": 502,
  "national_survey_behavior_rows_with_policy_epi_and_valid_n_min30": 563,
  "method": "Date from YouGov endtime as DD/MM/YYYY; for each wave calculate actual days with responses; for each observed response day sum respondent survey weights; match daily Google mobility and daily policy/positive cases by exact date; compute daily external series means weighted by those day-level survey weights. Preserve independent prior inclusive-window metrics for QA; no interpolation.",
  "disambiguation": "qweek is survey-wave identifier, not Monday-Sunday ISO calendar week; no respondent observation on gaps. Policy/epi available from 2020-05-10 onward. Earlier 2 waves have mobility only; handwash not asked/valid in wave49.",
  "limitations": [
    "Direct behavior is respondent self-report and national, not prefecture-week direct observation",
    "Google mobility variables are relative-to-baseline percentage changes, not measured outings",
    "Existing national policy/epi source quality HOLD_MIRROR_UNVERIFIED and formal analysis remains NOT_AUTHORIZED",
    "National cases/day matched contemporaneously only: cannot imply temporal precedence or causal effect",
    "Daily source matching uses raw survey recorded response dates; time zone not converted; dates are not policy effective dates",
    "8 region survey categories are not yet proven equivalent to source prefecture grouping; do not map them without definition",
    "Survey weights used for within-wave estimates and date-weighted external means; no weighting can resolve selection or design bias",
    "Wave 49 handwashing all 502 response blanks; do not interpolate"
  ],
  "next": "H01 E01/E02: verify national wave weights and source quality, assess time-lag candidate using actual observed survey dates only, check existing official 8-region definition before any geography join. Then proceed H01 E03 infection to severe stock vs incidence. No formal M01–M09 without explicit authorization."
}

## 第342段階：H01 E01/E02調査前政策・調査後感染報告ラグ、E03感染報告→重症ストック評価
{
  "stage": 342,
  "recorded_jst": "2026-12-19T19:31:23.943+09:00",
  "scope": "H01 E01/E02 pre-survey policy to direct protective behavior to subsequent infection reports; E03 national cases to severe stock observation-lag readiness. Structural matching only; official M01-M09 NOT_AUTHORIZED.",
  "E01_E02": {
    "dataset_path": "data/analysis_ready/H01_YOUGOV_WAVE_NATIONAL_MOBILITY_EPI_CANDIDATE_20261219.csv",
    "data_sha": "e9c697a166f65c58bc3f9315626e513936cd906e",
    "commit": "65984c847ef42539b4cbf87c1231e489d83b8ee9",
    "readback": "PASS_EXACT",
    "input_daily_path": "data/analysis_ready/H01_GOOGLE_MOBILITY_POLICY_EPI_NATIONAL_DAY_CANDIDATE_20261218.csv",
    "input_daily_sha": "9063ad635a7aefa6fc4a34ec1b5e3a5d3f381a59",
    "rows": 588,
    "columns_before": 58,
    "columns_after": 77,
    "waves": 49,
    "policy_7day_before_first_respondent_full_waves": 46,
    "policy_14day_before_first_respondent_full_waves": 46,
    "post_last_respondent_1to7_8to14_15to21_22to28_case_full_waves": 47,
    "policy_and_cases_complete_waves": 46,
    "valid_behavior_rows_for_post_cases": 563,
    "valid_behavior_rows_for_pre_policy_and_post_cases": 551,
    "policy_pre7_incomplete_waves": [
      1,
      2,
      3
    ],
    "case_lag_incomplete_waves": [
      1,
      2
    ],
    "handwash_wave49_missing": 502,
    "method": "Use seven and fourteen calendar days strictly preceding wave earliest response for policy (prior policy summary); use four consecutive seven-day windows strictly AFTER wave last response for reported new positives; preserve counts and valid days; do not interpolate and do not mix actual respondent days with unobserved survey days.",
    "interpretation_limits": [
      "A wave has up to twelve dependent behaviors, NOT twelve independent outcome series; do not call 551 independent sample size.",
      "Policy 7-day period before earliest survey response is a strict pre-wave proxy, not each respondent's exact preceding seven exposure days.",
      "Survey behavior reference interval, changing epidemic trends, testing/reporting, reporting lags, vaccination, age, variant and other confounding remain unresolved.",
      "COVID surveillance source flagged HOLD_MIRROR_UNVERIFIED; noncausal observational candidate only."
    ]
  },
  "E03": {
    "dataset_path": "data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv",
    "data_sha": "b79db5e359ac45d219f47650012f5079eaa7520c",
    "commit": "1216e3b9d3dc6f97ad4db9d6c2bc6a688ca56c16",
    "readback": "PASS_EXACT",
    "rows": 126,
    "columns_before": 51,
    "columns_after": 68,
    "period_start": "2020-05-11",
    "period_end": "2022-10-09",
    "cases_numeric": 126,
    "severe_prevalent_stock_numeric": 126,
    "case_pre_20220926_reporting_week": 124,
    "case_post_change_reporting_week": 2,
    "case_to_next_1week_severe_stock_lag_pre_pre_numeric": 123,
    "case_to_next_2week_severe_stock_lag_pre_pre_numeric": 122,
    "case_to_next_3week_severe_stock_lag_pre_pre_numeric": 121,
    "severe_new_incidence_direct_series_covered": 0,
    "week_sequence_verified_contiguous": 126,
    "method": "Same consecutive Monday-Sunday weeks +1/+2/+3 used for stock severity follow-up; mask/reporting epoch required before and after lag; report mean severe PATIENT STOCK, not new incidence. Stock week-on-week mean change is not newly severe admissions.",
    "interpretation_limits": [
      "S(t) stock depends on new severe admissions minus discharge, recovery and deaths, and changes in reporting definitions; dS cannot substitute severity incidence.",
      "Reported positive numbers depend on testing/reporting and undergo Sep 26 2022 regime change.",
      "COVID cases and severe stock both nationally aggregated; age, vaccination, variant, detection bias, baseline epidemic, serial correlation unresolved.",
      "Historical weekly input flagged HOLD_MIRROR_FDMA_UNVERIFIED; do not claim case severity risk or infection→severe causality."
    ]
  },
  "formal_status": {
    "H01_E01": "L3_CANDIDATE_NOT_FORMALLY_READY",
    "H01_E02": "L3_CANDIDATE_NOT_FORMALLY_READY",
    "H01_E03": "L3_CANDIDATE_NOT_FORMALLY_READY",
    "M01_to_M09": "NOT_AUTHORIZED",
    "promoted_formal_edges": 0
  },
  "next": "In H01-E03 check whether official source contains incident new severe admissions / age-adjusted onset definition for the same period. If not, retain stock outcome as burden proxy only and document its limitations. Then continue H01 E04–E08 readiness in hypothesis order. Do not run M01–M09."
}

## 第343段階：H01-E03 重症化直接測定の公的資料確認
{
  "stage": 343,
  "recorded_jst": "2026-12-19T19:32:00+09:00",
  "scope": "H01-E03 official-source gap review; no formal analysis",
  "sources": [
    {
      "url": "https://www.mhlw.go.jp/content/10906000/001062913.pdf#page=21",
      "measurement": "Ishikawa, Ibaraki, Hiroshima diagnosed cases Jan-Aug 2022, age strata, two-month notification cohorts, follow-up through treatment end or 30 days after period end; composite severe or death including deaths without severe criteria; not national incident severe onset series",
      "status": "SUPPLEMENT_CANDIDATE_TABLE_NOT_EXTRACTED"
    },
    {
      "url": "https://www.mhlw.go.jp/content/10601000/000887500.pdf#page=4",
      "measurement": "HER-SYS age and period severity category report counts; Jan 2022 partial and subject to updates",
      "status": "SUPPLEMENT_CANDIDATE"
    },
    {
      "url": "https://www.mhlw.go.jp/content/10900000/000877239.pdf#page=46",
      "measurement": "severity at notification, approximately 60% severity entry coverage, seven-day moving average, not subsequent severe onset",
      "status": "DISTINCT_MEASUREMENT"
    },
    {
      "url": "https://covid19.mhlw.go.jp/public/aboutdata.html",
      "measurement": "official surveillance data definitions and small-cell suppression",
      "status": "SOURCE_DEFINITION"
    }
  ],
  "existing_stock_weeks": 126,
  "pre_reporting_change_weeks": 124,
  "lag_weeks": [
    123,
    122,
    121
  ],
  "national_incident_severe_series": "NOT_LOCATED_IN_REVIEWED_SOURCES",
  "formal_status": "UNCHANGED_NOT_AUTHORIZED",
  "next": "Extract complete age-specific two-month cohort table from MHLW 001062913 p21 and verify denominator/composite definition; preserve regional scope, then continue H01 E04–E08. No formal M01–M09."
}


## 第344段階：H01-E03 厚労省3県・年齢別2か月コホート重症/死亡の抽出と数値QA
```json
{
  "stage": 344,
  "recorded_jst": "2026-12-19T19:36:14+09:00",
  "scope": "H01-E03: extract MHLW 3-prefecture age-specific two-month diagnosed-cohort severity/death candidate (text-based; visual page verification incomplete). Numerical QA only; no formal M01–M09.",
  "source_url": "https://www.mhlw.go.jp/content/10906000/001062913.pdf#page=21",
  "source_printed_page": 20,
  "source_pdf_zero_based_page": 20,
  "source_institution": "MHLW",
  "source_publication_date": "2023-02-24",
  "dataset_path": "data/analysis_ready/H01_MHLW_3PREF_AGE_BIMONTH_SEVERE_DEATH_SUPPLEMENT_20261219.csv",
  "dataset_blob_sha": "d53939f344bac572e1cb6c06f150d26cec953b22",
  "dataset_commit": "6f5b26853b047c8a4c2a6baf365dc7aa7680c588",
  "readback": "PASS_EXACT",
  "rows": 40,
  "age_groups": 10,
  "cohort_periods": [
    "2022-01 to 2022-02",
    "2022-03 to 2022-04",
    "2022-05 to 2022-06",
    "2022-07 to 2022-08"
  ],
  "geographic_scope": [
    "Ishikawa",
    "Ibaraki",
    "Hiroshima"
  ],
  "measurement": "Severe-or-death composite in diagnosed case notification cohorts, not severe onset incidence; severe includes ECMO, ventilation, ICU; deceased without severe criteria included in composite; death recorded separately.",
  "denominator": "reported diagnosed positives in three cooperating prefectures; not all infections",
  "integrity_qa": {
    "composite_published_percent_mismatch_rows": 6,
    "mismatch_period": "2022-05 to 2022-06",
    "mismatch_age_groups": [
      "20-29",
      "30-39",
      "50-59",
      "60-69",
      "70-79",
      "90+"
    ],
    "death_published_percent_mismatch_rows": 3,
    "rounding_tolerance_percentage_points": 0.005001,
    "visual_pdf_table_inspection": "FAILED_UNAVAILABLE",
    "root_cause": "NOT_DETERMINED"
  },
  "restrictions": [
    "No direct national incident-severity series",
    "No age-adjusted severity risk identified",
    "Do not mix 3-prefecture bimonthly cohort series with national weekly severe stock",
    "Severity definition includes some deaths without severe criteria",
    "Potential text-extraction anomalies in May-June; QA HOLD",
    "No formal M01-M09 without authorization"
  ],
  "status": "SUPPLEMENT_TEXT_EXTRACTED_HOLD_NOT_AUTHORIZED",
  "next": "Reinspect source PDF page 20 visually or obtain alternate official table to resolve May-June rate/count discrepancies. Only if reconciled promote supplementary cohort candidate; then in H01 order check E04-E08 measurement readiness. Never overwrite existing weekly 126-row stock series."
}
```


## 第345段階：H01-E03 厚労省原典・公式転載とClopper–Pearson 95%CIの不整合検証

記録日時（JST）：2026-12-19T19:38:11+09:00

- [原典](https://www.mhlw.go.jp/content/10906000/001062913.pdf#page=21) と [別の厚労省公式転載](https://www.mhlw.go.jp/content/10900000/001232479.pdf#page=36) で2022年5～6月の公表数値の表記が一致。転載は独立原データではない。PDFページ画像の直接確認は未達で、テキスト表の照合に限定。
- 年齢10階級×4二か月期間の40行、2022年5～6月に重症・死亡複合件数6行、死亡件数3行（合計9セル、重複を除き6行）の内部算術不整合を特定。公表率およびClopper–Pearson正確二項95%信頼区間を0.01パーセントポイント表示で同時再現する整数件数を検査したところ、20代1→2、30代5→3、50代4→3、60代7/2→9/3、70代14/7→12/6、90代以上16/15→20/19。これらは**率・CIからの逆算候補であり実測値の確定や訂正ではない**。
- [既存補足CSV（23列に拡張）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_MHLW_3PREF_AGE_BIMONTH_SEVERE_DEATH_SUPPLEMENT_20261219.csv) に原典件数を保持したまま別掲載資料URL、転載一致フラグ、逆算候補、保留理由を追加。Blob `6bdb65409b80125d7d417baec168cc6a3d27530b`、コミット `d2dedeff684e74f2b887fb416cbe84aecf2917d0`、GitHub全文読戻し `PASS_EXACT`。
- 真の件数・不整合原因の特定は未達。E03の全国週次126週重症**ストック**は変更なし。3県の二か月診断者コホート重症・死亡複合割合とは母集団・粒度が異なるため置換不可。`HOLD/NOT_AUTHORIZED`、正式84関係・方法論・分析許可変更なし。本分析M01～M09なし。
- 次は独立元表訂正が取得できれば同表を再照合し、並行してH01-E04→E05の既存VRS・分母・感染報告/重症化発生指標の同定義可否を評価する。原資料不備のみを理由にH01全体の前進を停止しない。


## 第346段階：H01-E04 接種回数→後続感染報告の時間差構造結合・品質判定

記録日時JST：2026-12-19T19:40:29+09:00

- [既存VRS年齢別×疫学×政策全国日次CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_AGE_EPI_POLICY_DAILY_STRUCTURAL_JOIN_20261217.csv) の629行・83列を維持して14列追加（97列）。接種日から7/14/21/28日後の感染報告数を実在日付で照合。報告制度変更前の曝露日532、前後とも2022-09-26以前にある有効ペアは7日525、14日518、21日511、28日504。全国単一時系列でありペア数は独立標本数ではない。
- 元列と値を維持。年齢別詳細VRS接種日次には<=64歳・65歳以上の各接種回数候補がある一方、同一定義・同一参照時点の人口分母0/629日、接種者と対応する年齢別感染報告0/629日。よって**接種率・ワクチン有効性・個人重症化率は計算しない**。接種回数日次は曝露済免疫人口を表さない。変異株・先行流行・報告制度・検査・交絡の調整なし。
- 2022年9月26日報告制度変更の前後は跨がない。政策・感染データの出典はUNVERIFIED、全体HOLD/NOT_AUTHORIZED。正式E04はL3候補止まり。M01～M09未実施。
- CSV保存Blob `7046edc7fede9a0e0ccead8d47ff44a01ec97b74`・コミット `d93b6b0c9a5cd29fee08b30f3e59335f8fed4d39`、全文読み戻しPASS。次はH01-E05接種→重症化を新規重症化発生数と重症ストックを区別して確認、その後E06～E08。管理体系・正式84関係・分析許可不変。


## 第347段階：H01-E05 接種日次→重症患者ストック日次の時間差照合（正式分析外）

記録日時JST：2026-12-19T19:43:08+09:00

- [既存H01年齢別VRS×疫学×政策全国日次](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_VRS_AGE_EPI_POLICY_DAILY_STRUCTURAL_JOIN_20261217.csv) を629行・97列から**元の全列値を保持**して112列に追加整備（15列追加）。接種日から7/14/21/28日後の実測重症患者ストックと、報告制度変更前（2022-09-26未満）に曝露日・転帰日が両方あるフラグを付与。両日実在・数値確認済み候補ペア7日525/14日518/21日511/28日504。全国日次の重なり合う時間差ペアであり独立標本数ではない。
- **直接の新規重症化発生数は0/629日**。既存`severe_prevalent`は特定日の重症患者数ストックで、発生者数・重症化リスク・接種効果ではない。VRSは接種回数日次フローで接種済免疫人数ではなく、年齢一致の重症化発生数0/629・同一定義人口分母0/629。感染・重症データ原典の照合と交絡調整は未完了。既存の3県2か月診断者コホートの重症・死亡複合指標と全国重症ストックを混同しない。
- CSVコミット `00347b0d1c19c1ede2465b386b3d5775bd13e749`、Blob `07e3cc16a685272b7e06fba3d3a99e1d4331ab31`、GitHub全文読み戻しPASS。H01-E05 `L3_CANDIDATE_HOLD_NOT_AUTHORIZED`、M01～M09未実施、84関係・分析許可不変。
- 次はH01-E06「重症化→医療逼迫」について既存全国週次126週間の重症ストック×52消防本部搬送困難・G-MIS施設報告病床負荷の実観測キーと母集団制約を調べる。重症発生数へ昇格しない。


## 第348段階：H01-E06 重症患者ストック→医療逼迫の実測キー結合

記録日時（JST）：2026-12-19T19:44:58+09:00

- [既存全国週次126週CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv) の68列・126行を保持し18列追記（86列）。重症患者**ストック週平均**と52消防本部の救急搬送困難件数週合計は同週125週。後続1/2/3週の有効共通観測は124/123/122週。2022-03-07開始週の消防データ欠測は補間せず保持。報告制度変更前の同週照合は123週。
- [G-MIS報告施設病床統一CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv) 1,974県スナップショット・42日を読み、既存週次範囲内の**実測20日＝20週**を結合。各重複日に47都道府県の有効な報告入院患者数・報告即応病床数が存在する。県別率の単純平均ではなく同一日同じ報告施設範囲で分子・分母を合計した比率を保持。実測日付はその週に対応付けるのみ、週平均の病床率とはみなさない。
- 重症の新規発生数未確保、52消防本部は全国全消防本部ではなく、G-MISは報告施設に限定。原典・施設範囲の品質判定は未確認のためHOLD。週次欠測の補完・全国全施設率への言い換え・独立標本数の主張・因果の検証なし。
- CSV Blob `ceea7575d5fbff343fd6090fb1dc952a000cdfff`、コミット `54db537589433321f61b1950af7141ed55cc70bf`、保存後全文読み戻しPASS。H01-E06 `L3_CANDIDATE_HOLD_NOT_AUTHORIZED`、M01～M09未実施、84正式関係・許可・計画不変。
- 次はH01-E07「重症化→死亡」とE08「医療逼迫→死亡」の実観測週ラグと共通母集団の検討。正式分析の許可前に推定は行わない。


## 第349段階：H01-E07 重症患者ストック→死亡報告、E08 医療逼迫代理→死亡報告の時間差結合

記録日時JST：2026-12-19T19:47:26+09:00

- [既存H01全国週次CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv) の126行・86列を変更前列・値そのままで108列に拡張（22列追加）。週始（月曜）を厳密に7/14/21日ずらし、後続週の`death_report_increment_sum`と実在キー結合。E07重症患者週平均→死亡報告週合計：同週126、+1週125、+2週124、+3週123。2022-09-26以前に両週がある+1/+2/+3週候補は123/122/121。E08 FDMA52消防本部搬送困難週合計→死亡報告：同週125、+1週124、+2週123、+3週122。E08 G-MIS47都道府県の報告施設即応病床数比率の**実測スナップショットが属する週**→死亡報告：同週20、+1週19、+2週19、+3週18（対象日を週平均と見なさず保存）。
- 解釈：E07重症者は特定時点ストックで新規重症発症でも個人追跡コホートでもない。死亡は報告数の週合計でありCOVID原死因死亡・個人転帰・死亡日と一致を未確認。E08は消防52本部という部分集合とG-MIS報告施設の限定分母で全国死亡との範囲不一致。原典UNVERIFIED、FDMA 2022-03-07週欠測維持、交絡・感染数・年齢・ワクチン・変異株調整未実施。共同観測数は独立標本数ではない。
- データBlob `9e115ed994e6c3a7872857cab389f1faa193861b`、コミット `10df3343938ae6d765647629ca5cfc5cad2eeb22`、CSV全文読み戻しPASS。E07/E08とも `L3_CANDIDATE_HOLD_NOT_AUTHORIZED`。H01 E01～E08は概念上の構造照合候補段階を通過、正式検証・採用は未完了。84関係、研究計画、分析許可は変更せず、M01～M09は未実施。
- 出典・定義確認：https://www.mhlw.go.jp/stf/newpage_30110.html （公表数の集計方法変更）／https://www.mhlw.go.jp/content/000997634.pdf#page=8 （2022年9月26日届出見直し）。次の優先作業はH01内の定義一致・原典照合・直接測定データの不足確認と正式分析要件判定。H08への移行はH01の不足・引継ぎ判定を整理した後。


## 第350段階：H01 E01〜E08充足・直接測定ソースの優先順位確定

記録日時（JST）：2026-12-19T19:49:54+09:00

| 正式関係 | 既存の実数結合・出典候補 | 正式検証の障害 | 補完優先 |
|---|---|---|---|
| H01-E01 | 49-wave YouGov survey × policy, 588 wave-behavior rows; 551 rows passing strict lag source coverage, nested behaviors/waves | Wave observations not independent; prior policy does not equate to individual respondent exposure; survey behavior validation and confounding unresolved | P2 |
| H01-E02 | 551 wave-behavior candidate rows with policy before survey and future reported cases after survey; 46 fully covered survey waves | Respondents not matched to confirmed cases, national trend/ascertainment confounding; 551 dependent rows not N=551 independent | P2 |
| H01-E03 | 126 weekly cases × mean severe prevalent stock; no observed new severe onset, plus 40 rows 3-prefecture 2022 bimonthly composite severe-or-death candidate | Direct severe incidence zero in existing weekly series; 2022 May-Jun MHLW composite 6 age rows have 9 count/rate inconsistencies; source scope differs | P1 |
| H01-E04 | 629 national daily vaccine-dose counts × positives; +7/+14/+21/+28d pre-2022-09-26 pairs 525/518/511/504; NEW official MHLW April 18-24 2022 national age × vaccine-status weekly cases with same-category population denominator | Daily dose counts are not immune coverage; source confirmed weekly age-vaccination denominators apply only to published snapshot and definition, not entire 629 daily rows. Unknown vaccine history classification changed; raw observational rates are not effectiveness. | P1 |
| H01-E05 | 629 national daily vaccine doses × prevalent severe stock; +7/+14/+21/+28d 525/518/511/504 pre-change pairs. NEW Osaka April 2022 diagnosed cohort n=100340, triple-vaccinated n=11172, severe 10/death 13 (2 overlap), age >=60 3-dose cases 3851 severe 9 death 13; 2-or-fewer 1901 severe 4 death 23; no-vaccine-or-unknown 3369 severe 14 death 56 | Existing national direct severe onset zero; Osaka sample follows 4/1-4/30 positives only to 5/8/2022, vaccination status unknown combined with unvaccinated, severe/death overlap; no nationally representative individual vaccine-effectiveness inference. | P1 |
| H01-E06 | 126 national severe-stock weeks × 52 FDMA centers: 125 same-week pairs, 124/123/122 following 1/2/3 weeks; 20 G-MIS snapshots matched to 20 weeks | Prevalent severe vs true onset, 52 fire centers vs national population, G-MIS reporting facilities and snapshot vs week mismatch | P3 |
| H01-E07 | 126 same-week national severe stock × reported death increments, 125/124/123 following 1/2/3 weeks | No patient-linked severe-onset-to-death follow-up; deaths reported not confirmed underlying-cause cohort mortality; reporting date and severity definitions | P2 |
| H01-E08 | FDMA × reported death same-week 125; lag1/2/3 =124/123/122; G-MIS snapshots × death 20; lag1/2/3 =19/19/18 | Different sampled facilities versus nationwide death reports; reporting-only measure, ecological confounding, no clinical death attribution | P2 |

### 今回新たに確認した公式一次資料

- **E04：接種歴別・年齢別の週次陽性報告数と接種区分別人数分母の両方が存在**。[厚労省2022年4月18～24日（PDF p3）](https://www.mhlw.go.jp/content/10900000/000937646.pdf#page=3)。30～39歳を抽出して公表10万人当たり数値と計算値を確認：未接種6,293/2,791,050→225.4707（公表225.5）、2回のみ15,186/6,544,943→232.0265（232.0）、3回6,490/4,948,302→131.1561（131.2）。3区分とも小数1位で一致。ただし**公開週次表の分母に限る**。既存VRS日次629行に同一定義の人口分母があるという意味ではない。接種歴未記載の未接種/不明扱いにADB提出時点で変更があるため、時系列接続前に版差を区別。観察率の差をワクチン有効性や因果に換算しない。
- **E05：大阪府の2022年4月陽性者の接種歴別重症・死亡転帰表**。[厚労省掲載、大阪府提出資料（PDF p30）](https://www.mhlw.go.jp/content/10900000/000940739.pdf#page=30)。陽性100,340人、3回接種11,172人、重症10人、死亡13人（うち2人は重症との重複）。60代以上：3回接種3,851人・重症9・死亡13、2回以下1,901人・重症4・死亡23、接種なし又は不明3,369人・重症14・死亡56。重症・死亡は2022年5月8日現在で追跡期間が短く、最終転帰未確定、非接種/不明が混在する。この地方コホートを全国日次重症新規発生数の代用品にしない。

以上2件は公式掲載資料の**取得元・定義・例示数値の確認**であって、全行抽出・独立原票照合・採用まで達していない。WebテキストPDF表の数値であり画像スクリーンショットは利用不可。E03・E05新規重症化日次未確保、E04/E05全国縦断の年齢対応分母未確保、死亡や救急の地域・施設定義を保持。8関係全てHOLD/NOT_AUTHORIZED、正式84関係0昇格、M01～M09未実施。新規統合台帳作成なし。

**次の作業：**E04の厚労省年齢×接種歴×週次陽性と分母の全表を原典から取得・数値再計算して補助観測として保存。その後E05大阪府表の年齢別重症・死亡コホートを抽出。分析許可なし、H08へはまだ移動しない。


## 第351段階：H01-E04 厚労省全国・年齢×接種歴の週次陽性報告数/人口分母の全表抽出

記録日時JST：2026-12-19T19:51:18+09:00

- 厚労省[第83回ADB資料、PDF原本3ページ](https://www.mhlw.go.jp/content/10900000/000937646.pdf#page=3)の2022年4月18～24日HER-SYS新規陽性報告・接種歴別人口（4月24日時点VRS）表を**PDFページ画像と抽出テキスト双方で確認**。年齢11区分を全面的に転記し、[新規研究用CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_MHLW_VAX_HISTORY_AGE_CASES_WEEK_20220418_20220424_CANDIDATE.csv)41行×20列を保存。年齢と接種歴区分別陽性数の公表41セル、分母・10万人当たり率のある31セル、接種歴不明10セル（分母・率は非公表＝空欄維持）。表内陽性数全区分合計244,312件。0～11歳は表中「未接種」系列のみ掲載、他の系列は**ゼロではなく非公表**として生成しない。
- 31/31の公表10万人当たり陽性報告率を「7日陽性件数÷期間終日4/24時点の接種歴区分別人数×10万、小数第1位丸め」で再現し不一致0。例：30～39歳未接種6293/2791050→225.5、2回（3回を除く）15186/6544943→232.0、3回6490/4948302→131.2。出典は5月2日参照・後日改訂の可能性あり。
- **接種歴未記入の再分類に重要な版差**：厚労省注記上、2022年4月20日までのADB提出資料は未接種に分類、同年5月11日以降のADB提出資料では接種歴不明に分類。したがって異なる公表版の未接種率をそのまま連続比較不可。接種後の日数・年齢・人口・政策・変異株交絡は未調整、真の感染率やワクチン有効性は示さない。0～11歳の「未接種」人口分母が実際の真の未接種母数と等しいかの独立検証なし。既存VRS全国日次629行の分母不足が解決したと誤認しない。
- CSV：Blob `6bbd12ea042636198d41b04ecf6b0d9adb4b8ac4`、commit `d269f920e28b0dde81e3769c7b22e8041855931c`、GitHub全文読み戻しPASS。既存[必要変数管理CSV正本](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_REQUIRED_VARIABLE_REGISTER_20261217.csv) のE00-13行へ原典・保存パス・QA・版差・JST日時を追記、登録行数138のまま、Blob `8c0bacca5c7bc36724f5c008ddccf59e17ee185a`・commit `caedf4eb50f98cc048ee9762af88e130f0c67b71`、全文読戻しPASS。
- E04は**公式週次1週の直接測定補助候補**として追加確認されたに過ぎない。既存全629日日次や正式84関係は昇格なし、`HOLD/NOT_AUTHORIZED`、M01～M09未実施、新規管理台帳なし。次はH01-E05大阪府2022年4月陽性者の接種歴×年齢×重症・死亡転帰をPDF画像から全表抽出し、追跡期限・死亡/重症重複を保持。


## 第352段階：H01-E05 大阪府2022年4月陽性コホートの接種歴・年齢別重症／死亡全表抽出

記録日時（JST）：2026-12-19T19:54:17+09:00

- [厚労省掲載・大阪府資料のPDF通算30ページ（印刷30頁）](https://www.mhlw.go.jp/content/10900000/000940739.pdf#page=30)の「4月新規陽性者数と重症・死亡例のワクチン接種歴」を原典テキストから全行抽出。**PDFの画像スクリーンショット取得はツールエラー**のため、画像照合未完了。画像を見たと主張しない。
- 2022年4月1～30日陽性診断者100,340人、重症・死亡の判明は5月8日時点まで。年齢7区分（未就学児／就学児／10代／20・30代／40・50代／60代以上／年齢調査中）×接種歴3区分（3回／接種あり2回以下／接種なし・不明）=**21実測セル**、公表総計3セルは`PUBLISHED_TOTAL_NOT_INDEPENDENT_OBSERVATION`として別行に保存。
- 公表計：3回接種11,172陽性・10重症・13死亡、2回以下接種32,315陽性・9重症・23死亡、未接種または履歴不明56,853陽性・18重症・57死亡。**重症37・死亡93は個人ベースで一部重複**。3回接種群の重症10名と死亡13名に2名の重複があることが原典注記から確認可能。他2区分の重複は未公表・不明で、複合事象実人数は算出しない。
- 年齢7区分の陽性セル加算は全行公表総数に一致、3接種区分について陽性・重症・死亡の3指標計数を全て公表総数と一致確認。フォローアップは最大でも5月8日まで（4月末判明症例の追跡は短い）なので、接種群の真の最終重症化率・死亡率ではない。`接種なし・不明`を純粋な未接種対照に読み替えず、年齢・検査・既往感染・発症後観察期間も調整しない。
- [補足データCSV 24行×27列](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_OSAKA_VAX_HISTORY_AGE_SEVERE_DEATH_COHORT_202204_CANDIDATE.csv)を保存：Blob `46ad460b6bf212c12bb1391c64e79ee45700bdff`、commit `d6d5a83723f3619c791a5b302a5ab8bbc7182d63`、全文読戻しPASS。[既存変数一覧CSV正本](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_REQUIRED_VARIABLE_REGISTER_20261217.csv)のE00-13、E00-7、E00-8の備考に出典・保存CSV・限定事項・JST日時を追記し既存138行維持、Blob `946995c556865dd377dca525ac23e1bcb4e049cc`、commit `0a33dff4bd5ec2fb5b275f42fbf91d877cc829be`、全文読戻しPASS。
- 本件は**大阪府の陽性者を条件とした観察コホート**であり、全国接種者人口・真の新規重症化発生の日次系列ではない。全国E04単週表や全国重症者ストックとの集団/測定互換性なし。正式H01-E05 `HOLD/NOT_AUTHORIZED`、正式84関係の昇格0、M01～M09未実施。次は長期追跡データの有無と未接種・不明分離可能性、重症化発症日/診断日/年齢の対応を優先検証。


## 第353段階：H01-E05 大阪府4月コホート再掲載照合・別個の6月陽性コホート取得

記録日時JST：2026-12-19T19:57:28+09:00

- [大阪府第76回対策本部会議公式一括資料（該当ページ）](https://www.pref.osaka.lg.jp/documents/4747/ikkatsu_1.pdf#page=19)に第352段階の[厚労省掲載大阪府4月表](https://www.mhlw.go.jp/content/10900000/000940739.pdf#page=30)と一致する100,340陽性／3回接種11,172／重症10・死亡13（2人重複）の記述が存在することを確認。**これは同じ大阪府報告の転載元であり、独立の患者原票や4月集団の追跡延長ではない**。4月陽性者の重症死亡期限5/8を延ばした対応原表は今回確認した公開資料では見つからず、存在しないとは断定しない。
- [大阪府第78回対策本部会議・2022年6月の年齢×接種歴×重症死亡表](https://www.pref.osaka.lg.jp/documents/4749/1-1_kansenzyoukyou0711.pdf#page=22)を追加取得。2022/6/1～6/30新規陽性40,373、重症13、死亡33（7/3時点）。接種歴別：3回 8,576陽性・2重症・10死亡、1～2回 9,707陽性・2重症・6死亡、未接種又は接種歴不明 22,090陽性・9重症・17死亡。**6月は4月100,340人の追加追跡ではなく、別人からなる別期間の新規陽性者コホート。** 従って共通患者IDで結合・追跡期間を延長・単純リスク差計算は不可。
- 年齢7区分×接種歴3区分=21実測セルを転記、3接種区分の公表総計は独立観測ではない3行で保存。年齢別新規陽性者内訳7/7一致、接種歴別の陽性・重症・死亡総計9/9一致。重症・死亡が重複する人数は6月表では不明、両者を加算して一意の死亡・重症複合イベントにしない。6月末の陽性者は7/3まで高々3日しか追跡されていない可能性がある。未接種/不明も分離できず、調整群も未設定。
- [2022年6月・別コホート補足CSV、24行×27列](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_OSAKA_VAX_HISTORY_AGE_SEVERE_DEATH_COHORT_202206_CANDIDATE.csv)新規保存、Blob `92d57446e94fbcf243ac854e5562dd7d40d3e08b`、commit `5eddd6ab735896fc0dd9bf9877fec3ecdd3bdfc3`、全文読み戻しPASS。[既存変数管理CSV正本](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_REQUIRED_VARIABLE_REGISTER_20261217.csv)はE00-13/E00-7/E00-8の3行のみ追記、全138行維持、Blob `f23e115022b3ece4394b4d1f142283f4cdfb8b68`、commit `09b3b8b2a7e5a5551b5e2223dab88bddce52607c`、読戻しPASS。
- PDF画像スクリーンショットがエラーで取得不能のためPDFテキスト/抽出テーブル照合のみ。原典や個票にアクセスできたとの主張はしない。重症定義、接種履歴不明/未接種混在、追跡欠損、感染発見率を区別する。**H01-E05 HOLD/NOT_AUTHORIZED、M01～M09未実施、正式84関係の昇格なし。**
- 次は固定コホートを継続追跡する公式修正表や接種歴不明の独立集計を、公開医療統計・観察研究の範囲で再探索する。直接効果を主張せず、まず定義・接種時期・年齢・真の重症発症日・比較母集団を揃える。


## 第354段階：H01-E05 固定患者集団の追跡延長可否・接種歴不明分離と新たな直接測定原典の適合性

記録日時JST：2026-12-19T20:00:49+09:00

- 既存[大阪府2022年4月陽性コホートCSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_OSAKA_VAX_HISTORY_AGE_SEVERE_DEATH_COHORT_202204_CANDIDATE.csv)（24行・追跡5/8まで）と[独立6月陽性コホートCSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_OSAKA_VAX_HISTORY_AGE_SEVERE_DEATH_COHORT_202206_CANDIDATE.csv)（24行・追跡7/3まで）をGitHubから読み戻した。**同じ人を追跡した2時点ではない**。同一4月患者群の追跡延長表や接種なし/不明の分離集計は今回確認した公表資料では特定できず、存在しないとの断定はしない。
- [国立感染症研究所（現JIHS掲載）の2023年4月28日・多施設症例対照研究](https://id-info.jihs.go.jp/relevant-information/covid-19/20230428/index.html)では2021/8/1～2022/6/30の9都府県・21医療機関から1,987名を解析し、うちSARS-CoV-2陽性1,511名。接種回数と接種後14日～6か月などの曝露時期、人工呼吸を要する重症COVID-19や呼吸不全の定義が明確で、年齢・性別・重症化リスク・喫煙・病院所在地・時間等の交絡調整を記述。公表の解析結果を研究設計参考として採録候補にするが、**大阪府4月陽性者の追跡版でも公開患者個票でもなく**、独立データとしての再解析に使えない。
- [厚労省・東京都北区VRS×HER-SYS照合資料](https://www.mhlw.go.jp/content/10900000/000906091.pdf#page=52)には2022/1/1～2/7陽性5,801名中、3回接種114名、2回接種4,632名、1回または未接種1,055名を記載。3回接種者114名のうち接種後14日未満72名（約63.2%）、14～30日16名、31～59日26名。重症度記載は3回群89名のみで、**接種回数だけで免疫獲得済みとみなせず、欠測分母を区別すべき**ことを裏付ける。資料は別地域・別期間・別母集団。1回接種者と未接種者も混合集計のため適切な未接種対照にはならない。
- [厚労省HER-SYS接種歴別資料](https://www.mhlw.go.jp/content/10900000/000931578.pdf#page=71)は接種歴未入力の「接種なし」→「不明」分類が2021年第48週に変更したこと、発生届時重症度や死亡の入力不全・死亡60日以内抽出を明示。**HER-SYS内部の集計方法変更とADB提出表の公表分類変更（2022/5/11）を同一イベントと扱わない**。
- いずれも公式公開資料であるがPDFスクリーンショットは内部エラー、数値と注意文は公開HTML/テキスト抽出で確認。個票レベル追加取得、接種歴不明と未接種の完全分離、同一患者固定長追跡、因果推定、M01～M09は行っていない。全国日次や大阪府CSVに異なる公表研究結果を上書き・結合しない。
- 既存[必要変数管理CSV正本](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_REQUIRED_VARIABLE_REGISTER_20261217.csv)のE00-13/E00-7/E00-8の3行のみ更新。138行維持、Blob `01467e0124e919f9beb9820938d69137bad8e930`、commit `ef102406c9f5594348c39fe1841ec0fa50c2d79a`、全文読戻しPASS。H01-E05 `HOLD/NOT_AUTHORIZED`、正式84関係変更なし。次はNIID研究の掲載表や東京都北区の欠測・曝露時点を定義面から精査し、研究上の独立エビデンスと欠測率の厳密な違いを記録する。


## 第355段階：H01-E05 北区VRS×HER-SYSの欠測分母・接種後期間とNIID重症化研究の原著記録精査

記録日時（JST）：2026-12-19T20:03:36+09:00

- [厚労省掲載・東京都北区2022年1月1日～2月7日のVRS/HER-SYS対応表（PDF実際の52頁）](https://www.mhlw.go.jp/content/10900000/000906091.pdf#page=52)からVRS3区分別の臨床指標**計数と欠測母数**を抽出。陽性N=5,801（3回114、2回4,632、1回又は未接種1,055）。SpO₂記載66/3,313/743、欠測48/1,319/312＝合計1,679/5,801（28.94%）。入院必要性記載94/3,545/796、欠測20/1,087/259＝計1,366（23.55%）。重症度記載89/3,573/800、欠測25/1,059/255＝計**1,339（23.08%）**。全3群で記載数＋欠測数＝対象群人数、重症度内訳「軽症／中等症Ⅰ／中等症Ⅱ」＝3回88/0/1、2回3,495/63/15、1回又は未接種784/9/7、内訳合計は記載数に一致。**中等症Ⅱは報告時重症度であり、全国の重症患者ストック・発症後の新規重症化とは別概念**。OCR/PDF抽出の比率欄に不整合があるため、原典整数件数の再集計のみを信頼し、掲載率を無批判に採用しない。PDFスクリーンショットはweb実行が内部エラーで取得不可、画像直接確認は保留。
- 3回接種群114名の接種後期間は14日未満72名（63.16%）、14～30日16名、31～59日26名（72＋16＋26＝114）。**接種済み回数は免疫獲得後の曝露人数と同じではない**。酸素飽和度／入院必要性／重症度の観測分母は異なる。欠測者は非発症扱いしない。
- [既存研究用CSVとは別個の北区直接測定補足CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_KITA_HERSYS_VRS_VAX_HISTORY_SEVERITY_MISSINGNESS_20220101_20220207_CANDIDATE.csv)3行×31列保存、Blob `661a2b9bcd8a1a83121bb5e8550cc903ad8a0060`、commit `07f8224f739c36cecbf043be7794c6a285101a70`、全文読み戻しPASS。大阪府4月・6月とは別地域・別期間・別母集団なので**結合/サンプル加算不可**。
- [NIID/JIHS・2023年4月28日公表のMOTIVATE多施設症例対照研究](https://id-info.jihs.go.jp/relevant-information/covid-19/20230428/index.html)を掲載原著HTMLで確認。9都府県21病院、急性呼吸不全入院の候補2,244名、解析1,987名（陽性1,511、陰性476）。最終接種日不明217/1,987（10.92%）、その後経過期間を要する解析から除外。接種回数×接種後期間8区分で「酸素を要するCOVID肺炎」と「人工呼吸器を要するCOVID肺炎」を明確に分け、年齢・性別・基礎疾患等リスクスコア・入院歴・喫煙・施設県・時期を調整。先行研究で**著者が発表した**調整ORの例：デルタ2回接種後14～181日・呼吸不全OR=0.040（95%CI 0.016～0.099）、オミクロン初期3回接種後14～181日・呼吸不全OR=0.144（0.065～0.319）、オミクロン初期2回接種後181日以上OR=0.578（0.280～1.193、CIに1を含む）、同初期3回接種後14～181日・人工呼吸OR=0.004（0.000～0.069、sparse-data biasに注意）。**これらは原著の既報値であり本研究のM01～M09分析ではない**。表1画像は閲覧可能、表2～4の画像テーブルはリンク先取得エラーで全セル抽出未実施。本文の原著公表値を採録し、個票・新規重症化件数が取得できたとは扱わない。
- [既存E00-13及びE00-7の変数管理CSV正本](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_REQUIRED_VARIABLE_REGISTER_20261217.csv)に出典・欠測・曝露時間・互換性・日付を追記、138行を維持、Blob `42dcdbe354e5ef1ecdae32ae69d96482090d81f2`、commit `d152c5631a8a90f29652209f07ad55090b3afbb2`、全文読戻しPASS。E05 `HOLD/NOT_AUTHORIZED`、正式84関係昇格0、M01～M09未実施。
- 次のH01作業：新規重症化発生日と診断時重症度を混同しない測定定義の独立照合。既存8関係の結合可能件数と正式推論条件を区別し、同一地域・同一年齢・接種からの時間・不明履歴の分離可能な追加公表資料を探索する。


## 第356段階：H01-E03/E05 重症化測定定義の独立確認

記録日時JST：2026-12-19T20:07:45.404+09:00

- [感染研2023-09-26](https://id-info.jihs.go.jp/niid/ja/2019-ncov-e/12266-2023-09-25-06-29-18.html)及び[衆議院2022-02-09議事録](https://www.shugiin.go.jp/Internet/itdb_kaigiroku.nsf/html/kaigiroku/000220820220209003.htm)から、HER-SYS届出時重症度は必須だが最終転帰は必須でなく、自治体追加追跡が必要だったことを確認。自治体報告も全重症例を網羅するとは限らない。
- [厚労省重症化率資料](https://www.mhlw.go.jp/content/10900000/001169806.pdf#page=12)は療養・入院終了時等の転帰を用いる補完候補。全表未抽出、全国日次との互換性未確認。[感染研第17週資料](https://www.niid.go.jp/niid/images/epi/PDF/COVID-19_2023w17v2.pdf#page=7)は診断時重症定義に死亡を含み、2022-09-26以降は届出4類型に限定されるため連続比較不可。
- 重症患者ストックの差分は新規重症化と離脱・訂正の純変化であり発生数に置換しない。全国新規重症化系列は未確保。H01-E03/E05 HOLD/NOT_AUTHORIZED、正式関係昇格なし、M01～M09未実施。次は厚労省重症化率資料の対象地域・年齢・期間・分母・追跡定義の全表抽出と既存候補との重複照合。新規台帳なし。


## 第357段階：H01-E03/E05 既存3県表のPDF画像全数照合

記録日時JST：2026-12-19T20:09:17.897+09:00

- 厚労省 https://www.mhlw.go.jp/content/10900000/001169806.pdf#page=11 の画像を直接確認。既存3県補足CSVの40行×5項目（感染者数、重症死亡複合数、死亡数、公表両率）200/200一致。同一表の再掲載で新規観測0。5～6月6行9率の不整合は画像でも確認され、抽出誤りではない。原数値を保持し推定値への置換なし。
- 既存 data/analysis_ready/H01_MHLW_3PREF_AGE_BIMONTH_SEVERE_DEATH_SUPPLEMENT_20261219.csv に画像照合2列を追記、Blob b9877b69b75a52b2ef211799c3d73b0dbc70c7eb、commit a75c2c3dd06520f97f1275d2c2c043aaf8141f57、全文読戻しPASS。12頁は同じ3県の年齢再集計を含み独立観測ではない。接種歴なし、全国日次新規重症発生なし。HOLD/NOT_AUTHORIZED、M01～M09未実施、正式関係昇格なし。次は原表訂正の有無とH01残存不足の整理。


## 第358段階：H01全8関係再評価

記録日時JST：2026-12-19T20:09:59.920+09:00

- 第350段階の8関係を基礎に第351～357段階の補足を既存チェックポイント stage358_h01_readiness_refresh に記録。訂正版は今回の厚労省検索で特定できず（不存在の断定なし）。
- 新規候補 https://www.mhlw.go.jp/content/10900000/000901901.pdf#page=5 広島県の判明時軽症以下からの重症化/死亡：第5波10496人中82、第6波42532人中174。全表抽出・追跡期間・既存3県との重複確認は次段階。独立観測として加算しない。
- 全8関係HOLD維持、正式分析未許可、昇格0。既存変数CSV変更なし、新規台帳なし。チェックポイントcommit d29f2a4413bea25eb11ae25815c521b61e609f22。


## 第359段階：広島県診断後転帰の抽出

Stage359 2026-12-19T20:11:01.034+09:00: data/analysis_ready/H01_HIROSHIMA_INITIAL_MILD_FOLLOWUP_20220223_CANDIDATE.csv; 56 rows, age and risk-factor counts pages 3–5 text extraction; age totals checked; wave6 cutoff 2022-02-16, variable followup; wave5 cutoff unknown. Wave6 overlaps Jan–Feb 2022 three-prefecture cohort geographically and temporally; no pooling. Risk-factor strata overlap. Source age50–79 denominators 3746/14439 differ from age-table sums 2015/8338; preserve and flag. Other tables pp6–11 and visual verification pending. HOLD/NOT_AUTHORIZED. Source https://www.mhlw.go.jp/content/10900000/000901901.pdf.


## 第360段階：広島県リスク因子数別転帰
記録日時JST：2026-12-19T20:12:53.646+09:00
- data/analysis_ready/H01_HIROSHIMA_RISK_COUNT_FOLLOWUP_20220223_CANDIDATE.csv 68行、原典9–11頁の分母・公表率を保存。件数は逆算せず空欄。11頁全体表は見出しと転帰が不一致のためフラグ付与。第6波全体2因子重症死亡率1.78%。全体と接種者は重複。原典 https://www.mhlw.go.jp/content/10900000/000901901.pdf。
- 6頁肥満別表は第6波相当表に第5波表記、70歳以上の分母が年齢表と不整合。7–8頁既報ORは確認したが全数CSV化・画像照合未実施。8頁にはCIとp値の不整合候補あり。HOLD/NOT_AUTHORIZED、正式分析なし。次は画像照合と残表抽出、既存変数管理更新。


## 第361段階：広島県残表抽出
第361段階（2026-12-19T20:13:45.372+09:00 JST）：広島県資料6～8頁の肥満年齢別24行と既報調整OR48行を data/analysis_ready/H01_HIROSHIMA_OBESITY_ADJUSTED_OR_20220223_CANDIDATE.csv に保存・全文読戻しPASS。第359～361段階計196行（重複集計含む、独立観測数ではない）。原典 https://www.mhlw.go.jp/content/10900000/000901901.pdf。第6波相当肥満表の波見出し・70歳以上分母不整合、8頁CI/p不整合候補、上限未記載を保持。画像照合未実施。全国日次新規重症化・接種回数別追跡の代替不可。HOLD/NOT_AUTHORIZED。
変数正本更新対象行数=2。次は画像照合・H01充足再判定。新規台帳なし、正式分析なし。


## 第362段階：広島県画像照合・H01再評価
記録日時JST：2026-12-19T20:14:47.587+09:00
- 原典 https://www.mhlw.go.jp/content/10900000/000901901.pdf の6/8/11頁画像を確認。6頁第6波見出しは正しく、テキスト抽出誤り。既存肥満OR CSVの12行フラグ訂正、6/8頁48行画像確認記録。8頁CI/pと11頁転帰見出しの不整合は原典にも存在。残り3/4/5/7/9/10頁画像未照合。
- 既存チェックポイント stage362_h01_readiness_refresh に全8関係再評価。全8 HOLD、昇格0、NOT_AUTHORIZED。196行は独立観測ではない。次は残り画像照合と手法適用条件の具体化。新規台帳なし。変数正本・Notion未更新。


## 第363段階：H01原典画像確認・手法別予備判定
記録日時JST：2026-12-19T20:17:21.866+09:00
- 広島県原典 https://www.mhlw.go.jp/content/10900000/000901901.pdf の残り3/4/5/7/9/10頁を画像確認、対象9/9頁。全CSVセル照合は未完。4/5頁年齢分母不整合、7頁第5波CI見出し5%表記、9頁全体と接種者の重複を確認。原数値変更なし。
- 正式方法論 management/METHODOLOGY_V1_2_FINAL_20261215.md を再読。M06偏相関、M07線形重回帰、M08差の差法、M09固定効果パネル。既存チェックポイント stage363_h01_method_screen に8×9=72条件の予備判定を保存。M01記述候補8、M08/M09設計未立証16条件。その他は条件付きまたは代理関連。正式採用・分析許可なし、昇格0。次は地域パネルの実測変動と比較群・事前期間を確認しM08/M09の可否を具体化。変数CSV・Notion・補足CSV未更新、新規台帳なし。


## 第364段階：H01地域パネルM08/M09構造検査
記録日時JST：2026-12-19T20:19:06.291+09:00
- {"recorded_jst":"2026-12-19T20:19:06.291+09:00","source":"data/analysis_ready/H01_EMERGENCY_STAYHOME_CASES_POPULATION_PREF_DAY_CANDIDATE_20261219.csv","blob":"34faafd2ac9012d20260a81941ce08f52af708a9","rows":7755,"unique_keys":7755,"regions":47,"days":165,"within_policy_variation_regions":47,"boundary_disagreement_rows":47,"windows":[{"post_days":7,"treated":7,"controls":40},{"post_days":9,"treated":7,"controls":40},{"post_days":10,"treated":7,"controls":0},{"post_days":14,"treated":7,"controls":0}],"mixed_days":20,"clean_mixed_days":18,"first_mixed":"2020-04-07","last_mixed":"2020-05-24","missing_numeric":0,"M08":"HOLD: 28 pre/14 post no clean controls for either April start; short windows structural only, anticipation and parallel trends unresolved","M09":"conditional proxy panel E01/E02; two-way FE exposure variation exists but confounding, serial dependence and proxy validity unresolved","analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}
- 次は既存週次パネルの政策・検査・先行感染の共通観測と比較群を検査。正式分析なし、新規台帳なし。


## 第365段階：H01週次パネル比較群検査
記録日時JST：2026-12-19T20:21:15.469+09:00
- {"recorded_jst":"2026-12-19T20:21:15.469+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","rows":5828,"columns":45,"malformed":0,"unique":5828,"weeks":124,"regions":47,"first":"2020-05-11","last":"2022-09-19","samples":[{"name":"base","n":5640,"active":820,"inactive":4820,"mixed_weeks":49,"regions":47},{"name":"original_test","n":4954,"active":820,"inactive":4134,"mixed_weeks":49,"regions":47},{"name":"expanded_test","n":5532,"active":820,"inactive":4712,"mixed_weeks":49,"regions":47},{"name":"chain_original","n":4860,"active":820,"inactive":4040,"mixed_weeks":49,"regions":47},{"name":"chain_expanded","n":5438,"active":820,"inactive":4618,"mixed_weeks":49,"regions":47}],"events":[{"week":"2021-01-04","starts":4,"treated":4,"controls":36},{"week":"2021-01-11","starts":7,"treated":7,"controls":36},{"week":"2021-04-05","starts":3,"treated":3,"controls":38},{"week":"2021-04-12","starts":3,"treated":2,"controls":36},{"week":"2021-04-19","starts":5,"treated":5,"controls":36},{"week":"2021-05-03","starts":3,"treated":3,"controls":27},{"week":"2021-05-10","starts":6,"treated":6,"controls":27},{"week":"2021-08-02","starts":13,"treated":8,"controls":28},{"week":"2021-08-16","starts":10,"treated":10,"controls":14},{"week":"2021-08-23","starts":4,"treated":4,"controls":14},{"week":"2022-01-03","starts":3,"treated":3,"controls":44},{"week":"2022-01-17","starts":13,"treated":13,"controls":13},{"week":"2022-01-24","starts":18,"treated":18,"controls":12},{"week":"2022-01-31","starts":1,"treated":1,"controls":11},{"week":"2022-02-07","starts":1,"treated":1,"controls":11}],"eligible_events":15,"definition":"combined emergency or priority exposure; both bounds agree; prior 1 and 4 week cases required; testing availability not homogeneous measurement; event window 4 pre/2 post weeks, all weeks complete; repeated episodes not independent","analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}
- 次は検査定義別の同質系列と比較群の共通支持を検査。正式分析なし、新規台帳なし。


## 第366段階：H01検査系列別比較群検査
記録日時JST：2026-12-19T20:22:37.408+09:00
- {"recorded_jst":"2026-12-19T20:22:37.408+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","results":[{"series":"toyokeizai_cumulative_difference","n":1546,"chain":1445,"active":26,"regions":47,"mixed_weeks":3,"events":[{"week":"2021-01-04","treated":4,"controls":35},{"week":"2021-01-11","treated":7,"controls":35}]},{"series":"mhlw_pcr_test_events","n":235,"chain":0,"active":66,"regions":47,"mixed_weeks":2,"events":[]},{"series":"adb_test_events","n":3901,"chain":3713,"active":820,"regions":47,"mixed_weeks":49,"events":[{"week":"2021-01-04","treated":4,"controls":36},{"week":"2021-01-11","treated":7,"controls":36},{"week":"2021-04-05","treated":3,"controls":38},{"week":"2021-04-12","treated":2,"controls":36},{"week":"2021-04-19","treated":5,"controls":36},{"week":"2021-05-03","treated":3,"controls":27},{"week":"2021-05-10","treated":6,"controls":27},{"week":"2021-08-02","treated":8,"controls":28},{"week":"2021-08-16","treated":10,"controls":14},{"week":"2021-08-23","treated":4,"controls":14},{"week":"2022-01-03","treated":3,"controls":44},{"week":"2022-01-17","treated":13,"controls":13},{"week":"2022-01-24","treated":18,"controls":12},{"week":"2022-01-31","treated":1,"controls":11},{"week":"2022-02-07","treated":1,"controls":11}]},{"series":"adb_selected_pref_test_events","n":220,"chain":176,"active":0,"regions":11,"mixed_weeks":0,"events":[]},{"series":"adb_constructed_test_count","n":893,"chain":799,"active":0,"regions":47,"mixed_weeks":0,"events":[]},{"series":"mhlw_retrospective_2020_pcr_test_events","n":2,"chain":0,"active":0,"regions":2,"mixed_weeks":0,"events":[]}],"definition":"Separate columns only; nonnegative finite values; same column across six-week window; within-column measurement harmonization not established; chain requires same testing column at t,t+1,t+2; no causal estimates","analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}
- 次は系列内定義・地域別検査対象と事前感染水準の共通支持を確認。正式分析なし、新規台帳なし。


## 第367段階：H01事前感染水準・検査水準の共通支持検査
記録日時JST：2026-12-19T20:24:35.707+09:00
- {"recorded_jst":"2026-12-19T20:24:35.707+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","results":[{"week":"2021-01-04","treated":4,"controls":36,"infection_support":0,"three_marginal_support":0,"pre8_treated":0,"pre8_controls":0,"control_bounds":[[0.55589604,18.85915001],[0.48640903500000005,21.9041169375],[36.20949310099003,374.71845217812466]],"unsupported":["11","12","13","14"]},{"week":"2021-01-11","treated":7,"controls":36,"infection_support":2,"three_marginal_support":2,"pre8_treated":0,"pre8_controls":0,"control_bounds":[[1.95521946,42.5916852],[1.4703298050000002,21.902444825],[37.29957120533263,453.1178610102784]],"unsupported":["09","23","26","27","40"]},{"week":"2021-04-05","treated":3,"controls":38,"infection_support":0,"three_marginal_support":0,"pre8_treated":1,"pre8_controls":35,"control_bounds":[[0.30080299,21.81947011],[0.15040149749999998,11.6125852],[63.61983314457946,476.2298972372154]],"unsupported":["04","27","28"]},{"week":"2021-04-12","treated":2,"controls":36,"infection_support":1,"three_marginal_support":1,"pre8_treated":1,"pre8_controls":34,"control_bounds":[[0.60160599,42.04239363],[0.26320262,19.74776084],[68.58308253883743,491.0721866562516]],"unsupported":["47"]},{"week":"2021-04-19","treated":5,"controls":36,"infection_support":5,"three_marginal_support":5,"pre8_treated":1,"pre8_controls":34,"control_bounds":[[0.75200748,41.20610732],[0.45120449,28.965916767499998],[64.07103763496654,598.583776257026]],"unsupported":[]},{"week":"2021-05-03","treated":3,"controls":27,"infection_support":3,"three_marginal_support":3,"pre8_treated":3,"pre8_controls":27,"control_bounds":[[2.73408806,45.00740874],[2.5944258199999997,45.121447777499995],[103.6266312922346,775.6117441287846]],"unsupported":[]},{"week":"2021-05-10","treated":6,"controls":27,"infection_support":4,"three_marginal_support":3,"pre8_treated":6,"pre8_controls":27,"control_bounds":[[3.30883293,42.11841966],[3.271232555,45.140454285000004],[89.85058767999222,573.536653704427]],"unsupported":["33","34","40"]},{"week":"2021-08-02","treated":8,"controls":28,"infection_support":3,"three_marginal_support":3,"pre8_treated":5,"pre8_controls":24,"control_bounds":[[2.85743918,27.90155238],[2.7683240475,14.045808724999999],[131.67429744832083,723.6219740480361]],"unsupported":["07","08","09","10","17"]},{"week":"2021-08-16","treated":10,"controls":14,"infection_support":8,"three_marginal_support":7,"pre8_treated":10,"pre8_controls":14,"control_bounds":[[10.37144593,55.27092255],[5.5825895175,34.74389492],[169.64722267494406,554.2907866700448]],"unsupported":["33","34","46"]},{"week":"2021-08-23","treated":4,"controls":14,"infection_support":3,"three_marginal_support":3,"pre8_treated":4,"pre8_controls":14,"control_bounds":[[21.80120266,110.18898128],[10.5037347775,53.237226295],[236.88235745322137,783.1735664875874]],"unsupported":["41"]},{"week":"2022-01-03","treated":3,"controls":44,"infection_support":1,"three_marginal_support":0,"pre8_treated":3,"pre8_controls":44,"control_bounds":[[0,5.86549232],[0,5.852515567499999],[33.38579672819192,288.041909354888]],"unsupported":["34","35","47"]},{"week":"2022-01-17","treated":13,"controls":13,"infection_support":11,"three_marginal_support":11,"pre8_treated":13,"pre8_controls":13,"control_bounds":[[7.2844625,99.86294574],[2.68792032,33.800734285],[141.53880035067064,2108.9054333171725]],"unsupported":["13","43"]},{"week":"2022-01-24","treated":18,"controls":12,"infection_support":14,"three_marginal_support":14,"pre8_treated":18,"pre8_controls":12,"control_bounds":[[15.75476772,271.63175097],[6.62661225,101.23580569],[227.76650756610013,2871.336445929163]],"unsupported":["26","27","28","40"]},{"week":"2022-01-31","treated":1,"controls":11,"infection_support":1,"three_marginal_support":1,"pre8_treated":1,"pre8_controls":11,"control_bounds":[[67.84714487,458.87156804],[23.4839212425,215.42151550250003],[273.5582317759241,3233.956073878768]],"unsupported":[]},{"week":"2022-02-07","treated":1,"controls":11,"infection_support":1,"three_marginal_support":1,"pre8_treated":1,"pre8_controls":11,"control_bounds":[[86.82062858,547.55202127],[44.426750917499994,344.23025672999995],[222.81141933399974,1871.8079842732002]],"unsupported":[]}],"totals":{"treated":88,"infection_support":57,"three_marginal_support":54,"pre8_treated":67},"definition":"Four pre/two post complete weeks; signed mobility allowed; treated starts after four untreated weeks; marginal min-max overlap of prior one-week and four-week mean reports per 100k and prior week ADB tests per 100k; not joint support or causal analysis; eight-week sensitivity counts not matched; ADB regional definition unverified","analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}
- 次はADB原典の地域別測定定義と共同支持・事前推移の検査。正式分析なし。


## 第368段階：方法論v1.3最終確定前検討
記録日時JST：2026-12-19T20:30:05.248+09:00
- {"recorded_jst":"2026-12-19T20:30:05.248+09:00","status":"DRAFT_PENDING_FINAL_APPROVAL","base":"management/METHODOLOGY_V1_2_FINAL_20261215.md","retain":"M01–M09 and all existing QA rules","proposed":{"M10":{"name":"ITS","conditions":"clear intervention, adequate pre/post observations, seasonality/autocorrelation, concurrent shocks, prespecified lag; controlled ITS preferred; no universal minimum"},"M11":{"name":"PSM","conditions":"pre-exposure covariates, overlap, no post-treatment variables, balance SMD absolute 0.1 heuristic, matched inference and repeated episodes accounted for; no unmeasured confounding assumption"},"M12":{"name":"SCM","conditions":"unaffected donors, sufficient preperiod, prefit and placebo diagnostics, no spillover, leave-one-out sensitivity; poor prefit excludes causal interpretation"}},"rules":["Specify estimand and causal diagram before outcome analysis; distinguish total effect from mediator adjustment.","M09 fixed effects alone do not identify causal effects; M08 staggered/repeated exposure must avoid invalid already-treated controls.","Primary method selected by design before results; secondary method only if assumptions plausible; disagreement reported; no vote counting.","Report effect sizes and 95% CI where valid, uncertainty, effective sample and exclusions; retain v1.2 FDR and dependence rules.","Main text plain-language figures and interpretation; technical assumptions and reproducible code in appendix.","No automatic 84×12 analysis; screen per relation, prioritize H01; formal analysis not authorized."],"references":["https://doi.org/10.1093/ije/dyw098","https://doi.org/10.1093/biomet/70.1.41","https://doi.org/10.1198/jasa.2009.ap08746","https://doi.org/10.1016/j.jeconom.2020.12.001","https://www.hsph.harvard.edu/miguel-hernan/causal-inference-book/"],"reference_status":"Bibliographic references from prior conversation; original full text not newly verified in this stage","next":"Verify primary references and H01 design feasibility, then present final approval proposal; do not change v1.2 until explicit approval."}


## 第369段階：方法論v1.3文献・設計検証
記録日時JST：2026-12-19T20:34:47.410+09:00
- {"recorded_jst":"2026-12-19T20:34:47.410+09:00","status":"DRAFT_CONDITIONAL_ADOPTION","references":[{"url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC5407170/","scope":"tutorial text","finding":"ITS requires prespecified impact model, adequate sequential data, seasonality, autocorrelation, time-varying confounding; no universal minimum"},{"url":"https://academic.oup.com/biomet/article-abstract/70/1/41/240879","scope":"abstract","finding":"propensity score balances observed covariates under assumptions; not unmeasured confounding"},{"url":"https://dspace.mit.edu/entities/publication/89e84a6e-7bb5-4327-bfef-53a86a0c8bab","scope":"repository abstract","finding":"SCM comparative regional case study; prefit and donor diagnostics remain required"},{"url":"https://www.sciencedirect.com/science/article/abs/pii/S0304407620303948","scope":"abstract/introduction/setup excerpt","finding":"Callaway-SantAnna assumes irreversible treatment; cannot directly apply to repeated emergency declarations"}],"daily_source":"data/analysis_ready/H01_EMERGENCY_STAYHOME_CASES_POPULATION_PREF_DAY_CANDIDATE_20261219.csv","blob":"34faafd2ac9012d20260a81941ce08f52af708a9","rows":7755,"windows":[{"date":"2020-04-07","pre_calendar_days":82,"remaining_days_including_start":83,"starts":7,"donors_pre28_post7":40,"post9":40,"post14":0,"post28":0},{"date":"2020-04-16","pre_calendar_days":91,"remaining_days_including_start":74,"starts":40,"donors_pre28_post7":0,"post9":0,"post14":0,"post28":0}],"donor_definition":"upper emergency flag zero throughout 28 days before and k days including start; does not establish absence of other policies or spillovers","weekly_prior_qa":{"events":15,"episodes":88,"marginal_support":54,"pre8_episodes":67,"source":"stage367; not newly recomputed"},"decisions":{"M10":"conditional candidate for short-term mobility; repeated intervention and infection-driven timing require explicit modeling; no single uninterrupted post period assumed","M11":"conditional supplement only; event-specific pre-exposure covariates, joint overlap and balance required; no match fitted","M12":"hold for April 14/28-day windows; short 7/9-day donor candidates only; weekly prefit and spillovers untested","M08":"repeated exposure design required; no direct absorbing-treatment estimator"},"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0,"next":"Finalize approval proposal with explicit primary/secondary method rules; verify joint support and pretrend as design QA before formal analysis."}


## 第370段階：方法論v1.3最終承認案
記録日時JST：2026-12-19T20:36:02.896+09:00
- {"recorded_jst":"2026-12-19T20:36:02.896+09:00","status":"FINAL_PROPOSAL_PENDING_USER_APPROVAL","base_blob":"fdbc7ec6d8490a3b37d8f3a2e8ed77d47e9b9538","methods":[["M01","記述統計","実測値・分母・欠測・分布"],["M02","基準年比較","比較可能な基準期間・同季節・定義"],["M03","Pearson","線形性・外れ値・依存性"],["M04","Spearman","単調性・同順位・依存性"],["M05","時間差相関","事前指定ラグ・共通期間・自己相関"],["M06","偏相関","事前交絡因子・残差関係"],["M07","線形重回帰","モデル適合・共線性・残差・交絡"],["M08","DID","平行トレンドの妥当性・反復介入・波及・比較群"],["M09","固定効果","地域時点調整・残余変動・時間変動交絡"],["M10","ITS","介入時点・事前事後観測・季節性・自己相関・同時介入"],["M11","PSM","事前共変量・共同支持・バランス・適切な推論"],["M12","SCM","非介入ドナー・事前適合・プラセボ・感度分析"]],"rules":["v1.2の共通観測期間・QA・両側5%・95%CI・BH-FDR・依存性対処を維持。SCM等では妥当な推論法がない場合CIやp値を捏造しない。","各関係で対象集団・介入・比較・転帰・期間・推定対象・交絡・媒介・ラグを事前定義。過去の探索結果は事前登録扱いしない。","主分析は設計で選び、副分析は異なる仮定を検討する。結果の一致だけで因果認定しない。不一致・無効・精度不足を記録。","M11は比較設計補助を優先。SMD絶対値0.1は目安であり十分条件ではない。M08は反復介入に対応し既介入比較群を無条件に使用しない。","M09の固定効果だけでは因果識別不可。M10は同時介入・逆因果、M12は事前適合・波及を検査。","政策の総効果推定では介入後媒介を調整しない。個人と集団の推論を区別。","因果断定禁止。証拠表現は記述・関連・調整後関連・仮定付き因果推定・頑健性を別軸で記録し既存L分類は変更しない。","本文は平易な図と実単位の効果量、付録は数式・診断・再現コード。倫理的正当性は統計結果と区別。","全84関係に12手法を機械適用しない。H01優先、既存仮説順序維持。"],"references_stage369":true,"limitations":"PSM/SCM原著全文未精読、H01共同支持・事前推移・測定定義未確定。正式採用と個別適格性を区別。","analysis_permission":"NOT_AUTHORIZED","next":"ユーザーの明示承認後にv1.3正本を確定し参照先を更新。正式分析は別途許可。"}


## 第371段階：正式分析方法論v1.3承認・確定
記録日時JST：2026-12-19T20:37:39.291+09:00
ユーザー明示承認済み。現行方法論：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/METHODOLOGY_V1_3_FINAL_20261219.md
M01–M12。v1.2は履歴保存。H01優先・84関係・分析許可NOT_AUTHORIZED維持。次はH01追加手法適格性と共同支持・事前推移・測定定義の検査。


## 第372段階：H01 v1.3 比較設計QA
記録日時JST：2026-12-19T20:40:03.509+09:00
- {"recorded_jst":"2026-12-19T20:40:03.509+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","rows":5828,"definition":"Four untreated preweeks, two treated or untreated weeks; complete finite mobility, cases, prior cases and ADB tests; policy bounds agree. Euclidean nearest control distance across prior week cases, four-week mean cases, prior week tests per 100k, scaled by control population SD; exploratory thresholds 1 and 2, not propensity scores or proof of joint support. Unweighted regional preweek gaps, no effect estimation.","events":[{"week":"2021-01-04","treated":4,"controls":36,"nearest_le1":0,"nearest_le2":2,"cases_pre_gap":[10.108,13.791,18.828,23.042],"mobility_pre_gap":[3.333,2.909,3.433,3.262]},{"week":"2021-01-11","treated":7,"controls":36,"nearest_le1":4,"nearest_le2":6,"cases_pre_gap":[9.894,11.396,13.475,21.708],"mobility_pre_gap":[0.608,0.851,0.91,0.66]},{"week":"2021-04-05","treated":3,"controls":38,"nearest_le1":1,"nearest_le2":1,"cases_pre_gap":[6.39,12.378,20.108,27.485],"mobility_pre_gap":[1.268,1.419,1.716,1.591]},{"week":"2021-04-12","treated":2,"controls":36,"nearest_le1":1,"nearest_le2":1,"cases_pre_gap":[7.399,15.708,22.179,29.203],"mobility_pre_gap":[0.921,1.44,1.671,1.706]},{"week":"2021-04-19","treated":5,"controls":36,"nearest_le1":4,"nearest_le2":5,"cases_pre_gap":[6.126,5.04,4.54,5.679],"mobility_pre_gap":[2.455,2.299,2.592,2.763]},{"week":"2021-05-03","treated":3,"controls":27,"nearest_le1":3,"nearest_le2":3,"cases_pre_gap":[0.256,0.622,3.189,8.543],"mobility_pre_gap":[0.439,0.354,0.222,0.09]},{"week":"2021-05-10","treated":6,"controls":27,"nearest_le1":3,"nearest_le2":5,"cases_pre_gap":[0.055,3.916,11.494,18.068],"mobility_pre_gap":[0.283,0.508,0.542,0.899]},{"week":"2021-08-02","treated":8,"controls":28,"nearest_le1":4,"nearest_le2":5,"cases_pre_gap":[2.193,2.508,5.987,19.39],"mobility_pre_gap":[0.426,0.321,0.696,1.077]},{"week":"2021-08-16","treated":10,"controls":14,"nearest_le1":6,"nearest_le2":9,"cases_pre_gap":[0.088,0.667,8.333,18.541],"mobility_pre_gap":[0.714,0.708,0.906,1.508]},{"week":"2021-08-23","treated":4,"controls":14,"nearest_le1":3,"nearest_le2":4,"cases_pre_gap":[-0.558,1.223,7.826,31.618],"mobility_pre_gap":[0.551,1.02,1.122,2.066]},{"week":"2022-01-03","treated":3,"controls":44,"nearest_le1":1,"nearest_le2":1,"cases_pre_gap":[0.146,0.052,2.469,7.395],"mobility_pre_gap":[-0.299,-0.236,0.089,-1.035]},{"week":"2022-01-17","treated":13,"controls":13,"nearest_le1":12,"nearest_le2":13,"cases_pre_gap":[0.779,0.878,4.078,29.168],"mobility_pre_gap":[0.912,0.319,1.099,0.901]},{"week":"2022-01-24","treated":18,"controls":12,"nearest_le1":16,"nearest_le2":17,"cases_pre_gap":[1.203,4.838,25.525,79.906],"mobility_pre_gap":[-0.504,0.127,0.044,0.282]},{"week":"2022-01-31","treated":1,"controls":11,"nearest_le1":1,"nearest_le2":1,"cases_pre_gap":[-5.692,37.544,85.667,121.136],"mobility_pre_gap":[-0.974,-0.571,0.273,-0.026]},{"week":"2022-02-07","treated":1,"controls":11,"nearest_le1":1,"nearest_le2":1,"cases_pre_gap":[-24.991,-32.642,-46.338,4.059],"mobility_pre_gap":[-0.714,-0.013,-0.169,-0.156]}],"totals":{"treated":88,"nearest_le1":60,"nearest_le2":74},"decisions":{"M08":"HOLD pretrend and confounding","M09":"conditional association only","M10":"conditional short-term candidate; concurrent shocks and autocorrelation unresolved","M11":"conditional design supplement; no propensity model or balance assessment","M12":"HOLD prefit and unaffected donors unverified"},"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0,"next":"Audit ADB regional testing definition and extend preperiod/donor screening; distinguish infection-driven policy timing from policy effect."}


## 第373段階：H01 観測窓検査
{"recorded_jst":"2026-12-19T20:41:34.219+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","rows":5828,"negative_mobility_valid_rows":0,"definition":"Complete same ADB column, finite mobility including negative, policy bounds agree, all preweeks untreated and all postweeks treated or untreated. Exploratory windows, not final eligibility.","results":[{"pre":4,"post":2,"events":[{"week":"2021-01-04","treated":4,"donors":36},{"week":"2021-01-11","treated":7,"donors":36},{"week":"2021-04-05","treated":3,"donors":38},{"week":"2021-04-12","treated":2,"donors":36},{"week":"2021-04-19","treated":5,"donors":36},{"week":"2021-05-03","treated":3,"donors":27},{"week":"2021-05-10","treated":6,"donors":27},{"week":"2021-08-02","treated":8,"donors":28},{"week":"2021-08-16","treated":10,"donors":14},{"week":"2021-08-23","treated":4,"donors":14},{"week":"2022-01-03","treated":3,"donors":44},{"week":"2022-01-17","treated":13,"donors":13},{"week":"2022-01-24","treated":18,"donors":12},{"week":"2022-01-31","treated":1,"donors":11},{"week":"2022-02-07","treated":1,"donors":11}],"episodes":88},{"pre":4,"post":4,"events":[{"week":"2021-01-04","treated":4,"donors":36},{"week":"2021-01-11","treated":7,"donors":36},{"week":"2021-04-05","treated":3,"donors":36},{"week":"2021-04-12","treated":2,"donors":33},{"week":"2021-04-19","treated":5,"donors":27},{"week":"2021-05-03","treated":3,"donors":27},{"week":"2021-05-10","treated":6,"donors":27},{"week":"2021-08-02","treated":8,"donors":14},{"week":"2021-08-16","treated":10,"donors":14},{"week":"2021-08-23","treated":1,"donors":14},{"week":"2022-01-03","treated":3,"donors":13},{"week":"2022-01-17","treated":13,"donors":11},{"week":"2022-01-24","treated":18,"donors":11},{"week":"2022-01-31","treated":1,"donors":11},{"week":"2022-02-07","treated":1,"donors":11}],"episodes":85},{"pre":4,"post":8,"events":[{"week":"2021-01-04","treated":4,"donors":36},{"week":"2021-04-05","treated":2,"donors":27},{"week":"2021-04-12","treated":2,"donors":27},{"week":"2021-04-19","treated":4,"donors":27},{"week":"2021-05-03","treated":1,"donors":27},{"week":"2021-05-10","treated":1,"donors":27},{"week":"2021-08-02","treated":8,"donors":14},{"week":"2022-01-03","treated":1,"donors":11},{"week":"2022-01-17","treated":9,"donors":11},{"week":"2022-01-24","treated":9,"donors":11}],"episodes":41},{"pre":8,"post":2,"events":[{"week":"2021-04-05","treated":1,"donors":35},{"week":"2021-04-12","treated":1,"donors":34},{"week":"2021-04-19","treated":1,"donors":34},{"week":"2021-05-03","treated":3,"donors":27},{"week":"2021-05-10","treated":6,"donors":27},{"week":"2021-08-02","treated":5,"donors":24},{"week":"2021-08-16","treated":10,"donors":14},{"week":"2021-08-23","treated":4,"donors":14},{"week":"2022-01-03","treated":3,"donors":44},{"week":"2022-01-17","treated":13,"donors":13},{"week":"2022-01-24","treated":18,"donors":12},{"week":"2022-01-31","treated":1,"donors":11},{"week":"2022-02-07","treated":1,"donors":11}],"episodes":67},{"pre":8,"post":4,"events":[{"week":"2021-04-05","treated":1,"donors":34},{"week":"2021-04-12","treated":1,"donors":32},{"week":"2021-04-19","treated":1,"donors":27},{"week":"2021-05-03","treated":3,"donors":27},{"week":"2021-05-10","treated":6,"donors":27},{"week":"2021-08-02","treated":5,"donors":14},{"week":"2021-08-16","treated":10,"donors":14},{"week":"2021-08-23","treated":1,"donors":14},{"week":"2022-01-03","treated":3,"donors":13},{"week":"2022-01-17","treated":13,"donors":11},{"week":"2022-01-24","treated":18,"donors":11},{"week":"2022-01-31","treated":1,"donors":11},{"week":"2022-02-07","treated":1,"donors":11}],"episodes":64},{"pre":8,"post":8,"events":[{"week":"2021-04-12","treated":1,"donors":27},{"week":"2021-05-03","treated":1,"donors":27},{"week":"2021-05-10","treated":1,"donors":27},{"week":"2021-08-02","treated":5,"donors":14},{"week":"2022-01-03","treated":1,"donors":11},{"week":"2022-01-17","treated":9,"donors":11},{"week":"2022-01-24","treated":9,"donors":11}],"episodes":27},{"pre":12,"post":2,"events":[{"week":"2021-04-05","treated":1,"donors":34},{"week":"2021-04-12","treated":1,"donors":33},{"week":"2021-04-19","treated":1,"donors":33},{"week":"2021-05-03","treated":2,"donors":27},{"week":"2021-05-10","treated":5,"donors":27},{"week":"2021-08-02","treated":5,"donors":22},{"week":"2021-08-16","treated":6,"donors":14},{"week":"2021-08-23","treated":4,"donors":14},{"week":"2022-01-03","treated":3,"donors":44},{"week":"2022-01-17","treated":13,"donors":13},{"week":"2022-01-24","treated":18,"donors":12},{"week":"2022-01-31","treated":1,"donors":11},{"week":"2022-02-07","treated":1,"donors":11}],"episodes":61},{"pre":12,"post":4,"events":[{"week":"2021-04-05","treated":1,"donors":33},{"week":"2021-04-12","treated":1,"donors":31},{"week":"2021-04-19","treated":1,"donors":26},{"week":"2021-05-03","treated":2,"donors":27},{"week":"2021-05-10","treated":5,"donors":27},{"week":"2021-08-02","treated":5,"donors":14},{"week":"2021-08-16","treated":6,"donors":14},{"week":"2021-08-23","treated":1,"donors":14},{"week":"2022-01-03","treated":3,"donors":13},{"week":"2022-01-17","treated":13,"donors":11},{"week":"2022-01-24","treated":18,"donors":11},{"week":"2022-01-31","treated":1,"donors":11},{"week":"2022-02-07","treated":1,"donors":11}],"episodes":58},{"pre":12,"post":8,"events":[{"week":"2021-04-12","treated":1,"donors":26},{"week":"2021-05-03","treated":1,"donors":27},{"week":"2021-08-02","treated":5,"donors":14},{"week":"2022-01-03","treated":1,"donors":11},{"week":"2022-01-17","treated":9,"donors":11},{"week":"2022-01-24","treated":9,"donors":11}],"episodes":26}],"definition_audit":"Stage333 official notes: discharge tests included; PCR+antigen switch March21/28 2022 unresolved; all stage372 events precede switch but regional coverage not verified. No new external source.","analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第374段階：H01介入前比較可能性QA
{"recorded_jst":"2026-12-19T20:43:06.415+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","rows":5828,"feature_order":["cases_per100k_mean","cases_per100k_weekly_slope","residential_mean","residential_weekly_slope","ADB_tests_per100k_mean","ADB_tests_per100k_weekly_slope"],"definition":"12 pre weeks only; OLS slope descriptive QA, marginal donor min/max not joint support or parallel trends test; no post outcome estimation; no threshold selected for formal analysis","events":[{"week":"2021-04-12","treated":1,"donors":26,"bounds":[[0.7144071108333333,11.784034380833333],[-1.1283478629020978,1.5101166880769228],[3.1309523809523814,5.642857142857143],[-0.47452547452547444,-0.1488511488511488],[68.47028141624067,438.7056598636452],[-21.565351839370926,17.042855771122788]],"support":[{"code":"47","features":[24.28275913916667,1.234581370524475,5.7976190476190474,-0.30919080919080927,531.1051986555558,1.4493532886573737],"inside":[false,true,false,true,false,true]}],"all6":0,"incidence":0,"mobility":0,"testing":0},{"week":"2021-05-03","treated":1,"donors":27,"bounds":[[1.0152101041666666,19.690741320833336],[0.20760397132867128,4.877893771923076],[2.7261904761904763,5.095238095238095],[-0.21078921078921067,0.040959040959040835],[70.73883732624239,473.369243278843],[-2.459144607253803,42.71473996295269]],"support":[{"code":"01","features":[10.605605136666666,1.288691192377622,4.166666666666667,-0.24575424575424573,288.75512577450183,8.177339969805578],"inside":[true,true,true,false,true,true]}],"all6":0,"incidence":1,"mobility":0,"testing":1},{"week":"2021-08-02","treated":5,"donors":14,"bounds":[[3.6752226791666662,13.754375615],[-2.476058176923077,1.4887714954545452],[1.595238095238095,5.404761904761905],[-0.15684315684315692,0.1838161838161838],[133.58159607071076,328.1543141689899],[-33.817708919934326,35.75091002113635]],"support":[{"code":"07","features":[9.074067941666664,0.19354906958041945,3.8690476190476186,0.0664335664335664,573.2621757158994,-44.32833301338883],"inside":[true,true,true,true,false,false]},{"code":"08","features":[11.969544056666669,0.9031597761538465,5.071428571428571,0.09490509490509479,402.0872593788508,-21.851782794973502],"inside":[true,true,true,true,false,true]},{"code":"09","features":[12.087911515,0.8649626025874129,4.726190476190476,0.09240759240759235,249.20528596086447,-4.735729393663614],"inside":[true,true,true,true,true,true]},{"code":"22","features":[9.593186966666668,-0.12124769741258769,4.6190476190476195,0.026973026973027,201.90505493733815,-7.1375253317794005],"inside":[true,true,true,true,true,true]},{"code":"25","features":[11.254802345,-1.247627778391608,4.726190476190477,-0.009490509490509419,162.12232605392805,-9.484499587008683],"inside":[true,true,true,true,true,true]}],"all6":3,"incidence":5,"mobility":5,"testing":3},{"week":"2022-01-03","treated":1,"donors":11,"bounds":[[0.041790890000000004,1.3874750158333333],[-0.32875980748251754,0.022310053566433573],[3.0714285714285716,4.535714285714286],[0.18531468531468528,0.497002997002997],[60.89816625420193,201.59342652320603],[-42.44460237043478,-1.1088392208224167]],"support":[{"code":"34","features":[1.4450364483333333,-0.20327704216783216,4.214285714285714,0.2517482517482518,361.93666063468874,-27.877634969226282],"inside":[false,true,true,true,false,true]}],"all6":0,"incidence":0,"mobility":1,"testing":0},{"week":"2022-01-17","treated":9,"donors":11,"bounds":[[0.9029385883333333,11.730168546666668],[0.3843117701398601,4.815401495559441],[3.9523809523809526,5.285714285714286],[0.4485514485514485,0.7107892107892108],[78.8454588440889,320.4355098588688],[2.727167635158453,84.69770988543526]],"support":[{"code":"10","features":[11.004118251666668,3.7616721255944054,4.976190476190475,0.5554445554445554,202.0029737405076,13.081991508885816],"inside":[true,true,true,true,true,true]},{"code":"11","features":[8.292038855833335,3.348421592762238,6.7023809523809526,0.48001998001998,236.27971400511674,3.5958823395356223],"inside":[true,true,false,true,true,true]},{"code":"12","features":[8.023914756666668,3.2824030244755247,7.226190476190477,0.4420579420579422,193.13325705580374,10.357040589663143],"inside":[true,true,false,false,true,true]},{"code":"13","features":[15.64220721,6.497538153916083,9.190476190476192,0.39760239760239763,414.13450297932224,15.335215208348284],"inside":[false,false,false,false,false,true]},{"code":"14","features":[8.272024555833333,3.252548117867133,8.083333333333334,0.42007992007992023,182.82667779193557,3.973530009757776],"inside":[true,true,false,false,true,true]},{"code":"21","features":[6.922592086666666,2.4151046420979023,5.119047619047619,0.5944055944055944,206.1175477732551,10.971802226588261],"inside":[true,true,true,true,true,true]},{"code":"23","features":[9.931042760833334,4.031897426328671,5.3809523809523805,0.5164835164835165,137.15315386836286,7.5734968137904835],"inside":[true,true,false,true,true,true]},{"code":"37","features":[4.1924681725,1.8424164591258743,4.928571428571428,0.4475524475524478,261.8123737536843,30.405739446046116],"inside":[true,true,true,false,true,true]},{"code":"43","features":[10.077352896666666,4.53817635013986,4.273809523809524,0.46103896103896097,115.81708633442702,12.259768428232801],"inside":[true,true,true,true,true,true]}],"all6":3,"incidence":8,"mobility":3,"testing":8},{"week":"2022-01-24","treated":9,"donors":11,"bounds":[[2.2158358983333333,34.1190632025],[0.9144933044055945,14.279066214790209],[4.214285714285714,5.511904761904762],[0.4295704295704295,0.6398601398601399],[90.88871338674694,525.0100364356323],[9.13105334042704,179.16271487003633]],"support":[{"code":"01","features":[20.526347004166666,8.270615552412588,4.642857142857143,0.3746253746253747,326.6194742583682,29.31016027254716],"inside":[true,true,true,false,true,true]},{"code":"02","features":[13.429053576666668,5.767191506923077,3.7261904761904763,0.49900099900099903,121.70261099158506,17.99213900449563],"inside":[true,true,false,true,true,true]},{"code":"08","features":[14.390815699166666,6.0535128005244765,5.535714285714286,0.4670329670329671,285.3776479059233,32.34700959707501],"inside":[true,true,false,true,true,true]},{"code":"09","features":[18.055282520833334,7.387389236048952,5.476190476190475,0.46053946053946054,254.60194470816987,29.265524716403906],"inside":[true,true,true,true,true,true]},{"code":"17","features":[13.0959827075,5.51026028444056,5.166666666666666,0.5504495504495505,395.29761066162604,58.19384560448414],"inside":[true,true,true,true,true,true]},{"code":"22","features":[23.14828778,9.827839304055946,5.154761904761904,0.4340659340659341,192.91423277550325,21.785609540761552],"inside":[true,true,true,true,true,true]},{"code":"26","features":[45.19857820083333,18.89084206758741,5.476190476190477,0.4865134865134866,306.4149460494411,60.57508944481733],"inside":[false,false,true,true,true,true]},{"code":"27","features":[57.13370921166668,23.816498284895108,5.726190476190475,0.40009990009990004,541.0155425730038,49.379055374990834],"inside":[false,false,false,false,false,true]},{"code":"28","features":[34.009735551666665,14.404346643356643,5.357142857142858,0.41658341658341674,219.19696752937406,31.287315866870948],"inside":[true,false,true,false,true,true]}],"all6":3,"incidence":6,"mobility":4,"testing":8}],"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第375段階：H01週別介入前QA
{"recorded_jst":"2026-12-19T20:45:46.549+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","definition":"Preperiod only; equal-weight donor mean, weekly marginal min/max coverage, RMSE and descriptive gap slope; no fitted SCM, matching or causal estimates; no eligibility threshold imposed.","metric_order":["cases_per100k","residential","ADB_tests_per100k"],"events":[{"week":"2021-08-02","code":"09","donors":14,"stats":[{"inside":10,"mean_gap":5.621666972738095,"rmse":8.839082739907681,"gap_slope":1.2639763734515483,"weekly_treated":[12.75151053,12.2830877,12.90765148,8.2754701,9.52459766,6.24563781,8.74389294,8.37956406,6.34973178,8.06728217,12.07489977,39.45161218],"weekly_donor_mean":[16.126560693571427,12.499117610714288,7.455382679285715,3.9814831378571425,2.4894439957142858,1.9827229342857144,3.3437846571428573,3.158946042142856,2.882925342142857,4.6478549678571435,5.8758170778571435,13.15089536857143]},{"inside":11,"mean_gap":1.2219387755102042,"rmse":1.2745812944067731,"gap_slope":0.0653275296132439,"weekly_treated":[4.571428571428571,5.285714285714286,4.285714285714286,4.714285714285714,4,4.142857142857143,4,4.428571428571429,4.714285714285714,3.5714285714285716,7.428571428571429,5.571428571428571],"weekly_donor_mean":[3.6734693877551026,4.295918367346938,3.2551020408163263,3.5204081632653064,3.2448979591836733,2.9285714285714284,2.653061224489796,2.7142857142857144,3.612244897959183,2.7040816326530615,5.928571428571429,3.520408163265306]},{"inside":12,"mean_gap":17.776300609118703,"rmse":44.3827892764452,"gap_slope":5.428465075985442,"weekly_treated":[345.90424084012153,261.8483652823731,285.58178896926677,236.6576261059333,222.96926990055385,215.8388333981318,232.389773600834,242.1225591917312,208.70839689570983,213.70490714558215,198.03876563296157,326.6989045671747],"weekly_donor_mean":[384.8988982475459,338.2978452555511,269.08996571162794,199.4145273617245,186.3854637199258,170.59770908457452,182.2786704882419,172.94730671628872,175.59731736071512,212.73311981544637,210.07532723174322,274.83167322756424]}]},{"week":"2021-08-02","code":"22","donors":14,"stats":[{"inside":12,"mean_gap":3.126942424404762,"rmse":3.6819874166848408,"gap_slope":0.27776607345154836,"weekly_treated":[17.62947337,13.02806995,11.75298225,7.70596478,6.2091227,4.79543851,5.93192972,4.24105256,5.46070166,6.56947357,10.47789455,21.31613998],"weekly_donor_mean":[16.126560693571427,12.499117610714288,7.455382679285715,3.9814831378571425,2.4894439957142858,1.9827229342857144,3.3437846571428573,3.158946042142856,2.882925342142857,4.6478549678571435,5.8758170778571435,13.15089536857143]},{"inside":10,"mean_gap":1.1147959183673468,"rmse":1.2484858245445059,"gap_slope":-0.00010703582132154232,"weekly_treated":[4.428571428571429,5.428571428571429,4.428571428571429,4.857142857142857,3.857142857142857,4.285714285714286,3.7142857142857144,5.428571428571429,4.142857142857143,3.7142857142857144,6.428571428571429,4.714285714285714],"weekly_donor_mean":[3.6734693877551026,4.295918367346938,3.2551020408163263,3.5204081632653064,3.2448979591836733,2.9285714285714284,2.653061224489796,2.7142857142857144,3.612244897959183,2.7040816326530615,5.928571428571429,3.520408163265306]},{"inside":12,"mean_gap":-29.52393041440756,"rmse":51.14135300954738,"gap_slope":3.026669137869663,"weekly_treated":[280.9073634928533,243.34771502898747,223.14034696245005,209.19754018951684,207.64525951499544,186.93894408879044,166.8978918088089,166.87017251104962,191.34631243252085,174.10490922622967,141.72876944335493,230.73543454850113],"weekly_donor_mean":[384.8988982475459,338.2978452555511,269.08996571162794,199.4145273617245,186.3854637199258,170.59770908457452,182.2786704882419,172.94730671628872,175.59731736071512,212.73311981544637,210.07532723174322,274.83167322756424]}]},{"week":"2021-08-02","code":"25","donors":14,"stats":[{"inside":9,"mean_gap":4.7885578027380955,"rmse":6.612931272747839,"gap_slope":-0.8486140075274727,"weekly_treated":[24.45925549,20.20547193,20.13457553,15.52631001,7.7986032,6.38067534,3.26123407,2.12689178,3.8993016,4.39557635,6.52246813,20.34726471],"weekly_donor_mean":[16.126560693571427,12.499117610714288,7.455382679285715,3.9814831378571425,2.4894439957142858,1.9827229342857144,3.3437846571428573,3.158946042142856,2.882925342142857,4.6478549678571435,5.8758170778571435,13.15089536857143]},{"inside":12,"mean_gap":1.2219387755102042,"rmse":1.2401877827565797,"gap_slope":-0.036570572284857994,"weekly_treated":[5,5.428571428571429,4.571428571428571,5,4.428571428571429,4.428571428571429,4.142857142857143,4,4.714285714285714,3.7142857142857144,7,4.285714285714286],"weekly_donor_mean":[3.6734693877551026,4.295918367346938,3.2551020408163263,3.5204081632653064,3.2448979591836733,2.9285714285714284,2.653061224489796,2.7142857142857144,3.612244897959183,2.7040816326530615,5.928571428571429,3.520408163265306]},{"inside":12,"mean_gap":-69.30665929781773,"rmse":88.15551884843156,"gap_slope":0.6796948826403791,"weekly_treated":[208.64808377684935,201.06216975574065,233.60361401451533,221.69302003744747,148.88242471334814,168.0244507479215,122.43807022854871,109.03865200434736,124.21048004656475,151.22200567312933,100.88556684147353,155.75937480725042],"weekly_donor_mean":[384.8988982475459,338.2978452555511,269.08996571162794,199.4145273617245,186.3854637199258,170.59770908457452,182.2786704882419,172.94730671628872,175.59731736071512,212.73311981544637,210.07532723174322,274.83167322756424]}]},{"week":"2022-01-17","code":"10","donors":11,"stats":[{"inside":5,"mean_gap":5.930820181136364,"rmse":10.210905576686397,"gap_slope":1.7027679008169108,"weekly_treated":[2.43962955,1.09004725,0.77860518,1.19386127,0.83051219,4.61972404,4.04874691,8.04558681,5.45023623,5.86549232,20.01825163,77.66872564],"weekly_donor_mean":[1.2750728354545455,0.5584102727272727,0.42909324000000004,0.14304785727272729,0.07050135818181819,0.16936550727272726,0.08577777636363636,0.11564171818181818,0.20093943363636366,0.6724748381818183,11.449316293636363,45.70993571545455]},{"inside":10,"mean_gap":0.36580086580086557,"rmse":0.47481106781632054,"gap_slope":-0.01335028607755889,"weekly_treated":[2.857142857142857,4.285714285714286,3.142857142857143,2.7142857142857144,4.571428571428571,3.2857142857142856,3,3.142857142857143,3.4285714285714284,12.714285714285714,9.714285714285714,6.857142857142857],"weekly_donor_mean":[2.3766233766233764,3.9740259740259742,2.831168831168831,1.9610389610389611,4.636363636363636,2.7532467532467533,2.5324675324675323,2.896103896103896,3.064935064935065,12.324675324675326,8.831168831168831,7.142857142857142]},{"inside":10,"mean_gap":32.73898688791625,"rmse":92.80758549672466,"gap_slope":-10.258637798344559,"weekly_treated":[177.47007301240268,147.26019220128293,167.65964780054418,163.8704359462285,138.95507032881017,190.6544539849532,202.38543862982098,221.74675399502314,208.71809405758148,152.76233544179615,269.5930597819213,382.9601297057265],"weekly_donor_mean":[136.80422514337081,113.91737924156263,122.07280919735341,113.93120451259564,103.15653217237978,106.04442178108799,110.84301146318127,111.4981397888377,117.90227015674805,87.88449870283985,291.54227322706737,615.5710768440717]}]},{"week":"2022-01-17","code":"21","donors":11,"stats":[{"inside":9,"mean_gap":1.8492940161363638,"rmse":3.9881436455975843,"gap_slope":0.3562004173204068,"weekly_treated":[2.90676772,4.07967399,1.27489812,0.30597555,0.66294702,0.4079674,0.4079674,0.35697147,0,0.35697147,13.56794224,58.74302266],"weekly_donor_mean":[1.2750728354545455,0.5584102727272727,0.42909324000000004,0.14304785727272729,0.07050135818181819,0.16936550727272726,0.08577777636363636,0.11564171818181818,0.20093943363636366,0.6724748381818183,11.449316293636363,45.70993571545455]},{"inside":11,"mean_gap":0.5086580086580086,"rmse":0.6318418729958512,"gap_slope":0.025610752883480106,"weekly_treated":[3,4.428571428571429,3.142857142857143,2.5714285714285716,4.571428571428571,3.142857142857143,3.142857142857143,3.142857142857143,3.4285714285714284,13.714285714285714,9.857142857142858,7.285714285714286],"weekly_donor_mean":[2.3766233766233764,3.9740259740259742,2.831168831168831,1.9610389610389611,4.636363636363636,2.7532467532467533,2.5324675324675323,2.896103896103896,3.064935064935065,12.324675324675326,8.831168831168831,7.142857142857142]},{"inside":10,"mean_gap":36.853560920663746,"rmse":60.57839532588179,"gap_slope":-12.368827080642113,"weekly_treated":[226.37091070052594,196.7422783245391,186.33910964174854,185.82915039259214,160.4331797846034,165.2777926515892,151.71287662402898,156.2005180166053,158.08736723848398,101.58388243195486,238.10710759737952,546.7263998750104],"weekly_donor_mean":[136.80422514337081,113.91737924156263,122.07280919735341,113.93120451259564,103.15653217237978,106.04442178108799,110.84301146318127,111.4981397888377,117.90227015674805,87.88449870283985,291.54227322706737,615.5710768440717]}]},{"week":"2022-01-17","code":"43","donors":11,"stats":[{"inside":11,"mean_gap":5.004054826136363,"rmse":18.511704801706,"gap_slope":2.4792721253623644,"weekly_treated":[0.34716938,0.05786156,0.11572313,0,0,0,0,0,0.05786156,0,10.53350148,109.81611765],"weekly_donor_mean":[1.2750728354545455,0.5584102727272727,0.42909324000000004,0.14304785727272729,0.07050135818181819,0.16936550727272726,0.08577777636363636,0.11564171818181818,0.20093943363636366,0.6724748381818183,11.449316293636363,45.70993571545455]},{"inside":12,"mean_gap":-0.33658008658008653,"rmse":0.7247269140196358,"gap_slope":-0.1077558804831532,"weekly_treated":[2.4285714285714284,4.285714285714286,3,2,4.285714285714286,2.857142857142857,2.142857142857143,2.4285714285714284,2.5714285714285716,10.285714285714286,7.714285714285714,7.285714285714286],"weekly_donor_mean":[2.3766233766233764,3.9740259740259742,2.831168831168831,1.9610389610389611,4.636363636363636,2.7532467532467533,2.5324675324675323,2.896103896103896,3.064935064935065,12.324675324675326,8.831168831168831,7.142857142857142]},{"inside":12,"mean_gap":-53.44690051816434,"rmse":88.77252076698714,"gap_slope":-11.080860878997573,"weekly_treated":[90.7269321856685,86.73448427698793,88.58605432159342,88.99108526885087,83.32065200724658,90.90051687735026,86.85020740477577,92.98353317753143,83.3785135711405,79.15461940688425,172.95893040148934,345.2195071136053],"weekly_donor_mean":[136.80422514337081,113.91737924156263,122.07280919735341,113.93120451259564,103.15653217237978,106.04442178108799,110.84301146318127,111.4981397888377,117.90227015674805,87.88449870283985,291.54227322706737,615.5710768440717]}]},{"week":"2022-01-24","code":"09","donors":11,"stats":[{"inside":9,"mean_gap":4.312643436439395,"rmse":9.502763573541985,"gap_slope":1.6459828847393523,"weekly_treated":[0.46842284,0.52046982,0.67661076,0.05204698,0.62456378,0.5725168,0.5725168,2.34211418,4.42399345,15.03545906,55.00777705,136.36689873],"weekly_donor_mean":[0.5584102727272727,0.42909324000000004,0.14304785727272729,0.07050135818181819,0.16936550727272726,0.08577777636363636,0.11564171818181818,0.20093943363636366,0.6724748381818183,11.449316293636363,45.70993571545455,105.30716500181816]},{"inside":9,"mean_gap":0.5984848484848485,"rmse":0.6752101967572125,"gap_slope":-0.04418308963763507,"weekly_treated":[4.857142857142857,3.5714285714285716,2.857142857142857,5.285714285714286,3.4285714285714284,3.142857142857143,3.142857142857143,3.4285714285714284,13,10,7.142857142857143,5.857142857142857],"weekly_donor_mean":[3.9740259740259742,2.831168831168831,1.9610389610389611,4.636363636363636,2.7532467532467533,2.5324675324675323,2.896103896103896,3.064935064935065,12.324675324675326,8.831168831168831,7.142857142857142,5.584415584415583]},{"inside":11,"mean_gap":21.39949386490892,"rmse":126.92460955570235,"gap_slope":-20.8612688067254,"weekly_treated":[174.40943590960688,138.86134736103585,184.09017451873456,187.5252753155218,182.11238921149342,181.48782543025936,270.1238353837242,212.8721554372701,179.82232201363527,304.7954732266672,439.7478862606813,599.3752164294085],"weekly_donor_mean":[113.91737924156263,122.07280919735341,113.93120451259564,103.15653217237978,106.04442178108799,110.84301146318127,111.4981397888377,117.90227015674805,87.88449870283985,291.54227322706737,615.5710768440717,904.065793031406]}]},{"week":"2022-01-24","code":"17","donors":11,"stats":[{"inside":11,"mean_gap":-0.6466563768939387,"rmse":4.838674802546687,"gap_slope":-0.23114606686903966,"weekly_treated":[0,0.35551163,0.08887791,0.08887791,0,0,0.17775582,4.79940701,2.66633723,5.54741835,32.12134172,111.30626491],"weekly_donor_mean":[0.5584102727272727,0.42909324000000004,0.14304785727272729,0.07050135818181819,0.16936550727272726,0.08577777636363636,0.11564171818181818,0.20093943363636366,0.6724748381818183,11.449316293636363,45.70993571545455,105.30716500181816]},{"inside":12,"mean_gap":0.28896103896103903,"rmse":0.4305183378697628,"gap_slope":0.04572700027245485,"weekly_treated":[3.5714285714285716,3.4285714285714284,1.7142857142857142,5.285714285714286,3,2.5714285714285716,3.2857142857142856,3.4285714285714284,12.857142857142858,9.142857142857142,7.571428571428571,6.142857142857143],"weekly_donor_mean":[3.9740259740259742,2.831168831168831,1.9610389610389611,4.636363636363636,2.7532467532467533,2.5324675324675323,2.896103896103896,3.064935064935065,12.324675324675326,8.831168831168831,7.142857142857142,5.584415584415583]},{"inside":3,"mean_gap":162.09515981836506,"rmse":166.97801599908632,"gap_slope":8.067052081354838,"weekly_treated":[226.638664200601,261.38992604469314,254.45744925738063,230.54929213190545,271.0776179654247,250.19130969595756,250.19130969595756,364.6660545941435,224.77222814247838,469.6515952854102,804.5546094125373,1135.4312715130227],"weekly_donor_mean":[113.91737924156263,122.07280919735341,113.93120451259564,103.15653217237978,106.04442178108799,110.84301146318127,111.4981397888377,117.90227015674805,87.88449870283985,291.54227322706737,615.5710768440717,904.065793031406]}]},{"week":"2022-01-24","code":"22","donors":11,"stats":[{"inside":11,"mean_gap":9.405648695606063,"rmse":25.702778486252985,"gap_slope":4.086432952746346,"weekly_treated":[0.36035087,0.47122806,0.13859649,0.13859649,0.41578947,1.2196491,0.60982455,0.41578947,0.63754385,11.89181132,70.73673679,190.7435369],"weekly_donor_mean":[0.5584102727272727,0.42909324000000004,0.14304785727272729,0.07050135818181819,0.16936550727272726,0.08577777636363636,0.11564171818181818,0.20093943363636366,0.6724748381818183,11.449316293636363,45.70993571545455,105.30716500181816]},{"inside":10,"mean_gap":0.27705627705627695,"rmse":0.5032083493236498,"gap_slope":-0.07065661611116159,"weekly_treated":[4.714285714285714,3.4285714285714284,2.7142857142857144,4.714285714285714,3.142857142857143,3,2.857142857142857,3.2857142857142856,12.142857142857142,9.714285714285714,6.571428571428571,5.571428571428571],"weekly_donor_mean":[3.9740259740259742,2.831168831168831,1.9610389610389611,4.636363636363636,2.7532467532467533,2.5324675324675323,2.896103896103896,3.064935064935065,12.324675324675326,8.831168831168831,7.142857142857142,5.584415584415583]},{"inside":12,"mean_gap":-40.288218067757704,"rmse":133.99425803772908,"gap_slope":-28.341183982367756,"weekly_treated":[144.86105009015702,157.47333057064333,151.98490961429982,123.18455924237615,139.8161378979625,147.74385705712533,152.7333306538012,132.60912048054175,82.381752940671,189.1523790461818,310.7224219544052,582.3079437578738],"weekly_donor_mean":[113.91737924156263,122.07280919735341,113.93120451259564,103.15653217237978,106.04442178108799,110.84301146318127,111.4981397888377,117.90227015674805,87.88449870283985,291.54227322706737,615.5710768440717,904.065793031406]}]}],"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第376段階：H01個別比較地域QA
{"recorded_jst":"2026-12-19T20:47:32.739+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","definition":"12 pre weeks; same 20-week donor eligibility as stage375; per metric RMSE divided by pooled donor preperiod SD, equal-weight RMS of normalized RMSE for exploratory design ranking only; not propensity score, SCM weights, causal estimate or eligibility threshold. No post outcome used for ranking.","metric_order":["cases_per100k","residential","ADB_tests_per100k"],"events":[{"week":"2021-08-02","code":"09","scales":[7.072956043653097,1.4055047265157241,123.56730352213717],"pairs":[{"code":"30","rmse":[7.412368411282843,0.8796644381862461,71.69977264397782],"normalized":[1.0479873429913815,0.6258708502296914,0.5802487438040821],"diagnostic_distance":0.7803162600133332},{"code":"29","rmse":[8.592639685773495,1.0109939878839116,54.52523316490027],"normalized":[1.214858346742319,0.7193102725383123,0.44125939152772753],"diagnostic_distance":0.8540097426142246},{"code":"15","rmse":[8.708172950329313,1.6756560295155152,60.94203091379495],"normalized":[1.231192855799461,1.1922094589247678,0.49318896809039087],"diagnostic_distance":1.0296333652272192},{"code":"36","rmse":[11.290263594953172,0.5486532677049007,91.38302086484023],"normalized":[1.5962581310093773,0.39036031494893925,0.7395404630519343],"diagnostic_distance":1.0404071787512899},{"code":"18","rmse":[8.289386827357019,0.9422075684480657,154.66835772406046],"normalized":[1.1719833653986136,0.670369548157848,1.2516932336906705],"diagnostic_distance":1.06296382678111},{"code":"20","rmse":[10.230526493073086,1.4136121532187995,73.97061849753051],"normalized":[1.4464286827080495,1.0057683382703193,0.5986261445308517],"diagnostic_distance":1.0742561993217221},{"code":"35","rmse":[11.838842865807978,0.8144110179279558,99.52312206404784],"normalized":[1.6738182441316796,0.5794438130043845,0.8054163134361688],"diagnostic_distance":1.1234052526086669},{"code":"32","rmse":[10.13927432758857,1.3008369885378794,139.89414631608184],"normalized":[1.4335271228904396,0.9255301415902611,1.1321291500952735],"diagnostic_distance":1.1822749916368973},{"code":"03","rmse":[9.749749596202015,2.221570199129405,75.32042426483721],"normalized":[1.378454713422252,1.5806209379577998,0.6095497928490728],"diagnostic_distance":1.2609587485228537},{"code":"31","rmse":[7.928041463031084,1.281076290696629,213.66648883933075],"normalized":[1.1208950563386149,0.9114706386455521,1.7291506956049443],"diagnostic_distance":1.3009159056280746},{"code":"06","rmse":[11.579727413222113,2.2027348493013252,69.34286416149651],"normalized":[1.6371835681932674,1.567219809186947,0.5611748592464323],"diagnostic_distance":1.3480189401389808},{"code":"44","rmse":[13.965637836434388,0.9888837932045328,143.0298774959206],"normalized":[1.9745121771209684,0.7035791303640768,1.1575058564768042],"diagnostic_distance":1.382454548747861},{"code":"05","rmse":[12.349873916357973,2.72085670782013,101.55251890086423],"normalized":[1.7460696546304864,1.9358573873779785,0.8218397262563153],"diagnostic_distance":1.578155421025907},{"code":"02","rmse":[10.445513090437005,3.154469887652891,107.08994545114315],"normalized":[1.476824262157018,2.2443680395674575,0.8666527665383417],"diagnostic_distance":1.6298552917438258}],"best_by_metric":["30","36","29"]},{"week":"2021-08-02","code":"22","scales":[7.072956043653097,1.4055047265157241,123.56730352213717],"pairs":[{"code":"30","rmse":[4.045163561945859,0.7307623453915623,104.30507328950851],"normalized":[0.5719197937863305,0.5199287712131268,0.8441154764765275],"diagnostic_distance":0.6607947526241881},{"code":"35","rmse":[6.8266106037872625,0.7770080415276533,55.067863140243524],"normalized":[0.9651707944534885,0.5528320373947605,0.4456507633540622],"diagnostic_distance":0.691805012729762},{"code":"36","rmse":[6.627458339402894,0.5376947519350579,84.06683420653943],"normalized":[0.9370139300314231,0.38256346050718343,0.6803323517655202],"diagnostic_distance":0.7040838054396099},{"code":"20","rmse":[5.410349219086543,1.3119026013291346,54.3483906032953],"normalized":[0.7649346589593907,0.9334031942968765,0.43982824787917096],"diagnostic_distance":0.741578371500813},{"code":"29","rmse":[6.917631216853517,0.9845749108635871,71.5355324914596],"normalized":[0.9780396165562261,0.7005134115090236,0.578919588373505],"diagnostic_distance":0.7708065950807653},{"code":"32","rmse":[5.839483420112298,1.3590212564600321,106.25172686603766],"normalized":[0.8256071979059374,0.9669275604850327,0.8598692683052891],"diagnostic_distance":0.8861811912236126},{"code":"15","rmse":[4.051282640104933,1.694328273776876,96.0068020741587],"normalized":[0.5727849310954426,1.2054945400127905,0.7769595947924769],"diagnostic_distance":0.8916213462434134},{"code":"03","rmse":[4.915312643919211,2.184904923288316,56.11626560884599],"normalized":[0.6949446049972214,1.5545340275765145,0.4541352284084821],"diagnostic_distance":1.0174744636582005},{"code":"06","rmse":[6.6878668381000335,2.182958112848018,47.69033254436745],"normalized":[0.9455547011495112,1.5531488949593342,0.3859462105671319],"diagnostic_distance":1.0732038731807472},{"code":"44","rmse":[9.833400690850244,0.8728715609439694,154.9239881427289],"normalized":[1.3902816064683772,0.621037798362896,1.2537619882186242],"diagnostic_distance":1.1387844419060238},{"code":"18","rmse":[7.044092161952507,1.021037221066265,195.4732579667706],"normalized":[0.9959191204466072,0.7264559142376119,1.5819173227467203],"diagnostic_distance":1.157879600218736},{"code":"05","rmse":[7.968903620488231,2.6764277135993138,62.72926096750948],"normalized":[1.1266722953324602,1.9042466831358402,0.5076525842960674],"diagnostic_distance":1.3106305146310355},{"code":"02","rmse":[5.41714872589467,3.077237032648288,78.96972843210666],"normalized":[0.7658959977215944,2.1894177761157896,0.6390827199523633],"diagnostic_distance":1.3890732642832386},{"code":"31","rmse":[7.106092513664725,1.4742691028964496,243.09896636401626],"normalized":[1.004684953477318,1.0489250410072928,1.967340545878829],"diagnostic_distance":1.4118621770383821}],"best_by_metric":["30","36","06"]},{"week":"2021-08-02","code":"25","scales":[7.072956043653097,1.4055047265157241,123.56730352213717],"pairs":[{"code":"35","rmse":[5.684394825317464,0.5654448612875199,43.55481159164252],"normalized":[0.8036802137938274,0.40230733530812784,0.3524784498015662],"diagnostic_distance":0.5573730455332209},{"code":"29","rmse":[6.324780983238239,0.7813732895915205,113.11895219606161],"normalized":[0.8942203152688569,0.5559378597954355,0.9154440452428929],"diagnostic_distance":0.805550469381887},{"code":"20","rmse":[7.515069851709244,1.3621461657512195,68.44166643543065],"normalized":[1.0625076425369386,0.969150896509618,0.5538816862113469],"diagnostic_distance":0.8897491918091534},{"code":"36","rmse":[9.685291609207603,0.4185332340773083,111.64000942399542],"normalized":[1.3693414110637208,0.29778144902782433,0.903475322693232],"diagnostic_distance":0.9626417385082802},{"code":"30","rmse":[7.685453344043725,0.7570530045516498,141.7850263764374],"normalized":[1.0865970743505824,0.5386342644527423,1.1474315804830726],"diagnostic_distance":0.9639189635233302},{"code":"32","rmse":[9.19137659468525,1.289016922251349,87.66838210620146],"normalized":[1.299509927385045,0.9171203041393174,0.7094787990618863],"diagnostic_distance":1.0055174240086835},{"code":"44","rmse":[7.497931014673083,0.6611163512816582,182.68139137298752],"normalized":[1.0600844920281014,0.47037646961215107,1.4783958714471748],"diagnostic_distance":1.084848300626301},{"code":"15","rmse":[7.330663373952757,1.6998399284382413,132.6136268059556],"normalized":[1.0364355905379778,1.209416017157182,1.073209684325577],"diagnostic_distance":1.108852990319329},{"code":"03","rmse":[7.658396994448623,2.2177392423228603,75.64115377260468],"normalized":[1.0827717501964218,1.5778952574714442,0.6121453784014436],"diagnostic_distance":1.1600100676104128},{"code":"06","rmse":[8.382976930129212,2.2211874007808876,62.84734624000427],"normalized":[1.1852154712104652,1.5803485814574656,0.5086082195582193],"diagnostic_distance":1.1776982739102364},{"code":"02","rmse":[6.294356907447633,3.1571644041497002,67.94083760940116],"normalized":[0.8899188498556925,2.2462851562060395,0.5498286008744174],"diagnostic_distance":1.4306250443610988},{"code":"05","rmse":[11.036784712650029,2.738923270241814,62.77836951295744],"normalized":[1.560420373678678,1.9487115329961662,0.5080500077571949],"diagnostic_distance":1.4708844495524747},{"code":"18","rmse":[11.100906031260198,0.989743318610787,236.0043768439734],"normalized":[1.5694860766484722,0.7041906725311281,1.9099257660963125],"diagnostic_distance":1.4840246493990412},{"code":"31","rmse":[11.217063722520512,1.3683745757620012,272.26567991786396],"normalized":[1.5859088694020829,0.9735823366131472,2.203379633262673],"diagnostic_distance":1.665117745235059}],"best_by_metric":["35","36","35"]},{"week":"2022-01-17","code":"10","scales":[15.918937933537551,3.1264868279443463,225.27285556820425],"pairs":[{"code":"25","rmse":[7.640419763941554,0.5729147340721891,92.7830485974286],"normalized":[0.47995788386390664,0.18324552943946942,0.4118696341083906],"diagnostic_distance":0.3801644774932951},{"code":"29","rmse":[7.836590865537938,0.4965869908241474,102.23126053602037],"normalized":[0.49228101134988655,0.1588322670627247,0.4538108254461601],"diagnostic_distance":0.39728769948576603},{"code":"38","rmse":[5.083916892955414,1.205147689032739,118.06803725184417],"normalized":[0.31936281893811314,0.385463862588898,0.5241112470210489],"diagnostic_distance":0.4184366135732746},{"code":"19","rmse":[6.215769157630857,0.5265081997022849,137.7221516656874],"normalized":[0.39046381005956793,0.16840250053075137,0.6113570643844848],"diagnostic_distance":0.4299530398094111},{"code":"04","rmse":[18.083414231564007,0.484452141651805,46.936290589906534],"normalized":[1.1359686372962357,0.15495096199408284,0.20835306797847186],"diagnostic_distance":0.6727668111313657},{"code":"36","rmse":[17.159214777542534,0.7284313590846831,108.32197801380349],"normalized":[1.0779120346585436,0.2329871831136497,0.48084789328294203],"diagnostic_distance":0.6945963044415555},{"code":"16","rmse":[18.28134911255061,0.6636838030841121,91.27241017084684],"normalized":[1.148402562336524,0.2122778183973613,0.40516381763187154],"diagnostic_distance":0.7136871481918553},{"code":"05","rmse":[18.785036559876765,1.186660551845439,99.51415168819841],"normalized":[1.1800433319298897,0.37955079203889175,0.4417494128939526],"diagnostic_distance":0.7597595261576078},{"code":"31","rmse":[12.432021335316719,0.7659860924831151,257.197393394318],"normalized":[0.7809579625990816,0.24499898276774387,1.1417149782453402],"diagnostic_distance":0.8110554712747038},{"code":"03","rmse":[21.23965336135321,0.9035079029052511,130.9679840610721],"normalized":[1.3342380911358496,0.2889850342018886,0.5813749008096533],"diagnostic_distance":0.8566797163315931},{"code":"18","rmse":[9.008720851167835,0.798595706249925,508.1994332511034],"normalized":[0.5659121788639258,0.25542909668197733,2.255928402777491],"diagnostic_distance":1.350890271398395}],"best_by_metric":["38","04","04"]},{"week":"2022-01-17","code":"21","scales":[15.918937933537551,3.1264868279443463,225.27285556820425],"pairs":[{"code":"19","rmse":[1.6881180377013758,0.7225709954996911,99.10716590135544],"normalized":[0.10604463970833747,0.2311127585894161,0.43994277806519605],"diagnostic_distance":0.2933758799250563},{"code":"38","rmse":[4.221630968653717,1.438063701956333,123.59153662372444],"normalized":[0.26519551657775536,0.45996154185042726,0.5486303989532618],"diagnostic_distance":0.44079042512664307},{"code":"04","rmse":[12.012686633423057,0.47020042043170235,77.57421477815626],"normalized":[0.7546160857952139,0.15039258001315725,0.344356689502121],"diagnostic_distance":0.4867048711038904},{"code":"29","rmse":[12.822315935232872,0.7434521426664757,65.64188759042399],"normalized":[0.805475590693723,0.2377915480153463,0.291388358463588],"diagnostic_distance":0.5132390355896692},{"code":"36","rmse":[11.067183688700876,0.9529760045804522,106.51572467312006],"normalized":[0.6952212349157325,0.30480729874273305,0.47282982410133767],"diagnostic_distance":0.5163358394831474},{"code":"16","rmse":[12.179110051668975,0.5788212276734866,105.37934708219555],"normalized":[0.7650705155405112,0.18513470854891126,0.4677853743914149],"diagnostic_distance":0.5286558144809123},{"code":"25","rmse":[12.885886946281406,0.33248190580402276,97.74143043797197],"normalized":[0.8094690110659831,0.10634361316744405,0.4338801947151573],"diagnostic_distance":0.5337918031416714},{"code":"05","rmse":[12.712083514429198,1.4309504001254016,116.94665463776731],"normalized":[0.7985509816988327,0.45768636775810323,0.5191333609315403],"diagnostic_distance":0.6100983330676708},{"code":"31","rmse":[6.333511267117066,0.7010681840159744,232.06374402156905],"normalized":[0.39786016463911267,0.22423513118618324,1.0301451696709583],"diagnostic_distance":0.6505826043532453},{"code":"03","rmse":[15.237383989490196,1.0942024088643865,154.2447104218199],"normalized":[0.9571859663695605,0.3499782564520896,0.6847017144287956],"diagnostic_distance":0.7088737997570056},{"code":"18","rmse":[2.751865439017443,0.645497224367903,461.06391448200463],"normalized":[0.1728674017391508,0.2064608808194836,2.0466909487122456],"diagnostic_distance":1.1918407434767215}],"best_by_metric":["19","25","29"]},{"week":"2022-01-17","code":"43","scales":[15.918937933537551,3.1264868279443463,225.27285556820425],"pairs":[{"code":"25","rmse":[6.447999885126223,1.3714781737061585,13.08626068685903],"normalized":[0.4050521405414721,0.4386643057146351,0.058090712499966494],"diagnostic_distance":0.34634671479317997},{"code":"38","rmse":[10.819824687226154,0.2508488988774461,29.853486033346346],"normalized":[0.6796825725685672,0.08023347376210709,0.13252145252053157],"diagnostic_distance":0.40247887942247434},{"code":"29","rmse":[7.126725742080689,0.7284313590846835,117.22143719624636],"normalized":[0.4476885186584158,0.2329871831136498,0.520353137534389],"diagnostic_distance":0.41851938424868007},{"code":"19","rmse":[13.984851274646863,0.6144518047887589,183.37136767771875],"normalized":[0.8785040392163341,0.19653107100814454,0.8139967295003313],"diagnostic_distance":0.7007102312245431},{"code":"36","rmse":[25.479690743835835,0.482693688874126,37.14988045197156],"normalized":[1.6005898666239518,0.1543885247044189,0.16491059412492756],"diagnostic_distance":0.9332593854790716},{"code":"05","rmse":[26.98384314412032,0.6986381310057719,39.298992137322124],"normalized":[1.6950781048823333,0.2234578840254139,0.17445063249275433],"diagnostic_distance":0.9922459760163169},{"code":"16","rmse":[26.665056710654607,1.2467645201510515,21.087447426216578],"normalized":[1.6750524954606079,0.39877491534829035,0.09360847037264142],"diagnostic_distance":0.9955877395430552},{"code":"04","rmse":[26.416054858982022,1.2142857142857142,62.290147884338104],"normalized":[1.6594106321207178,0.38838664005634166,0.2765097806711957],"diagnostic_distance":0.9968191890502455},{"code":"03","rmse":[29.677511597051858,0.6533534635243923,63.59095610391899],"normalized":[1.8642896731526384,0.20897368179669248,0.2822841480103048],"diagnostic_distance":1.095282357100235},{"code":"31","rmse":[20.930300546586594,1.188092852369014,298.8343877702894],"normalized":[1.3148050852369524,0.3800089102406936,1.3265441458383498],"diagnostic_distance":1.1004300000280596},{"code":"18","rmse":[17.095219563609128,1.3477115902938006,518.289980012082],"normalized":[1.0738919665986901,0.43106261579228083,2.3007209577239234],"diagnostic_distance":1.4868732136006053}],"best_by_metric":["25","38","25"]},{"week":"2022-01-24","code":"09","scales":[38.93782301799496,3.0619824831631184,369.3551726103769],"pairs":[{"code":"38","rmse":[6.494746907290907,1.398492871960801,149.75683173018817],"normalized":[0.1667978947947189,0.456727913908938,0.4054548110746583],"diagnostic_distance":0.3655204184333835},{"code":"04","rmse":[25.602673763252344,0.30022667173615464,75.04893826168708],"normalized":[0.6575270977892157,0.09804976788306496,0.20318908147755724],"diagnostic_distance":0.4013483292356425},{"code":"36","rmse":[26.122701866351004,0.931314629314664,133.7520762302475],"normalized":[0.6708824438972488,0.304154133616267,0.362123197801643],"diagnostic_distance":0.47389387029569363},{"code":"31","rmse":[10.975686738208307,0.8501700510170062,272.06596186493846],"normalized":[0.28187725680338976,0.277653466566783,0.7365971347907282],"diagnostic_distance":0.4827427107619772},{"code":"19","rmse":[2.597889331289928,0.753675799587829,297.4626584647399],"normalized":[0.06671891569514105,0.2461398142321375,0.8053566878797321],"diagnostic_distance":0.4877279352857762},{"code":"16","rmse":[29.154401560581412,0.7166627115853527,117.42453564793517],"normalized":[0.7487424642899996,0.23405186526247496,0.3179176693751173],"diagnostic_distance":0.48869458695754325},{"code":"25","rmse":[30.640068907934584,0.5817519868033628,107.96037018721366],"normalized":[0.7868973284349872,0.18999193823029184,0.2922941877981989],"diagnostic_distance":0.49690382513830306},{"code":"05","rmse":[30.211614087265342,1.4009229222243473,142.2854006966631],"normalized":[0.7758937646129617,0.45752153381921135,0.3852265007988835],"diagnostic_distance":0.5656077983878081},{"code":"03","rmse":[37.629686104461705,1.202322016471676,184.80697929912333],"normalized":[0.9664044671185469,0.3926612980586492,0.5003503213262737],"diagnostic_distance":0.6679498317266778},{"code":"29","rmse":[41.36150554040341,0.6559513006645671,199.93429681247926],"normalized":[1.0622449416673436,0.21422438053497614,0.5413063404512943],"diagnostic_distance":0.6993494490182108},{"code":"18","rmse":[14.526103299585904,0.8360499936228303,820.5644635289835],"normalized":[0.37305894818189306,0.2730420563213562,2.221613569751128],"diagnostic_distance":1.3101261767022194}],"best_by_metric":["19","04","04"]},{"week":"2022-01-24","code":"17","scales":[38.93782301799496,3.0619824831631184,369.3551726103769],"pairs":[{"code":"31","rmse":[3.782611704269602,0.5297284633639759,147.11217624579962],"normalized":[0.09714492005681681,0.17300179418947909,0.39829461492606305],"diagnostic_distance":0.2569081266164522},{"code":"19","rmse":[10.80942252768028,0.600453343472309,139.40550623984743],"normalized":[0.2776072643476947,0.19609953576612985,0.3774294136849754],"diagnostic_distance":0.29324266598438387},{"code":"36","rmse":[17.172895342075268,0.7953949089757172,233.53744340686112],"normalized":[0.4410337818356944,0.2597646829625396,0.6322842096845728],"diagnostic_distance":0.46967073894072087},{"code":"04","rmse":[16.395277233792925,0.5578749768504754,264.7362221544628],"normalized":[0.4210630169595232,0.1821940458242511,0.7167524425973752],"diagnostic_distance":0.4913324735024709},{"code":"16","rmse":[20.14197110823989,0.477379467994367,302.1402462840242],"normalized":[0.5172854963907807,0.15590535563783497,0.8180208879942885],"diagnostic_distance":0.5659943868649171},{"code":"38","rmse":[12.422166897015423,1.1413680775435127,332.219004723224],"normalized":[0.3190257167503835,0.37275460712774744,0.8994567542544561],"diagnostic_distance":0.5915363775393188},{"code":"05","rmse":[21.12927786745462,1.1473127431577863,334.22216825365916],"normalized":[0.5426414788954639,0.3746960505053505,0.9048801615301091],"diagnostic_distance":0.6464428336707794},{"code":"25","rmse":[40.434854246915556,0.6158341503036934,273.8923637315982],"normalized":[1.038446711009723,0.20112268887558055,0.7415419738023274],"diagnostic_distance":0.7458119527285025},{"code":"03","rmse":[28.550263877517768,1.0350983390135313,380.1217107568959],"normalized":[0.7332270184782385,0.33804841951422404,1.0291495529098122],"diagnostic_distance":0.755214626627649},{"code":"29","rmse":[50.74270410485623,0.6348710298082564,132.09626616957917],"normalized":[1.3031726011340103,0.20733986340523275,0.35764022265074397],"diagnostic_distance":0.7893362562222678},{"code":"18","rmse":[9.196389551630174,0.5758755534498965,644.2536563107809],"normalized":[0.2361813999560299,0.18807277854019597,1.7442659642684557],"diagnostic_distance":1.0220268714370782}],"best_by_metric":["31","16","29"]},{"week":"2022-01-24","code":"22","scales":[38.93782301799496,3.0619824831631184,369.3551726103769],"pairs":[{"code":"25","rmse":[15.38753942511057,0.7737179432986631,53.695014101473106],"normalized":[0.3951823248567153,0.25268529377718374,0.14537501592840713],"diagnostic_distance":0.28352120604204356},{"code":"38","rmse":[19.144252278852026,1.1316413941253467,98.62325994122565],"normalized":[0.49166211141297206,0.36957801043862526,0.2670146981947394],"diagnostic_distance":0.38713321852254},{"code":"29","rmse":[25.424053934717325,0.39982989580349165,215.96046336685504],"normalized":[0.6529397887233629,0.1305787665350899,0.5846959224655724],"diagnostic_distance":0.5116152537847825},{"code":"19","rmse":[17.054421224838286,0.5033898693301422,323.86759757134314],"normalized":[0.4379911331189896,0.1643999833761706,0.8768459780390908],"diagnostic_distance":0.5737951017649277},{"code":"04","rmse":[41.6584593185367,0.5624291338579865,26.552571737512384],"normalized":[1.0698712996688184,0.18368136883558545,0.07188899386423918],"diagnostic_distance":0.6281007006712575},{"code":"36","rmse":[42.257543068611476,0.6533534635243922,103.42267264429995],"normalized":[1.0852569505255165,0.2133759638133066,0.2800087295742243],"diagnostic_distance":0.6587151228553387},{"code":"31","rmse":[27.053675123325718,0.8709210075319945,321.93822471339615],"normalized":[0.6947916710911899,0.2844304343087905,0.871622353189569],"diagnostic_distance":0.6641690710350031},{"code":"16","rmse":[45.29451040993113,0.7878758146559189,55.669424071130955],"normalized":[1.1632522544724304,0.2573090535260084,0.15072057520595541],"diagnostic_distance":0.6933206204808989},{"code":"05","rmse":[46.29638204075369,1.0918685226474378,85.06737915336457],"normalized":[1.1889822915718222,0.35658875537377516,0.2303132200698863],"diagnostic_distance":0.7288983947184408},{"code":"03","rmse":[53.79592786243987,0.9100721358864948,130.95628797274793],"normalized":[1.381585401874632,0.29721663689805417,0.3545538215892005],"diagnostic_distance":0.8411944611336084},{"code":"18","rmse":[30.622530333685596,0.9636241116594318,845.704839364151],"normalized":[0.7864469032984591,0.3147059517675554,2.289679154585072],"diagnostic_distance":1.40951164104535}],"best_by_metric":["25","29","04"]}],"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第377段階：H01比較地域組合せQA
{"recorded_jst":"2026-12-19T20:49:25.065+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","definition":"Equal-weight two-donor exhaustive preperiod diagnostic; compare best single, best pair, all donors; weights 1:1:1 and one metric doubled; first 8 weeks selection last 4 validation, scaling uses full 12 weeks so not independent validation. No post outcomes, no fitted SCM or PSM. Repeated donors not independent.","events":[{"week":"2021-08-02","code":"09","single":{"codes":["30"],"fit":0.7803162600133333},"pair":{"codes":["30","29"],"fit":0.6408465125455723},"all":0.9152666532307321,"weight_sensitivity":[{"weights":[1,1,1],"single":["30"],"best":["30","29"]},{"weights":[2,1,1],"single":["30"],"best":["29","18"]},{"weights":[1,2,1],"single":["30"],"best":["29","18"]},{"weights":[1,1,2],"single":["30"],"best":["30","29"]}],"holdout":{"codes":["18","35"],"train":0.479930053116341,"test":1.190618345634978,"single_codes":["30"],"single_test":0.9891803261140355},"pairs":91},{"week":"2021-08-02","code":"22","single":{"codes":["30"],"fit":0.6607947526241881},"pair":{"codes":["20","29"],"fit":0.40138974855060866},"all":0.640659681142446,"weight_sensitivity":[{"weights":[1,1,1],"single":["30"],"best":["20","29"]},{"weights":[2,1,1],"single":["30"],"best":["29","32"]},{"weights":[1,2,1],"single":["30"],"best":["20","29"]},{"weights":[1,1,2],"single":["35"],"best":["20","29"]}],"holdout":{"codes":["29","32"],"train":0.4231261544851765,"test":0.3821966670343875,"single_codes":["35"],"single_test":0.8664307973862299},"pairs":91},{"week":"2021-08-02","code":"25","single":{"codes":["35"],"fit":0.5573730455332209},"pair":{"codes":["35","29"],"fit":0.4948721858218786},"all":0.8488644417237624,"weight_sensitivity":[{"weights":[1,1,1],"single":["35"],"best":["35","29"]},{"weights":[2,1,1],"single":["35"],"best":["35","29"]},{"weights":[1,2,1],"single":["35"],"best":["35","29"]},{"weights":[1,1,2],"single":["35"],"best":["35","29"]}],"holdout":{"codes":["35"],"train":0.4955595238886845,"test":0.6639545558450322,"single_codes":["35"],"single_test":0.6639545558450322},"pairs":91},{"week":"2022-01-17","code":"10","single":{"codes":["25"],"fit":0.3801644774932951},"pair":{"codes":["25","19"],"fit":0.23977788113205284},"all":0.4487850847618514,"weight_sensitivity":[{"weights":[1,1,1],"single":["25"],"best":["25","19"]},{"weights":[2,1,1],"single":["38"],"best":["25","19"]},{"weights":[1,2,1],"single":["25"],"best":["25","19"]},{"weights":[1,1,2],"single":["25"],"best":["25","19"]}],"holdout":{"codes":["19","04"],"train":0.1495453417934412,"test":0.7704839787369863,"single_codes":["19"],"single_test":0.7021033027622549},"pairs":55},{"week":"2022-01-17","code":"21","single":{"codes":["19"],"fit":0.2933758799250563},"pair":{"codes":["04","29"],"fit":0.15273571612103817},"all":0.24215650629398328,"weight_sensitivity":[{"weights":[1,1,1],"single":["19"],"best":["04","29"]},{"weights":[2,1,1],"single":["19"],"best":["04","29"]},{"weights":[1,2,1],"single":["19"],"best":["04","29"]},{"weights":[1,1,2],"single":["19"],"best":["04","29"]}],"holdout":{"codes":["19","29"],"train":0.0915036657344309,"test":0.5672759670967238,"single_codes":["29"],"single_test":0.8692346808627848},"pairs":55},{"week":"2022-01-17","code":"43","single":{"codes":["25"],"fit":0.34634671479318},"pair":{"codes":["25","38"],"fit":0.29412044639737134},"all":0.7214094324392076,"weight_sensitivity":[{"weights":[1,1,1],"single":["25"],"best":["25","38"]},{"weights":[2,1,1],"single":["25"],"best":["25","38"]},{"weights":[1,2,1],"single":["38"],"best":["25","38"]},{"weights":[1,1,2],"single":["25"],"best":["25","38"]}],"holdout":{"codes":["25","03"],"train":0.05272552096933179,"test":1.0713705900838526,"single_codes":["03"],"single_test":1.8920601893588522},"pairs":55},{"week":"2022-01-24","code":"09","single":{"codes":["38"],"fit":0.36552041843338345},"pair":{"codes":["04","25"],"fit":0.1564929039866776},"all":0.2746355352528131,"weight_sensitivity":[{"weights":[1,1,1],"single":["38"],"best":["04","25"]},{"weights":[2,1,1],"single":["38"],"best":["04","25"]},{"weights":[1,2,1],"single":["04"],"best":["04","25"]},{"weights":[1,1,2],"single":["04"],"best":["04","25"]}],"holdout":{"codes":["04","19"],"train":0.08904146903874222,"test":0.4947881093889399,"single_codes":["04"],"single_test":0.6812771693422333},"pairs":55},{"week":"2022-01-24","code":"17","single":{"codes":["31"],"fit":0.25690812661645224},"pair":{"codes":["31","19"],"fit":0.1909246586415377},"all":0.28259927906538557,"weight_sensitivity":[{"weights":[1,1,1],"single":["31"],"best":["31","19"]},{"weights":[2,1,1],"single":["31"],"best":["31","19"]},{"weights":[1,2,1],"single":["31"],"best":["31","19"]},{"weights":[1,1,2],"single":["31"],"best":["31","19"]}],"holdout":{"codes":["31","19"],"train":0.15475361556138484,"test":0.2479098884141601,"single_codes":["19"],"single_test":0.4556474829910179},"pairs":55},{"week":"2022-01-24","code":"22","single":{"codes":["25"],"fit":0.2835212060420435},"pair":{"codes":["25","38"],"fit":0.18397026463401053},"all":0.44510138736703697,"weight_sensitivity":[{"weights":[1,1,1],"single":["25"],"best":["25","38"]},{"weights":[2,1,1],"single":["25"],"best":["25","38"]},{"weights":[1,2,1],"single":["25"],"best":["25","38"]},{"weights":[1,1,2],"single":["25"],"best":["25","38"]}],"holdout":{"codes":["29","04"],"train":0.05419377757191983,"test":0.3586800757639099,"single_codes":["29"],"single_test":0.8825350827282292},"pairs":55}],"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第378段階：H01制約付きドナー重みQA
{"recorded_jst":"2026-12-19T20:51:37.525+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","definition":"Simplex constrained least squares, pairwise coordinate descent, equal metric weighting, pooled donor population SD on first 8 weeks only, final 4 weeks holdout; donor eligibility inherited from prior stages, not independently selected on training alone. Leave-one-donor-out refits with fixed training scales. No post-intervention outcomes or causal estimates.","events":[{"week":"2021-08-02","code":"09","scales_training_only":[7.448552098419072,1.281597718229188,116.218367949925],"full":{"weights":[["30",0.15441623528647674],["29",0.47117620980059055],["18",0.19222845019565063],["32",0.1034210284075912],["31",0.07875807630969064]],"train":0.5665941235210539,"test":null,"gap":3.455440378274943e-10,"it":55},"train":{"weights":[["30",0.012313729528656349],["29",0.36074720556967166],["18",0.2062804807366566],["20",0.36295407255685647],["32",0.057704511608158884]],"train":0.4112725638502629,"test":0.9613056505648148,"gap":9.860752214763124e-10,"it":117},"single":{"code":"30","train":0.6543593808023566,"test":0.9928089790439959},"loo":[{"excluded":"30","weights":[["29",0.3632421214038635],["18",0.2068044220878195],["20",0.37467392561325924],["32",0.0552795308950578]],"train":0.41130450586090206,"test":0.9664191327212677,"gap":5.193889762722392e-10,"it":84},{"excluded":"29","weights":[["30",0.2287370014116408],["18",0.29636675097963217],["35",0.4748962476087272]],"train":0.4408344664281467,"test":1.1543906306677365,"gap":9.438858583621368e-10,"it":38},{"excluded":"15","weights":[["30",0.012313729439563721],["29",0.36074720558904333],["18",0.20628048070827543],["20",0.36295407273782276],["32",0.057704511525294946]],"train":0.4112725638502628,"test":0.9613056506428083,"gap":3.1666225197568565e-10,"it":146},{"excluded":"36","weights":[["30",0.012313729510149083],["29",0.36074720558848217],["18",0.20628048073593186],["20",0.3629540726144904],["32",0.057704511550946504]],"train":0.4112725638502629,"test":0.9613056505733159,"gap":9.442091553069076e-10,"it":138},{"excluded":"18","weights":[["30",0.026441507099891567],["29",0.3868480299293637],["20",0.48835324693419596],["31",0.09835721603654897]],"train":0.4646499449362184,"test":0.9887079870052744,"gap":7.143681202137486e-10,"it":64},{"excluded":"20","weights":[["30",0.2042690570867802],["29",0.21467441985870347],["18",0.2701173961446769],["35",0.2351348908493148],["32",0.07580423606052443]],"train":0.4206433030473132,"test":0.9505372278916838,"gap":5.986020568116146e-10,"it":214},{"excluded":"35","weights":[["30",0.012313729541302602],["29",0.3607472055673771],["18",0.20628048070818614],["20",0.3629540726385722],["32",0.057704511544562166]],"train":0.4112725638502628,"test":0.9613056505989024,"gap":7.449036942830389e-10,"it":140},{"excluded":"32","weights":[["29",0.34953129846542963],["18",0.2044592127406959],["20",0.43188894593664634],["35",0.014120542857228427]],"train":0.4130431718314269,"test":0.9989003411282681,"gap":8.402434303889095e-10,"it":231},{"excluded":"03","weights":[["30",0.012313729563960723],["29",0.3607472055777134],["18",0.20628048073334135],["20",0.36295407255724627],["32",0.057704511567738107]],"train":0.41127256385026295,"test":0.9613056505494233,"gap":9.944534085093437e-10,"it":138},{"excluded":"31","weights":[["30",0.012313729434902904],["29",0.36074720560003537],["18",0.20628048071292984],["20",0.36295407269926544],["32",0.057704511552866204]],"train":0.41127256385026295,"test":0.9613056506230583,"gap":5.628644217381407e-10,"it":137},{"excluded":"06","weights":[["30",0.012313729493734661],["29",0.3607472055767175],["18",0.20628048073758007],["20",0.3629540725913723],["32",0.057704511600595566]],"train":0.41127256385026284,"test":0.961305650579886,"gap":9.7977359558854e-10,"it":126},{"excluded":"44","weights":[["30",0.012313729539056854],["29",0.3607472055582417],["18",0.206280480706606],["20",0.3629540726405283],["32",0.05770451155556735]],"train":0.4112725638502629,"test":0.9613056506076673,"gap":8.125820016857688e-10,"it":128},{"excluded":"05","weights":[["30",0.01231372956392767],["29",0.36074720558079876],["18",0.20628048071812471],["20",0.36295407253570383],["32",0.05770451160144485]],"train":0.41127256385026295,"test":0.9613056505481422,"gap":8.50821635367538e-10,"it":128},{"excluded":"02","weights":[["30",0.012313729469078584],["29",0.36074720558670903],["18",0.206280480730483],["20",0.36295407266199536],["32",0.057704511551734124]],"train":0.41127256385026284,"test":0.9613056506034932,"gap":6.48827658267237e-10,"it":123}]},{"week":"2021-08-02","code":"22","scales_training_only":[7.4485520984190705,1.2815977182291884,116.21836794992497],"full":{"weights":[["36",0.011393617250419983],["20",0.24800445505114446],["29",0.46724517784929126],["32",0.22477777661844256],["18",0.0485789732307017]],"train":0.36904752796719414,"test":null,"gap":8.202052370620549e-10,"it":57},"train":{"weights":[["30",0.010313611786440814],["20",0.16343132976294555],["29",0.4569086751236089],["32",0.3079394792409405],["18",0.06140690408606404]],"train":0.4078372129403887,"test":0.29818067415006405,"gap":7.061453644041649e-10,"it":114},"single":{"code":"35","train":0.5935375759930386,"test":0.8529324731988809},"loo":[{"excluded":"30","weights":[["20",0.17324752830863266],["29",0.4589983420511579],["32",0.30590838792716296],["18",0.06184574171304631]],"train":0.40785981001965166,"test":0.29690483317189464,"gap":5.683626902452943e-10,"it":69},{"excluded":"35","weights":[["30",0.010313611773587117],["20",0.16343132978212363],["29",0.45690867513773864],["32",0.3079394792129058],["18",0.061406904093644736]],"train":0.4078372129403887,"test":0.2981806741368979,"gap":9.62740109855531e-10,"it":115},{"excluded":"36","weights":[["30",0.010313611686543517],["20",0.1634313298770213],["29",0.45690867514722344],["32",0.3079394792155582],["18",0.061406904073653665]],"train":0.4078372129403888,"test":0.29818067413007127,"gap":4.262377117925098e-10,"it":117},{"excluded":"20","weights":[["30",0.10029102744763996],["35",0.049850020243100125],["29",0.4231764271965825],["32",0.34473554130118333],["18",0.08194698381149448]],"train":0.4108994840261103,"test":0.3438037139678018,"gap":8.739906576238354e-10,"it":182},{"excluded":"29","weights":[["30",0.05151467500195242],["35",0.6193362977318859],["36",0.1623475634936751],["32",0.00036947089980395546],["18",0.16643199287268254]],"train":0.4559031122920793,"test":0.5931880885170651,"gap":7.831779669231764e-10,"it":50},{"excluded":"32","weights":[["35",0.3344102810937316],["36",0.13940512057230803],["20",0.20352348511970103],["29",0.21696690438030275],["18",0.10569420883395673]],"train":0.4389375601303532,"test":0.43017618120253664,"gap":8.478400204126046e-10,"it":180},{"excluded":"15","weights":[["30",0.010313611838651633],["20",0.16343132973320398],["29",0.4569086751165533],["32",0.3079394792433635],["18",0.06140690406822777]],"train":0.40783721294038866,"test":0.2981806741493725,"gap":9.416605273315781e-10,"it":131},{"excluded":"03","weights":[["30",0.010313611818039815],["20",0.16343132974877309],["29",0.45690867511587197],["32",0.3079394792179933],["18",0.06140690409932187]],"train":0.4078372129403887,"test":0.29818067414338795,"gap":9.792482380532874e-10,"it":129},{"excluded":"06","weights":[["30",0.010313611696786573],["20",0.16343132983346537],["29",0.4569086751561895],["32",0.307939479244579],["18",0.06140690406897964]],"train":0.40783721294038866,"test":0.2981806741430854,"gap":8.918537020008444e-10,"it":103},{"excluded":"44","weights":[["30",0.010313611764770969],["20",0.16343132977615846],["29",0.45690867512417277],["32",0.30793947922886883],["18",0.06140690410602888]],"train":0.40783721294038866,"test":0.29818067414793553,"gap":9.88070070206959e-10,"it":113},{"excluded":"18","weights":[["30",0.01103735441581255],["36",0.014808487946745748],["20",0.23125646412644346],["29",0.45620670783739464],["32",0.2866909856736035]],"train":0.41311817887046204,"test":0.2909045821225771,"gap":9.618776886100022e-10,"it":202},{"excluded":"05","weights":[["30",0.010313611718880374],["20",0.16343132982386943],["29",0.4569086751381184],["32",0.3079394792253499],["18",0.06140690409378212]],"train":0.4078372129403887,"test":0.2981806741410739,"gap":5.70072433703217e-10,"it":97},{"excluded":"02","weights":[["30",0.010313611775825753],["20",0.1634313296978699],["29",0.4569086751487934],["32",0.30793947929210164],["18",0.061406904085409275]],"train":0.4078372129403887,"test":0.2981806741732443,"gap":9.53244594370517e-10,"it":100},{"excluded":"31","weights":[["30",0.010313611844294855],["20",0.163431329650533],["29",0.45690867511333577],["32",0.3079394792879098],["18",0.06140690410392668]],"train":0.40783721294038866,"test":0.2981806741796865,"gap":8.861902323076265e-10,"it":115}]},{"week":"2021-08-02","code":"25","scales_training_only":[7.448552098419069,1.281597718229188,116.21836794992501],"full":{"weights":[["35",0.5220764141741966],["29",0.3369805104123071],["32",0.14094307541349615]],"train":0.44572337329757017,"test":null,"gap":3.517719449064316e-10,"it":46},"train":{"weights":[["35",0.7576804013868544],["29",0.17672012116173758],["32",0.06559947745140764]],"train":0.48507553877506276,"test":0.4465585916882209,"gap":7.761169484865604e-10,"it":112},"single":{"code":"35","train":0.4988827899435764,"test":0.6478788018166355},"loo":[{"excluded":"35","weights":[["29",0.5899510483864471],["32",0.38423236580679954],["02",0.025816585806753594]],"train":0.5586514811288921,"test":0.4886019018729858,"gap":9.99194504913703e-10,"it":41},{"excluded":"29","weights":[["35",1]],"train":0.4988827899435764,"test":0.6478788018166355,"gap":0,"it":12},{"excluded":"20","weights":[["35",0.757680401355292],["29",0.17672012117887664],["32",0.06559947746583206]],"train":0.4850755387750626,"test":0.44655859166924766,"gap":8.783587190919206e-10,"it":102},{"excluded":"36","weights":[["35",0.7576804014167521],["29",0.17672012114550334],["32",0.06559947743774482]],"train":0.4850755387750627,"test":0.4465585917061909,"gap":6.792744144945573e-10,"it":107},{"excluded":"30","weights":[["35",0.7576804013575631],["29",0.17672012117764294],["32",0.06559947746479376]],"train":0.4850755387750628,"test":0.4465585916706142,"gap":8.709957199926066e-10,"it":138},{"excluded":"32","weights":[["35",0.8741350127125151],["29",0.12586498728748488]],"train":0.4873955571520997,"test":0.5130656146169098,"gap":3.552713678800501e-15,"it":14},{"excluded":"44","weights":[["35",0.7576804014092944],["29",0.17672012114955266],["32",0.06559947744115277]],"train":0.4850755387750628,"test":0.44655859170170886,"gap":7.034293147967219e-10,"it":119},{"excluded":"15","weights":[["35",0.7576804014495458],["29",0.1767201211276962],["32",0.0655994774227581]],"train":0.4850755387750628,"test":0.44655859172590284,"gap":5.730473873200026e-10,"it":114},{"excluded":"03","weights":[["35",0.7576804014993971],["29",0.17672012111199487],["32",0.06559947738860814]],"train":0.4850755387750627,"test":0.44655859174739215,"gap":7.579554761605323e-10,"it":116},{"excluded":"06","weights":[["35",0.7576804013200923],["29",0.17672012119798988],["32",0.06559947748191804]],"train":0.4850755387750627,"test":0.4465585916480905,"gap":9.923750710072454e-10,"it":120},{"excluded":"02","weights":[["35",0.757680401380205],["29",0.17672012116534852],["32",0.06559947745444675]],"train":0.4850755387750628,"test":0.4465585916842231,"gap":7.976570515211279e-10,"it":106},{"excluded":"05","weights":[["35",0.7576804013371135],["29",0.17672012118874744],["32",0.06559947747413936]],"train":0.4850755387750628,"test":0.4465585916583215,"gap":9.37238731069101e-10,"it":107},{"excluded":"18","weights":[["35",0.757680401502215],["29",0.176720121110213],["32",0.06559947738757252]],"train":0.48507553877506265,"test":0.4465585917492729,"gap":7.411466995677074e-10,"it":138},{"excluded":"31","weights":[["35",0.7576804014221615],["29",0.1767201211425657],["32",0.06559947743527249]],"train":0.48507553877506276,"test":0.4465585917094434,"gap":6.617506542738738e-10,"it":113}]},{"week":"2022-01-17","code":"10","scales_training_only":[0.6371629647610322,0.9413331011137808,49.45302086093676],"full":{"weights":[["25",0.6198641294754599],["19",0.20377498422027315],["04",0.002060004462167752],["05",0.1743008818420994]],"train":3.0667389532088527,"test":null,"gap":9.79412106971722e-10,"it":829},"train":{"weights":[["25",0.5019011619482514],["29",0.1941301745411224],["19",0.30396866351062607]],"train":3.155519411568912,"test":6.030689852784658,"gap":4.755804638989503e-10,"it":33},"single":{"code":"25","train":3.2033385937690997,"test":11.276492963557628},"loo":[{"excluded":"25","weights":[["29",0.6314629784076755],["19",0.36853702159232454]],"train":3.1852513553116912,"test":5.604781785389316,"gap":8.526512829121202e-14,"it":9},{"excluded":"29","weights":[["25",0.6525283609095868],["19",0.34747163909041323]],"train":3.159496425391176,"test":5.235070432035206,"gap":2.842170943040401e-14,"it":9},{"excluded":"38","weights":[["25",0.5019011619799983],["29",0.19413017452835962],["19",0.3039686634916421]],"train":3.155519411568912,"test":6.030689853070773,"gap":7.357527920248685e-10,"it":30},{"excluded":"19","weights":[["25",0.5907650483173171],["29",0.34409595840062585],["31",0.06513899328205709]],"train":3.1832642451712374,"test":9.535025530345596,"gap":9.118537036556518e-10,"it":28},{"excluded":"04","weights":[["25",0.5019011619862548],["29",0.19413017450800832],["19",0.30396866350573704]],"train":3.155519411568912,"test":6.03068985283742,"gap":2.070237314910628e-10,"it":27},{"excluded":"36","weights":[["25",0.5019011619987521],["29",0.19413017449711825],["19",0.30396866350412943]],"train":3.155519411568912,"test":6.030689852854751,"gap":4.3149839257239364e-10,"it":31},{"excluded":"16","weights":[["25",0.5019011619987531],["29",0.19413017449711825],["19",0.30396866350412843]],"train":3.1555194115689122,"test":6.030689852854765,"gap":4.3152681428182404e-10,"it":31},{"excluded":"05","weights":[["25",0.501901161923508],["29",0.19413017456268347],["19",0.30396866351380863]],"train":3.155519411568912,"test":6.030689852750326,"gap":9.200107342621777e-10,"it":24},{"excluded":"31","weights":[["25",0.5019011619901531],["29",0.19413017450461167],["19",0.30396866350523516]],"train":3.1555194115689122,"test":6.030689852842832,"gap":2.7708324523700867e-10,"it":27},{"excluded":"03","weights":[["25",0.5019011619235069],["29",0.19413017456268347],["19",0.30396866351380963]],"train":3.155519411568912,"test":6.030689852750311,"gap":9.200107342621777e-10,"it":24},{"excluded":"18","weights":[["25",0.5019011619987521],["29",0.19413017449711825],["19",0.30396866350412943]],"train":3.155519411568912,"test":6.030689852854751,"gap":4.3149839257239364e-10,"it":31}]},{"week":"2022-01-17","code":"21","scales_training_only":[0.6371629647610322,0.9413331011137808,49.453020860936746],"full":{"weights":[["19",0.3022301469004496],["38",0.18903087631126494],["29",0.2131175295602356],["16",0.29562144722805006]],"train":1.1115318199235884,"test":null,"gap":8.673453066876391e-10,"it":797},"train":{"weights":[["19",0.04535899950036055],["29",0.9546410004996396]],"train":1.0786496110611246,"test":19.26966152380833,"gap":1.0658141036401503e-14,"it":10},"single":{"code":"29","train":1.080610001319307,"test":20.125323417460972},"loo":[{"excluded":"19","weights":[["29",0.9871867620425259],["31",0.012813237957474063]],"train":1.080500614523133,"test":19.755795585822845,"gap":7.105427357601002e-15,"it":9},{"excluded":"38","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":3.552713678800501e-15,"it":9},{"excluded":"04","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":0,"it":9},{"excluded":"29","weights":[["19",0.2938528680087267],["16",0.7061471319912734]],"train":1.3228069765415855,"test":13.121348111649668,"gap":0,"it":13},{"excluded":"36","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":7.105427357601002e-15,"it":9},{"excluded":"16","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":0,"it":9},{"excluded":"25","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":3.552713678800501e-15,"it":9},{"excluded":"05","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":0,"it":9},{"excluded":"31","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":3.552713678800501e-15,"it":9},{"excluded":"03","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":3.552713678800501e-15,"it":9},{"excluded":"18","weights":[["19",0.04535899950036084],["29",0.9546410004996391]],"train":1.078649611061125,"test":19.269661523808317,"gap":3.552713678800501e-15,"it":9}]},{"week":"2022-01-17","code":"43","scales_training_only":[0.6371629647610322,0.9413331011137808,49.45302086093675],"full":{"weights":[["25",0.8695065191397564],["38",0.13049348086024373]],"train":5.783887022426185,"test":null,"gap":4.547473508864641e-13,"it":12},"train":{"weights":[["38",0.05010378124945573],["19",0.09654971907273807],["36",0.3026178648187592],["04",0.10468643717446682],["03",0.4460421976845801]],"train":0.13735995000441784,"test":40.168038974987375,"gap":9.299433445519867e-10,"it":206},"single":{"code":"03","train":0.37269599200863646,"test":46.597519021439304},"loo":[{"excluded":"25","weights":[["38",0.050103781238130723],["19",0.09654971928692353],["36",0.30261786530698936],["04",0.10468643688936712],["03",0.4460421972785894]],"train":0.13735995000441775,"test":40.168038968247565,"gap":9.610501283674466e-10,"it":201},{"excluded":"38","weights":[["25",0.02222869099488241],["19",0.08648657676053102],["36",0.32889483571214495],["16",0.02297154374823927],["04",0.08309601483454378],["03",0.4395078062989188],["31",0.01681453165073995]],"train":0.14213156872693605,"test":40.55300016741677,"gap":9.263625422306632e-10,"it":326},{"excluded":"29","weights":[["38",0.05010378125443053],["19",0.0965497193285631],["36",0.3026178652845847],["04",0.10468643684440226],["03",0.4460421972880195]],"train":0.13735995000441784,"test":40.16803896710833,"gap":6.228700888399885e-10,"it":232},{"excluded":"19","weights":[["38",0.030778711289598987],["36",0.2861614791941802],["04",0.1542328946164335],["03",0.46613988044260224],["31",0.06268703445718489]],"train":0.1438743868021678,"test":42.12402630055237,"gap":8.89765261469222e-10,"it":228},{"excluded":"36","weights":[["25",0.08134296805271093],["38",0.04794734910732673],["04",0.21037625335804605],["03",0.6603334294819161]],"train":0.1770950869363255,"test":40.62529584470791,"gap":9.401840417311291e-10,"it":57},{"excluded":"05","weights":[["38",0.050103781255490046],["19",0.09654971931701974],["36",0.30261786530018453],["04",0.1046864368681935],["03",0.4460421972591123]],"train":0.13735995000441775,"test":40.168038967138806,"gap":8.702801257420845e-10,"it":213},{"excluded":"16","weights":[["38",0.05010378126709139],["19",0.09654971929284441],["36",0.302617865287633],["04",0.10468643688151713],["03",0.446042197270914]],"train":0.1373599500044178,"test":40.168038967409146,"gap":9.600505945783766e-10,"it":232},{"excluded":"04","weights":[["25",0.02357814827761498],["38",0.04050782652400001],["19",0.1424374049223653],["36",0.37119991200655555],["03",0.3938836730435789],["31",0.02839303522588541]],"train":0.14382433505053285,"test":38.0043895650565,"gap":9.86839887584523e-10,"it":171},{"excluded":"03","weights":[["38",0.03096087184538631],["19",0.1040771804803739],["36",0.720362767808749],["05",0.0014680690808091413],["31",0.13400271718060405],["18",0.009128393604077786]],"train":0.23694114923506404,"test":36.327976076375165,"gap":9.68234381559796e-10,"it":288},{"excluded":"31","weights":[["38",0.05010378126150104],["19",0.09654971903303408],["36",0.3026178647733644],["04",0.10468643720606005],["03",0.44604219772604087]],"train":0.1373599500044178,"test":40.16803897575298,"gap":9.709032466886924e-10,"it":199},{"excluded":"18","weights":[["38",0.05010378124407812],["19",0.09654971904158138],["36",0.3026178648939082],["04",0.10468643721788264],["03",0.44604219760254954]],"train":0.1373599500044178,"test":40.1680389752026,"gap":8.099926285254355e-10,"it":259}]},{"week":"2022-01-24","code":"09","scales_training_only":[0.3990113894377888,0.888964359228429,49.24178175806409],"full":{"weights":[["04",0.47166205576120024],["31",0.09609863461329328],["19",0.009189036368621993],["25",0.4082285341292426],["29",0.014821739127641223]],"train":1.6537110889615945,"test":null,"gap":9.710561243991833e-10,"it":14480},"train":{"weights":[["19",0.4962191138796279],["25",0.49591965262097387],["29",0.007861233499398252]],"train":1.1652701956220797,"test":38.77445388977292,"gap":2.7278446168566006e-10,"it":32},"single":{"code":"25","train":1.4500545680310477,"test":76.79666569721279},"loo":[{"excluded":"38","weights":[["19",0.496219113878788],["25",0.49591965263523635],["29",0.007861233485975734]],"train":1.1652701956220795,"test":38.774453889496826,"gap":6.734381940987078e-10,"it":26},{"excluded":"04","weights":[["19",0.49621911389572426],["25",0.4959196526396873],["29",0.00786123346458846]],"train":1.1652701956220795,"test":38.7744538876664,"gap":8.484448699164204e-10,"it":35},{"excluded":"36","weights":[["19",0.49621911389347984],["25",0.49591965263557863],["29",0.0078612334709416]],"train":1.1652701956220792,"test":38.77445388799809,"gap":7.257909828695119e-10,"it":33},{"excluded":"31","weights":[["19",0.49621911387946466],["25",0.49591965262374527],["29",0.007861233496790064]],"train":1.1652701956220797,"test":38.77445388971927,"gap":3.5063862924289424e-10,"it":26},{"excluded":"19","weights":[["31",0.40467271413022254],["25",0.5296090159068478],["29",0.06571826996292948]],"train":1.2553148938069696,"test":36.565649845397395,"gap":4.9666937229631e-11,"it":29},{"excluded":"16","weights":[["19",0.4962191138899177],["25",0.49591965262905624],["29",0.007861233481026127]],"train":1.1652701956220795,"test":38.77445388852459,"gap":5.311164841259597e-10,"it":29},{"excluded":"25","weights":[["19",0.5254250982246934],["29",0.4745749017753066]],"train":1.28285387563572,"test":48.85982296665084,"gap":0,"it":9},{"excluded":"05","weights":[["19",0.4962191138827615],["25",0.49591965261099996],["29",0.007861233506238716]],"train":1.1652701956220792,"test":38.77445388970781,"gap":1.256168502550281e-10,"it":38},{"excluded":"03","weights":[["19",0.49621911386800366],["25",0.4959196525889326],["29",0.007861233543063754]],"train":1.1652701956220795,"test":38.77445389176356,"gap":6.665459295618348e-10,"it":28},{"excluded":"29","weights":[["19",0.4989959913292043],["25",0.5010040086707956]],"train":1.165291525318669,"test":38.36431167050362,"gap":7.105427357601002e-15,"it":9},{"excluded":"18","weights":[["19",0.49621911386329515],["25",0.49591965258031184],["29",0.007861233556393017]],"train":1.1652701956220797,"test":38.774453892459434,"gap":9.238689813173551e-10,"it":40}]},{"week":"2022-01-24","code":"17","scales_training_only":[0.3990113894377888,0.8889643592284292,49.24178175806411],"full":{"weights":[["31",0.2823027044670468],["04",0.5378417416333262],["29",0.17985555389962601]],"train":4.714003950208954,"test":null,"gap":9.840732673183084e-10,"it":1793},"train":{"weights":[["19",0.7331736605106054],["25",0.26682633948939477]],"train":2.527407343663324,"test":45.70506125245039,"gap":2.842170943040401e-14,"it":10},"single":{"code":"19","train":2.5691899718917157,"test":27.0030619458698},"loo":[{"excluded":"31","weights":[["19",0.7331736605106047],["25",0.2668263394893953]],"train":2.5274073436633246,"test":45.705061252450434,"gap":5.684341886080802e-14,"it":9},{"excluded":"19","weights":[["31",0.6684698034442378],["25",0.3315301965557622]],"train":2.595277837085549,"test":32.5710533259514,"gap":2.842170943040401e-14,"it":9},{"excluded":"36","weights":[["19",0.7331736605106043],["25",0.2668263394893957]],"train":2.5274073436633246,"test":45.705061252450456,"gap":5.684341886080802e-14,"it":9},{"excluded":"04","weights":[["19",0.7331736605106047],["25",0.2668263394893953]],"train":2.5274073436633246,"test":45.705061252450434,"gap":0,"it":9},{"excluded":"16","weights":[["19",0.7331736605106043],["25",0.2668263394893957]],"train":2.5274073436633246,"test":45.705061252450456,"gap":5.684341886080802e-14,"it":9},{"excluded":"38","weights":[["19",0.7331736605106043],["25",0.2668263394893957]],"train":2.5274073436633246,"test":45.705061252450456,"gap":5.684341886080802e-14,"it":9},{"excluded":"05","weights":[["19",0.7331736605106043],["25",0.2668263394893957]],"train":2.5274073436633246,"test":45.705061252450456,"gap":5.684341886080802e-14,"it":9},{"excluded":"25","weights":[["19",0.9973077848958243],["29",0.0026922151041755787]],"train":2.569187072423966,"test":27.221702619590047,"gap":0,"it":10},{"excluded":"03","weights":[["19",0.7331736605106047],["25",0.2668263394893953]],"train":2.5274073436633246,"test":45.705061252450434,"gap":5.684341886080802e-14,"it":9},{"excluded":"29","weights":[["19",0.7331736605106051],["25",0.26682633948939494]],"train":2.5274073436633246,"test":45.70506125245039,"gap":2.842170943040401e-14,"it":9},{"excluded":"18","weights":[["19",0.7331736605106051],["25",0.26682633948939494]],"train":2.5274073436633246,"test":45.70506125245039,"gap":2.842170943040401e-14,"it":9}]},{"week":"2022-01-24","code":"22","scales_training_only":[0.39901138943778897,0.8889643592284289,49.24178175806409],"full":{"weights":[["38",0.091874144145662],["29",0.6095606784190012],["05",0.2985651774353363]],"train":4.093937976301892,"test":null,"gap":9.431460057385266e-10,"it":763},"train":{"weights":[["25",0.2566675655034126],["29",0.16301876878714838],["19",0.25103218445127906],["04",0.27781239015590503],["05",0.05146909110225489]],"train":0.6020510757544001,"test":27.07273067874029,"gap":7.729301643166764e-10,"it":71},"single":{"code":"04","train":0.777805682969106,"test":104.4017008524623},"loo":[{"excluded":"25","weights":[["29",0.3427192610290049],["19",0.20357035199642984],["04",0.3707476270440407],["05",0.04228317509222696],["03",0.040679584838297846]],"train":0.65753370981467,"test":36.495638412666956,"gap":4.845439605105639e-10,"it":107},{"excluded":"38","weights":[["25",0.2566675655023465],["29",0.16301876877450977],["19",0.2510321844471351],["04",0.2778123901679303],["05",0.05146909110807835]],"train":0.6020510757544,"test":27.072730681184527,"gap":6.923599471519992e-10,"it":68},{"excluded":"29","weights":[["25",0.2997911977131163],["19",0.24000726359583624],["04",0.34583850715415204],["05",0.11436303153689559]],"train":0.6117865323925952,"test":49.11191602386355,"gap":9.696421443550207e-10,"it":57},{"excluded":"19","weights":[["25",0.24032608410058262],["29",0.1492514482651854],["04",0.46640258107977633],["31",0.09855787675478994],["05",0.0454620097996658]],"train":0.6348943462165243,"test":43.0246603708921,"gap":4.1318060084449826e-10,"it":66},{"excluded":"04","weights":[["25",0.29811635630776173],["29",0.2517408355481164],["19",0.40250860054369236],["05",0.04763420760042962]],"train":0.6234830160113912,"test":11.110275614522305,"gap":4.851070656286538e-10,"it":39},{"excluded":"36","weights":[["25",0.2566675655188138],["29",0.16301876878093807],["19",0.251032184414998],["04",0.2778123902027931],["05",0.051469091082457195]],"train":0.6020510757544,"test":27.072730679576598,"gap":8.053646638472856e-10,"it":66},{"excluded":"31","weights":[["25",0.25666756550922826],["29",0.16301876879198743],["19",0.2510321844335323],["04",0.27781239018964704],["05",0.05146909107560491]],"train":0.6020510757544002,"test":27.072730677937557,"gap":6.614904179969017e-10,"it":79},{"excluded":"16","weights":[["25",0.2566675654904958],["29",0.16301876879913657],["19",0.25103218443828407],["04",0.2778123901851873],["05",0.05146909108689656]],"train":0.6020510757544,"test":27.072730679110833,"gap":6.25352214456143e-10,"it":66},{"excluded":"05","weights":[["25",0.26113039478641864],["29",0.2061535976345782],["19",0.2569201974416134],["04",0.2757958101373898]],"train":0.604172449970117,"test":18.97204046192215,"gap":6.090559168114851e-10,"it":55},{"excluded":"03","weights":[["25",0.2566675655014193],["29",0.16301876875355714],["19",0.25103218444674824],["04",0.2778123901937023],["05",0.051469091104573254]],"train":0.6020510757544,"test":27.07273068460571,"gap":9.645315657280662e-10,"it":70},{"excluded":"18","weights":[["25",0.2566675655189307],["29",0.16301876877670335],["19",0.25103218445788206],["04",0.27781239014392395],["05",0.05146909110255991]],"train":0.6020510757544001,"test":27.072730677984882,"gap":8.2581763649614e-10,"it":70}]}],"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第379段階：H01 SCM指標別事前適合誤差
{"recorded_jst":"2026-12-19T20:53:36.155+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","metric_order":["weekly reported cases per 100k","residential mobility percentage points","ADB test events per 100k"],"events":[{"week":"2021-08-02","code":"09","raw_rmse":[10.729267863328909,1.0405102016251382,22.735924945279667],"standardized_rmse":[1.4404501333361361,0.8118851858310377,0.1956310809241091],"squared_error_share":[0.7484317645289479,0.23776339271535518,0.013804842755696952],"combined_rmse":0.961305650564815,"weekly":[{"week":"2021-07-05","actual":[6.34973178,4.714285714285714,208.70839689570983],"pred":[4.56257026779329,4.129465182934075,218.50874303304073],"error":[1.7871615122067102,0.5848205313516397,-9.800346137330905]},{"week":"2021-07-12","actual":[8.06728217,3.5714285714285716,213.70490714558215],"pred":[5.091380718590666,3.401334114637,197.61207102335035],"error":[2.9759014514093343,0.17009445679157142,16.0928361222318]},{"week":"2021-07-19","actual":[12.07489977,7.428571428571429,198.03876563296157],"pred":[7.439801846872805,6.332820549024524,186.47122283386318],"error":[4.635097923127195,1.0957508795469044,11.56754279909839]},{"week":"2021-07-26","actual":[39.45161218,5.571428571428571,326.6989045671747],"pred":[18.78921427810926,3.9103961362863506,286.9640970655385],"error":[20.66239790189074,1.6610324351422205,39.73480750163617]}],"decision":"SCM_PREFIT_CANDIDATE_ONLY"},{"week":"2021-08-02","code":"22","raw_rmse":[1.2414381293422658,0.46224065359574956,38.34679862181047],"standardized_rmse":[0.16666838238343756,0.36067530943675336,0.32995471626596035],"squared_error_share":[0.10414206895134444,0.4876998104678989,0.4081581205807566],"combined_rmse":0.298180674150064,"weekly":[{"week":"2021-07-05","actual":[5.46070166,4.142857142857143,191.34631243252085],"pred":[4.116023018809689,4.669568414896448,192.2067039130805],"error":[1.3446786411903107,-0.5267112720393046,-0.860391480559656]},{"week":"2021-07-12","actual":[6.56947357,3.7142857142857144,174.10490922622967],"pred":[6.269816566174489,3.602492620863354,163.17468101849855],"error":[0.2996570038255113,0.11179309342236055,10.930228207731119]},{"week":"2021-07-19","actual":[10.47789455,6.428571428571429,141.72876944335493],"pred":[10.270635718158752,6.49162764257359,217.51760790283433],"error":[0.20725883184124783,-0.06305621400216133,-75.7888384594794]},{"week":"2021-07-26","actual":[21.31613998,4.714285714285714,230.73543454850113],"pred":[19.260960346841866,3.9654418444490083,234.94846919786954],"error":[2.055179633158133,0.7488438698367061,-4.21303464936841]}],"decision":"SCM_PREFIT_CANDIDATE_ONLY"},{"week":"2021-08-02","code":"25","raw_rmse":[4.928853726497035,0.4652655829454802,19.646031946997173],"standardized_rmse":[0.6617197089274798,0.3630355893488543,0.1690441217989058],"squared_error_share":[0.731930738434793,0.22030291851061035,0.04776634305459667],"combined_rmse":0.446558591688221,"weekly":[{"week":"2021-07-05","actual":[3.8993016,4.714285714285714,124.21048004656475],"pred":[2.1744384254559073,4.700525559571594,128.5819032489025],"error":[1.7248631745440925,0.013760154714120176,-4.371423202337752]},{"week":"2021-07-12","actual":[4.39557635,3.7142857142857144,151.22200567312933],"pred":[3.0161885595462286,3.7012919229821595,116.76742292572061],"error":[1.3793877904537712,0.012993791303554936,34.45458274740872]},{"week":"2021-07-19","actual":[6.52246813,7,100.88556684147353],"pred":[3.9788971046428054,6.17958845133209,119.25534242972475],"error":[2.5435710253571946,0.8204115486679102,-18.369775588251215]},{"week":"2021-07-26","actual":[20.34726471,4.285714285714286,155.75937480725042],"pred":[11.082990371422428,3.8470173960096576,156.19528394348433],"error":[9.264274338577573,0.43869688970462795,-0.4359091362339029]}],"decision":"SCM_PREFIT_CANDIDATE_ONLY"},{"week":"2022-01-17","code":"10","raw_rmse":[6.5064511739459565,0.413621197924457,106.5007637869688],"standardized_rmse":[10.211596614668586,0.4393993979761919,2.1535744820615075],"squared_error_share":[0.9557230457753239,0.001769553397153114,0.04250740082752292],"combined_rmse":6.0306898527846515,"weekly":[{"week":"2021-12-20","actual":[5.45023623,3.4285714285714284,208.71809405758148],"pred":[0.8735398284865943,3.283151120627874,139.64542669716553],"error":[4.576696401513406,0.14542030794355432,69.07266736041595]},{"week":"2021-12-27","actual":[5.86549232,12.714285714285714,152.76233544179615],"pred":[2.48570564019984,13.064547198777879,91.62244815403],"error":[3.3797866798001603,-0.3502614844921652,61.13988728776616]},{"week":"2022-01-03","actual":[20.01825163,9.714285714285714,269.5930597819213],"pred":[25.51197625824482,9.043967283915304,258.99765644647084],"error":[-5.49372462824482,0.6703184303704095,10.595403335450442]},{"week":"2022-01-10","actual":[77.66872564,6.857142857142857,382.9601297057265],"pred":[88.00243307113075,7.159091544695143,574.6585099366158],"error":[-10.333707431130748,-0.30194868755228654,-191.6983802308893]}],"decision":"SCM_HOLD_POOR_PREFIT"},{"week":"2022-01-17","code":"21","raw_rmse":[21.21504104573344,1.2546778637211904,93.21359049776403],"standardized_rmse":[33.29609883036773,1.3328734134990703,1.8848917391696498],"squared_error_share":[0.9952158331695574,0.001594807918592778,0.003189358911849892],"combined_rmse":19.269661523808335,"weekly":[{"week":"2021-12-20","actual":[0,3.4285714285714284,158.08736723848398],"pred":[0.44109757092569396,3.3961721432140286,131.63598545977896],"error":[-0.44109757092569396,0.032399285357399776,26.451381778705013]},{"week":"2021-12-27","actual":[0.35697147,13.714285714285714,101.58388243195486],"pred":[2.054700535982818,11.448010999785872,112.85191468342701],"error":[-1.6977290659828181,2.2662747144998416,-11.26803225147215]},{"week":"2022-01-03","actual":[13.56794224,9.857142857142858,238.10710759737952],"pred":[31.47341568921776,8.86362271421434,363.24260488039874],"error":[-17.90547344921776,0.9935201429285172,-125.13549728301922]},{"week":"2022-01-10","actual":[58.74302266,7.285714285714286,546.7263998750104],"pred":[97.16995378648234,6.870102571285818,681.8913250029734],"error":[-38.42693112648234,0.41561171442846767,-135.164925127963]}],"decision":"SCM_HOLD_POOR_PREFIT"},{"week":"2022-01-17","code":"43","raw_rmse":[44.32545437914404,0.8148939949233327,16.448033268931272],"standardized_rmse":[69.56690333652442,0.8656808030644562,0.3325991614381575],"squared_error_share":[0.9998223239905959,0.0001548221376696797,0.00002285387173437535],"combined_rmse":40.16803897498738,"weekly":[{"week":"2021-12-20","actual":[0.05786156,2.5714285714285716,83.3785135711405],"pred":[0.016559639251003115,2.78970158007827,99.46572792900204],"error":[0.041301920748996884,-0.21827300864969823,-16.08721435786154]},{"week":"2021-12-27","actual":[0,10.285714285714286,79.15461940688425],"pred":[0.24807241945645264,11.576211815037022,66.39722919999384],"error":[-0.24807241945645264,-1.2904975293227352,12.757390206890406]},{"week":"2022-01-03","actual":[10.53350148,7.714285714285714,172.95893040148934],"pred":[5.01831842043051,8.48730750116697,182.21303051476613],"error":[5.51518305956949,-0.7730217868812561,-9.254100113276792]},{"week":"2022-01-10","actual":[109.81611765,7.285714285714286,345.2195071136053],"pred":[21.337288918400006,6.69782039276908,321.2411136296731],"error":[88.47882873159999,0.587893892945206,23.978393483932166]}],"decision":"SCM_HOLD_POOR_PREFIT"},{"week":"2022-01-24","code":"09","raw_rmse":[26.721854548401716,0.4721675486342565,246.65692525754616],"standardized_rmse":[66.9701548771655,0.5311433959445475,5.009098299274118],"squared_error_share":[0.9943744854756886,0.00006254764140554243,0.005562966882905933],"combined_rmse":38.77445388977293,"weekly":[{"week":"2021-12-27","actual":[4.42399345,13,179.82232201363527],"pred":[2.161776243209546,13.128995720954192,97.23991792220565],"error":[2.2622172067904542,-0.1289957209541921,82.58240409142962]},{"week":"2022-01-03","actual":[15.03545906,10,304.7954732266672],"pred":[21.949996859283733,9.069722631303081,252.4127524403977],"error":[-6.914537799283732,0.9302773686969186,52.38272078626949]},{"week":"2022-01-10","actual":[55.00777705,7.142857142857143,439.7478862606813],"pred":[80.80924142186976,7.211456740803169,609.6466464159691],"error":[-25.801464371869756,-0.06859959794602588,-169.89876015528785]},{"week":"2022-01-17","actual":[136.36689873,5.857142857142857,599.3752164294085],"pred":[182.60093401378703,5.927902961443381,1052.0662407553061],"error":[-46.23403528378702,-0.0707601043005246,-452.6910243258976]}],"decision":"SCM_HOLD_POOR_PREFIT"},{"week":"2022-01-24","code":"17","raw_rmse":[31.567783751056382,0.3189747435341539,135.2744429719186],"standardized_rmse":[79.11499417481721,0.3588161215045853,2.7471476080323862],"squared_error_share":[0.9987752125314135,0.00002054442779391492,0.001204243040792554],"combined_rmse":45.705061252450406,"weekly":[{"week":"2021-12-27","actual":[2.66633723,12.857142857142858,224.77222814247838],"pred":[1.385669556510126,12.54326773011559,116.6795042583994],"error":[1.2806676734898739,0.31387512702726816,108.09272388407898]},{"week":"2022-01-03","actual":[5.54741835,9.142857142857142,469.6515952854102],"pred":[18.06844162610833,9.038118048498486,285.77020067833354],"error":[-12.52102327610833,0.10473909435865636,183.8813946070767]},{"week":"2022-01-10","actual":[32.12134172,7.571428571428571,804.5546094125373],"pred":[71.7223000073505,7.180975191355629,719.8580264426082],"error":[-39.6009582873505,0.39045338007294195,84.69658296992907]},{"week":"2022-01-17","actual":[111.30626491,6.142857142857143,1135.4312715130227],"pred":[158.83991460120922,5.762018813920997,1278.702986374492],"error":[-47.53364969120922,0.38083832893614655,-143.27171486146926]}],"decision":"SCM_HOLD_POOR_PREFIT"},{"week":"2022-01-24","code":"22","raw_rmse":[18.648224580321127,0.5252163368985475,185.48439534187065],"standardized_rmse":[46.73607088408344,0.5908182161030683,3.766809175451795],"squared_error_share":[0.9933882439645918,0.00015875315809080187,0.006453002877317394],"combined_rmse":27.072730678740303,"weekly":[{"week":"2021-12-27","actual":[0.63754385,12.142857142857142,82.381752940671],"pred":[1.490724114870811,12.68389985597463,94.10351919162089],"error":[-0.853180264870811,-0.5410427131174878,-11.721766250949884]},{"week":"2022-01-03","actual":[11.89181132,9.714285714285714,189.1523790461818],"pred":[17.52326036417444,9.142717427561552,257.0089859314521],"error":[-5.63144904417444,0.5715682867241618,-67.85660688527031]},{"week":"2022-01-10","actual":[70.73673679,6.571428571428571,310.7224219544052],"pred":[63.205428817518225,7.24758072027703,511.3143609987795],"error":[7.53130797248177,-0.676152148848459,-200.59193904437427]},{"week":"2022-01-17","actual":[190.7435369,5.571428571428571,582.3079437578738],"pred":[154.6621928935123,5.735164792167295,886.6741684769636],"error":[36.08134400648771,-0.1637362207387234,-304.3662247190898]}],"decision":"SCM_HOLD_POOR_PREFIT"}],"decision":"M12 retain 3 August candidates (22/25 priority, 09 conditional), hold 6 January candidates; M08/M09 prioritize regional E01/E02 design subject to pretrend, confounding, repeated exposure and measurement QA; M10 conditional short daily E01 proxy, no clean long post controls; M11 auxiliary only. No formal effects estimated. No claim of causal source of prediction errors.","analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第380段階：H01 DID・固定効果の事前推移と政策変動検査
{"recorded_jst":"2026-12-19T20:55:38.963+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","definition":"Same 15 event windows as stage367; four preweeks only for outcome diagnostics; unweighted treated-control gap changes divided by pooled control within-region weekly change population SD; descriptive, not parallel trend proof or formal test. M09 complete ADB rows, prior cases, clean policy bounds; count within-region and within-week exposure variation, not causal identification.","metric_order":["residential mobility percentage points","weekly cases per100k"],"events":[{"week":"2021-01-04","treated":4,"controls":36,"stats":[{"gap":[3.333333333333335,2.908730158730157,3.4325396825396814,3.26190476190477],"delta":[-0.424603174603178,0.5238095238095246,-0.1706349206349116],"control_change_sd":6.28427487727758,"max_abs_standardized_gap_change":0.08335242077069119},{"gap":[10.108224554444444,13.79109191111111,18.82785369861111,23.042124242777778],"delta":[3.682867356666666,5.0367617875000015,4.214270544166666],"control_change_sd":3.0976648816246186,"max_abs_standardized_gap_change":1.6259866641411491}]},{"week":"2021-01-11","treated":7,"controls":36,"stats":[{"gap":[0.6077097505668934,0.8509070294784569,0.9098639455782411,0.6604308390022684],"delta":[0.2431972789115635,0.05895691609978426,-0.24943310657597273],"control_change_sd":8.90322239330406,"max_abs_standardized_gap_change":0.028016048073062454},{"gap":[9.893780902896825,11.395516831468253,13.474504772777777,21.70763938904763],"delta":[1.5017359285714278,2.0789879413095242,8.23313461626985],"control_change_sd":5.208063961129939,"max_abs_standardized_gap_change":1.580843606706319}]},{"week":"2021-04-05","treated":3,"controls":38,"stats":[{"gap":[1.2681704260651632,1.418546365914787,1.7155388471177937,1.5914786967418562],"delta":[0.15037593984962383,0.2969924812030067,-0.12406015037593754],"control_change_sd":0.4570964119219251,"max_abs_standardized_gap_change":0.6497370652161996},{"gap":[6.3898453165789455,12.37806619754386,20.107770652719296,27.485220929298247],"delta":[5.988220880964915,7.729704455175435,7.377450276578951],"control_change_sd":2.9620242426007275,"max_abs_standardized_gap_change":2.609602022834415}]},{"week":"2021-04-12","treated":2,"controls":36,"stats":[{"gap":[0.9206349206349196,1.4404761904761898,1.670634920634921,1.7063492063492074],"delta":[0.5198412698412702,0.23015873015873112,0.035714285714286476],"control_change_sd":0.5060107342633361,"max_abs_standardized_gap_change":1.0273324944342712},{"gap":[7.399462067222222,15.707695366666668,22.17865585888889,29.202797652777775],"delta":[8.308233299444446,6.470960492222224,7.024141793888884],"control_change_sd":3.612217711960394,"max_abs_standardized_gap_change":2.3000366982131504}]},{"week":"2021-04-19","treated":5,"controls":36,"stats":[{"gap":[2.454761904761905,2.29920634920635,2.5920634920634926,2.763492063492062],"delta":[-0.155555555555555,0.2928571428571427,0.1714285714285695],"control_change_sd":0.3553132638490888,"max_abs_standardized_gap_change":0.8242223768531397},{"gap":[6.125996818666666,5.040495451888888,4.539605348777777,5.679446487444446],"delta":[-1.0855013667777778,-0.5008901031111108,1.139841138666669],"control_change_sd":3.8275027664759285,"max_abs_standardized_gap_change":0.2978028255525331}]},{"week":"2021-05-03","treated":3,"controls":27,"stats":[{"gap":[0.43915343915343996,0.35449735449735487,0.22222222222222232,0.08994708994708933],"delta":[-0.0846560846560851,-0.13227513227513255,-0.132275132275133],"control_change_sd":1.7484511056136174,"max_abs_standardized_gap_change":0.0756527487960329},{"gap":[0.25636621111111246,0.6215932962962967,3.188593383333334,8.543487807037035],"delta":[0.3652270851851842,2.5670000870370373,5.354894423703701],"control_change_sd":4.91964424164979,"max_abs_standardized_gap_change":1.0884718814358723}]},{"week":"2021-05-10","treated":6,"controls":27,"stats":[{"gap":[0.28306878306878325,0.5079365079365075,0.5423280423280419,0.8994708994709022],"delta":[0.22486772486772422,0.03439153439153442,0.3571428571428603],"control_change_sd":2.323951565987679,"max_abs_standardized_gap_change":0.15367913099818611},{"gap":[0.054599712962962954,3.915850110000001,11.493919605370365,18.068432512037038],"delta":[3.861250397037038,7.5780694953703645,6.574512906666673],"control_change_sd":5.740293934974525,"max_abs_standardized_gap_change":1.320153563774604}]},{"week":"2021-08-02","treated":8,"controls":28,"stats":[{"gap":[0.4260204081632648,0.3214285714285725,0.6964285714285721,1.0765306122448988],"delta":[-0.1045918367346923,0.37499999999999956,0.3801020408163267],"control_change_sd":2.380371649294274,"max_abs_standardized_gap_change":0.15968180470012666},{"gap":[2.192683266964285,2.5084451433928567,5.987005656071427,19.390117086607148],"delta":[0.3157618764285717,3.4785605126785706,13.40311143053572],"control_change_sd":4.4645408270785145,"max_abs_standardized_gap_change":3.00212540318651}]},{"week":"2021-08-16","treated":10,"controls":14,"stats":[{"gap":[0.7142857142857144,0.7081632653061227,0.9061224489795916,1.5081632653061234],"delta":[-0.006122448979591688,0.19795918367346887,0.6020408163265318],"control_change_sd":3.893280246738313,"max_abs_standardized_gap_change":0.15463587981648783},{"gap":[0.08775907414285644,0.6668485654285679,8.33312517842857,18.541150936285714],"delta":[0.5790894912857114,7.666276613000003,10.208025757857143],"control_change_sd":6.456411756746997,"max_abs_standardized_gap_change":1.5810679588689}]},{"week":"2021-08-23","treated":4,"controls":14,"stats":[{"gap":[0.5510204081632661,1.0204081632653064,1.1224489795918373,2.066326530612244],"delta":[0.4693877551020402,0.10204081632653095,0.9438775510204067],"control_change_sd":4.456484599586123,"max_abs_standardized_gap_change":0.21179867896504465},{"gap":[-0.5581211360714295,1.2230414789285717,7.826407509285705,31.618395673928575],"delta":[1.7811626150000013,6.603366030357133,23.79198816464287],"control_change_sd":12.31522125497418,"max_abs_standardized_gap_change":1.9319172325087677}]},{"week":"2022-01-03","treated":3,"controls":44,"stats":[{"gap":[-0.2987012987012978,-0.2359307359307361,0.0887445887445879,-1.0346320346320343],"delta":[0.0627705627705617,0.324675324675324,-1.1233766233766223],"control_change_sd":4.088982344774859,"max_abs_standardized_gap_change":0.27473256880459235},{"gap":[0.1455108811363635,0.05180548348484837,2.469266745227272,7.3946510913636345],"delta":[-0.09370539765151514,2.4174612617424236,4.9253843461363624],"control_change_sd":0.956852249255154,"max_abs_standardized_gap_change":5.147486824606879}]},{"week":"2022-01-17","treated":13,"controls":13,"stats":[{"gap":[0.9120879120879106,0.3186813186813158,1.0989010989011003,0.9010989010989006],"delta":[-0.5934065934065949,0.7802197802197846,-0.19780219780219976],"control_change_sd":5.583095341164793,"max_abs_standardized_gap_change":0.13974681293137448},{"gap":[0.778809272307692,0.8782095407692306,4.077930535384617,29.167770670000003],"delta":[0.0994002684615386,3.199720994615386,25.089840134615386],"control_change_sd":21.393863479247518,"max_abs_standardized_gap_change":1.1727587286397823}]},{"week":"2022-01-24","treated":18,"controls":12,"stats":[{"gap":[-0.5039682539682548,0.1269841269841283,0.043650793650793496,0.2817460317460325],"delta":[0.6309523809523832,-0.08333333333333481,0.23809523809523903],"control_change_sd":1.1494244728539873,"max_abs_standardized_gap_change":0.5489289604089835},{"gap":[1.2025068924999998,4.838428783333333,25.525236512777774,79.90589084194445],"delta":[3.635921890833333,20.68680772944444,54.38065432916668],"control_change_sd":35.93685256784983,"max_abs_standardized_gap_change":1.5132280776813831}]},{"week":"2022-01-31","treated":1,"controls":11,"stats":[{"gap":[-0.9740259740259747,-0.5714285714285712,0.2727272727272734,-0.025974025974026205],"delta":[0.4025974025974035,0.8441558441558445,-0.2987012987012996],"control_change_sd":1.1930314960623958,"max_abs_standardized_gap_change":0.7075721361439188},{"gap":[-5.692423243636362,37.54359453454545,85.66669095818185,121.13642822727272],"delta":[43.23601777818181,48.1230964236364,35.46973726909087],"control_change_sd":47.23459229684344,"max_abs_standardized_gap_change":1.0188104540250755}]},{"week":"2022-02-07","treated":1,"controls":11,"stats":[{"gap":[-0.7142857142857135,-0.012987012987012214,-0.16883116883116944,-0.15584415584415634],"delta":[0.7012987012987013,-0.15584415584415723,0.012987012987013102],"control_change_sd":1.1387832413823293,"max_abs_standardized_gap_change":0.6158315962284615},{"gap":[-24.99083492545455,-32.64231865181816,-46.337591422727286,4.058650299090971],"delta":[-7.651483726363608,-13.695272770909128,50.39624172181826],"control_change_sd":54.59491412212752,"max_abs_standardized_gap_change":0.9230940744605453}]}],"panel":{"rows":3901,"regions":47,"weeks":83,"mixed_regions":41,"mixed_weeks":49,"active":820},"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0}


## 第381段階：H01 固定効果残余変動・政策区分検査
{"recorded_jst":"2026-12-19T20:57:46.911+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","metric_order":["any policy","emergency days/7","priority days/7","prior week cases per100k","prior four week mean cases per100k"],"method":"Alternating region/week demeaning to tolerance 1e-10; exposure and prior case covariate diagnostics only, no outcome regression. ADB complete versus no test requirement; no mixing of test series.","all":{"n":5640,"regions":47,"weeks":120,"exposure_counts":{"emergency":315,"priority":527,"both":22},"residual_sd":[0.2445599197505042,0.17438463076108343,0.1997775778799714,87.25960379692052,78.41685519455156],"residual_variance_fraction":[0.4813576561076608,0.6629680603642205,0.5653163077956772,0.10308504883483928,0.09343310623263884],"correlation":[[1,0.505583315028924,0.6487794293048823,0.04804246141265856,0.05198818311548648],[0.505583315028924,1,-0.2486719058937188,-0.0048415106336247935,-0.005819937908686505],[0.6487794293048823,-0.2486719058937188,1,0.05901938884659902,0.06252714723796528],[0.04804246141265856,-0.0048415106336247935,0.05901938884659902,1,0.8530682378654395],[0.05198818311548648,-0.005819937908686505,0.06252714723796528,0.8530682378654395,1]]},"adb":{"n":3901,"regions":47,"weeks":83,"exposure_counts":{"emergency":315,"priority":527,"both":22},"residual_sd":[0.2780486262615826,0.20206595917971645,0.2361213710727395,49.40568622729866,43.998526076017136],"residual_variance_fraction":[0.4656802906880006,0.6314182634338891,0.5700264179749168,0.21131571998957413,0.19300959709746232],"correlation":[[1,0.467955882736452,0.6409710750123687,0.10432729838381304,0.12499602344208309],[0.467955882736452,1,-0.29461689860602613,-0.013600969331601537,-0.006491686801255071],[0.6409710750123687,-0.29461689860602613,1,0.12761543628427416,0.1408915268325913],[0.10432729838381304,-0.013600969331601537,0.12761543628427416,1,0.8588906052501667],[0.12499602344208309,-0.006491686801255071,0.1408915268325913,0.8588906052501667,1]]},"excluded_for_adb":1739,"analysis_permission":"NOT_AUTHORIZED","formal_promotions":0,"design":"Total policy effect: exclude post-policy mobility and testing if mediator; pre-policy case/test covariates only with explicit timing, prior cases may be affected by earlier interventions. E01 mobility outcome, E02 mobility exposure with prior confounding and policy history; not formal mediation."}


## 第382段階：H01 標本統一・E01/E02手法適格性
{"recorded_jst":"2026-12-19T21:00:01.587+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","designs":[{"edge":"E01","lag":0,"all":{"n":5640,"active":820,"regions":47,"weeks":120,"first":"2020-06-08","last":"2022-09-19"},"matched":{"n":3948,"active":820,"regions":47,"weeks":84,"first":"2020-06-08","last":"2022-05-02"},"excluded":{"n":1692,"active":0,"regions":47,"weeks":36,"first":"2020-08-10","last":"2022-09-19"},"test_timing":"t-1 only; may reflect earlier policy; no contemporaneous or future test adjustment"},{"edge":"E01","lag":1,"all":{"n":5593,"active":820,"regions":47,"weeks":119,"first":"2020-06-08","last":"2022-09-12"},"matched":{"n":3948,"active":820,"regions":47,"weeks":84,"first":"2020-06-08","last":"2022-05-02"},"excluded":{"n":1645,"active":0,"regions":47,"weeks":35,"first":"2020-08-10","last":"2022-09-12"},"test_timing":"t-1 only; may reflect earlier policy; no contemporaneous or future test adjustment"},{"edge":"E02","lag":1,"all":{"n":5593,"active":820,"regions":47,"weeks":119,"first":"2020-06-08","last":"2022-09-12"},"matched":{"n":3948,"active":820,"regions":47,"weeks":84,"first":"2020-06-08","last":"2022-05-02"},"excluded":{"n":1645,"active":0,"regions":47,"weeks":35,"first":"2020-08-10","last":"2022-09-12"},"test_timing":"t-1 only; may reflect earlier policy; no contemporaneous or future test adjustment"},{"edge":"E02","lag":2,"all":{"n":5546,"active":820,"regions":47,"weeks":118,"first":"2020-06-08","last":"2022-09-05"},"matched":{"n":3948,"active":820,"regions":47,"weeks":84,"first":"2020-06-08","last":"2022-05-02"},"excluded":{"n":1598,"active":0,"regions":47,"weeks":34,"first":"2020-08-10","last":"2022-09-05"},"test_timing":"t-1 only; may reflect earlier policy; no contemporaneous or future test adjustment"}],"matrix":{"E01":["D","H","C","C","C","C","C","C","C","C","C","C"],"E02":["D","H","C","C","C","C","C","H","C","H","H","H"]},"legend":{"D":"descriptive candidate","C":"conditional candidate, not authorized","H":"hold for this edge/design"},"notes":["E01 regional residential mobility proxy; direct survey separate. E02 mobility exposure and reported cases, not infection incidence; policy DID/ITS/PSM/SCM cannot identify mobility effect by itself.","M02 comparable 2017–19 baseline absent; M08 pretrend, M11 balance and M12 prefit unresolved; M10 concurrent interventions; M09 time-varying confounding. M03–07 outcome diagnostics pending authorization.","A full eligible sample without tests; B same sample as C without tests; C prior-week ADB test adjustment only when estimand permits. Prior-week tests can be affected by previous policy. No mixing definitions."],"formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第383段階：H01 全8関係のv1.3手法適格性
{"recorded_jst":"2026-12-19T21:02:20.991+09:00","source":"data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv","blob":"9e115ed994e6c3a7872857cab389f1faa193861b","rows":126,"columns":108,"counts":{"E03":[{"lag":0,"n":126,"pre":124},{"lag":1,"n":125,"pre":123},{"lag":2,"n":124,"pre":122},{"lag":3,"n":123,"pre":121}],"E04_second":[{"lag":0,"n":78,"pre":76},{"lag":1,"n":77,"pre":75},{"lag":2,"n":76,"pre":74},{"lag":3,"n":75,"pre":73}],"E05_second":[{"lag":0,"n":78,"pre":76},{"lag":1,"n":77,"pre":75},{"lag":2,"n":76,"pre":74},{"lag":3,"n":75,"pre":73}],"E06":[{"lag":0,"n":125,"pre":123},{"lag":1,"n":124,"pre":122},{"lag":2,"n":123,"pre":121},{"lag":3,"n":122,"pre":120}],"E07":[{"lag":0,"n":126,"pre":124},{"lag":1,"n":125,"pre":123},{"lag":2,"n":124,"pre":122},{"lag":3,"n":123,"pre":121}],"E08":[{"lag":0,"n":125,"pre":123},{"lag":1,"n":124,"pre":122},{"lag":2,"n":123,"pre":121},{"lag":3,"n":122,"pre":120}]},"matrix":{"E01":["D","H","C","C","C","C","C","C","C","C","C","C"],"E02":["D","H","C","C","C","C","C","H","C","H","H","H"],"E03":["D","H","P","P","P","P","P","H","H","H","H","H"],"E04":["D","H","P","P","P","P","P","H","H","H","H","H"],"E05":["D","H","P","P","P","P","P","H","H","H","H","H"],"E06":["D","H","P","P","P","P","P","H","H","H","H","H"],"E07":["D","H","P","P","P","P","P","H","H","H","H","H"],"E08":["D","H","P","P","P","P","P","H","H","H","H","H"]},"legend":{"D":"descriptive candidate only","C":"conditional candidate","P":"proxy association only, conditional","H":"hold"},"limits":{"E03":"case reports versus prevalent severe stock; direct cohort composite separate","E04":"weekly second dose flow not vaccinated population; direct age/status rate snapshot only","E05":"dose flow versus severe stock; Osaka/Kita/Hiroshima local cohorts separate, no pooling","E06":"national severe stock versus selected FDMA centers; G-MIS snapshots separate","E07":"stock versus reported death, no patient linkage","E08":"selected FDMA centers versus national reported deaths; no causal attribution"},"notes":"M02 no comparable baseline; M08–12 no identified intervention/comparison design for these exact exposures in current national series. M06/07 require covariate and residual QA, not approved. Counts are numeric coverage only, not independent n or analysis. E04/05 weekly second dose series illustrative, not vaccine effectiveness. Prior direct supplement evidence retained.","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED","next":"Finalize H01 direct versus proxy evidence and prioritize only actionable missing data before transition per canonical plan."}


## 第384段階：H01 直接測定・代理指標の整理と補完優先順位
{"recorded_jst":"2026-12-19T21:08:32.942+09:00","edges":[{"edge":"E01","direct":"survey self-reported behavior; policy timing","proxy":"residential mobility","use":"conditional regional policy design; survey triangulation","gap":"validate policy boundaries and survey definitions; no more donor enumeration"},{"edge":"E02","direct":"survey behavior and later reported cases, not linked individuals","proxy":"residential mobility and reported cases","use":"conditional ecological association","gap":"retain test definition and prior incidence sensitivity; no claim of true infection"},{"edge":"E03","direct":"local diagnosed cohorts severe-or-death composite","proxy":"weekly prevalent severe stock","use":"separate cohort description and stock association","gap":"seek incident severe onset with date, age, region and denominator; do not infer from stock differences"},{"edge":"E04","direct":"national one-week age/status reported case rates","proxy":"dose flow and reported cases","use":"snapshot description only for direct rates","gap":"seek repeated comparable age/status rates with known denominator and classification"},{"edge":"E05","direct":"Osaka two diagnosed cohorts; Kita notification severity; Hiroshima follow-up; NIID published adjusted OR","proxy":"dose flow and severe stock","use":"separate cohort descriptions, no pooled VE","gap":"seek dose-specific severe incidence and fixed follow-up; preserve unknown status"},{"edge":"E06","direct":"FDMA difficulty counts and G-MIS occupancy directly measure distinct strain dimensions","proxy":"national severe stock paired with selected centers","use":"ecological association only","gap":"match prefecture severe stock, FDMA coverage and denominator; G-MIS reporting scope"},{"edge":"E07","direct":"no linked severe-onset-to-death cohort verified","proxy":"national severe stock and death reports","use":"ecological association only","gap":"seek linked onset/outcome follow-up; do not treat composite as death transition"},{"edge":"E08","direct":"no linked strain-attributable mortality verified","proxy":"FDMA/G-MIS versus death reports","use":"ecological association only","gap":"match regional population and timing; clinical attribution requires separate evidence"}],"files":[{"path":"data/analysis_ready/H01_MHLW_3PREF_AGE_BIMONTH_SEVERE_DEATH_SUPPLEMENT_20261219.csv","blob":"b9877b69b75a52b2ef211799c3d73b0dbc70c7eb","rows":40},{"path":"data/analysis_ready/H01_MHLW_VAX_HISTORY_AGE_CASES_WEEK_20220418_20220424_CANDIDATE.csv","blob":"eca2458870dfb6ad5edd4fa9d5475309651060a6","rows":41},{"path":"data/analysis_ready/H01_OSAKA_VAX_HISTORY_AGE_SEVERE_DEATH_COHORT_202204_CANDIDATE.csv","blob":"46ad460b6bf212c12bb1391c64e79ee45700bdff","rows":24},{"path":"data/analysis_ready/H01_OSAKA_VAX_HISTORY_AGE_SEVERE_DEATH_COHORT_202206_CANDIDATE.csv","blob":"92d57446e94fbcf243ac854e5562dd7d40d3e08b","rows":24},{"path":"data/analysis_ready/H01_KITA_HERSYS_VRS_VAX_HISTORY_SEVERITY_MISSINGNESS_20220101_20220207_CANDIDATE.csv","blob":"661a2b9bcd8a1a83121bb5e8550cc903ad8a0060","rows":3},{"path":"data/analysis_ready/H01_HIROSHIMA_INITIAL_MILD_FOLLOWUP_20220223_CANDIDATE.csv","blob":"6f3f38bf71e4361ceba0334ecf78e26e499531e1","rows":56},{"path":"data/analysis_ready/H01_HIROSHIMA_RISK_COUNT_FOLLOWUP_20220223_CANDIDATE.csv","blob":"b07ff35c0837339412a2848c1ffcefc5a6098fcc","rows":68},{"path":"data/analysis_ready/H01_HIROSHIMA_OBESITY_ADJUSTED_OR_20220223_CANDIDATE.csv","blob":"1053a3d15df4c51df199bfd98ca1c7182c4c38eb","rows":72}],"counts":{"D":8,"H":42,"C":16,"P":30},"priority":[{"rank":1,"edges":["E03","E05","E07"],"target":"incident severe and linked outcomes, compatible definitions"},{"rank":2,"edges":["E04"],"target":"repeated age/status rates with denominators"},{"rank":3,"edges":["E06","E08"],"target":"regional severe stock, strain and death harmonization using existing sources first"}],"stop_rule":"One targeted acquisition/feasibility pass per priority; if unavailable record scope and retain proxy/hold, do not repeat unchanged QA. No formal analysis or promotion. Transition only per canonical plan after gap disposition.","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED","external_search":false}


## 第385段階：H01 患者転帰補完資料の取得可能性確認
{"recorded_jst":"2026-12-19T21:11:01.336+09:00","sources":[{"url":"https://icrown-portal.jihs.go.jp/coviregi/","n":93777,"facilities":648,"as_of":"2024-05-13","scope":"voluntary inpatient registry; individual data not acquired"},{"url":"https://www.tandfonline.com/doi/10.1080/22221751.2022.2155250","n":937758,"edge":"E03","scope":"claims cohort outpatient and inpatient, published study only"},{"url":"https://www.mhlw.go.jp/content/10900000/001169806.pdf#page=16","n":19879,"edge":"E05","scope":"inpatient mortality regression, not incident severe outcome; excludes unknown vaccination history/date"},{"url":"https://doi.org/10.1093/ofid/ofac638","n":56986,"edge":"E07","scope":"4C mortality risk strata, not actual severe onset linkage; official summary https://icrown-portal.jihs.go.jp/coviregi/achievements/"},{"url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC12358257/","n":58175,"edge":"E08","scope":"registry inpatients May 2020-Nov 2022; all-cause in-hospital mortality; published association only","reported_or":[{"occupancy":"25–<50%","or":1.35,"ci":[1.19,1.54]},{"occupancy":"50–<75%","or":1.89,"ci":[1.66,2.16]},{"occupancy":">=75%","or":2.16,"ci":[1.8,2.58]}],"reference":"<25%","summary_url":"https://icrown-portal.jihs.go.jp/coviregi/achievements/"},{"url":"https://www.mhlw.go.jp/content/10900000/000987073.pdf#page=3","scope":"death cases only, severity defined by oxygen/intubation/ECMO; not denominator for mortality risk"},{"url":"https://www.ncgm.go.jp/pressrelease/2021/20220331.html","scope":"public aggregate dashboard, region and period filters, not verified downloadable individual records"}],"disposition":"Targeted public-source pass completed; no downloadable patient-level dataset with linked onset, severe onset, vaccine status and death verified. Retain E03/E05/E07 hold and existing proxy candidates. E08 published corroboration only; no causal attribution. No new CSV because no raw data acquired. Next priority E04 repeated age/status rates.","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第386段階：H01 E04 接種歴別陽性報告率の複数週補完
{"recorded_jst":"2026-12-19T21:12:59.368+09:00","path":"data/analysis_ready/H01_MHLW_VAX_HISTORY_AGE_CASES_WEEK_20220530_20220612_CANDIDATE.csv","blob":"7d1a974a85fe0fa430f98dc0867852272287b960","readback":true,"rows":82,"qa":{"PASS":60,"UNKNOWN_DENOMINATOR":20,"SUPPRESSED_DENOMINATOR":2},"weekly_totals":[112101,90042],"sources":[{"start":"2022-03-28","url":"https://www.mhlw.go.jp/content/10900000/000928854.pdf#page=2"},{"start":"2022-04-18","url":"https://www.mhlw.go.jp/content/10900000/000937646.pdf#page=3"},{"start":"2022-05-02","url":"https://www.mhlw.go.jp/content/10900000/000940730.pdf#page=2"},{"start":"2022-05-09","url":"https://www.mhlw.go.jp/content/10900000/000942849.pdf#page=2"},{"start":"2022-05-30","url":"https://www.mhlw.go.jp/content/10900000/000955788.pdf#page=2"},{"start":"2022-06-06","url":"https://www.mhlw.go.jp/content/10900000/000955788.pdf#page=3"},{"start":"2022-06-20","url":"https://www.mhlw.go.jp/content/10900000/000964387.pdf#page=4"},{"start":"2022-06-27","url":"https://www.mhlw.go.jp/content/10900000/000964387.pdf#page=3"}],"limitations":"Text extraction only; visual QA pending. Unknown and suppressed denominators retained blank. Classification change, end-week VRS denominator, no time-since-dose adjustment. June 27-29 three days excluded from weekly comparison.","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第387段階：提供PDFによるE04追加4週の抽出
{"recorded_jst":"2026-12-19T21:18:02.187+09:00","path":"data/analysis_ready/H01_MHLW_VAX_HISTORY_AGE_CASES_FOUR_ADDITIONAL_WEEKS_20261219_CANDIDATE.csv","blob":"1f33d61773139c3eb714145ab307c44c620c818e","readback":true,"rows":164,"qa":{"PASS":121,"UNKNOWN_DENOMINATOR":40,"SUPPRESSED_DENOMINATOR":3},"weeks":[{"start":"2022-03-28","end":"2022-04-03","epoch":"PRE_CHANGE","url":"https://www.mhlw.go.jp/content/10900000/000928854.pdf#page=2","total":275441},{"start":"2022-05-02","end":"2022-05-08","epoch":"POST_CHANGE","url":"https://www.mhlw.go.jp/content/10900000/000940730.pdf#page=2","total":182520},{"start":"2022-05-09","end":"2022-05-15","epoch":"POST_CHANGE","url":"https://www.mhlw.go.jp/content/10900000/000942849.pdf#page=2","total":221953},{"start":"2022-06-20","end":"2022-06-26","epoch":"POST_CHANGE","url":"https://www.mhlw.go.jp/content/10900000/000964387.pdf#page=4","total":96087}],"total_weeks":7,"total_rows":287,"limitations":"Nonconsecutive weeks; classification change by ADB submission date; March and April pre-change, May and June post-change. 0–11 special aggregate; unknown denominator blank; negative residual denominator suppressed; no individual exposure or time since dose. June 20 table visual pending; earlier two June weeks visual pending. No formal analysis.","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第388段階：E04全287行の内部数値監査（原典画像残存）
{"recorded_jst":"2026-12-19T21:22:20.231+09:00","rows":287,"weeks":7,"valid_rates":212,"missing_rates":75,"unknown_category":70,"suppressed":5,"duplicate_week_age_category":0,"validation_violations":0,"weekly_totals":[275441,244312,182520,221953,112101,90042,96087],"visual_verified_previous":164,"visual_pending":123,"method_eligibility":"M01 conditional descriptive only; M02-M12 hold for direct snapshot dataset alone; existing proxy matrix unchanged","limitations":"Internal arithmetic QA only; visual pending for May 30, June 6, June 20. Nonconsecutive weeks; classification epochs separate; no individual linkage or time since dose adjustment.","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED","next":"Complete remaining three original table image checks, then E06/E08 regional harmonization per stage 384."}


## 第389段階：E04原典画像照合完了
{"recorded_jst":"2026-12-19T21:23:34.644+09:00","visual_checked_this_stage":123,"cumulative":287,"valid_rates":212,"source_pages":["https://www.mhlw.go.jp/content/10900000/000955788.pdf#page=2","https://www.mhlw.go.jp/content/10900000/000955788.pdf#page=3","https://www.mhlw.go.jp/content/10900000/000964387.pdf#page=4"],"files":[{"path":"data/analysis_ready/H01_MHLW_VAX_HISTORY_AGE_CASES_WEEK_20220530_20220612_CANDIDATE.csv","n":82,"commit":"a523c8140f0cfb5e222cd2d1c857f2d85cd791fb","blob":"85f12e0fa8941ef1f7879f7b325640898ebfeb24","readback":true},{"path":"data/analysis_ready/H01_MHLW_VAX_HISTORY_AGE_CASES_FOUR_ADDITIONAL_WEEKS_20261219_CANDIDATE.csv","n":41,"commit":"b6a2ab1d0f7600154e19f8306e3da9df483d047d","blob":"82c4970fb92a4cb6a682f17f107d046bca18a28d","readback":true}],"limitations":"0–11 only one published category; unknown and suppressed denominators unchanged; no causal VE; nonconsecutive weeks and classification epochs separate","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED","next":"E06/E08 regional harmonization using existing sources per stage 384"}


## 第390段階：E06/E08既存地域粒度全行監査
{"recorded_jst":"2026-12-19T21:26:25.372+09:00","audit":[["E00-7",1097,"national","2ceffdc980418926c01246d2630d01c1728ba976"],["E00-8",2190,"national","e52572e0e334d03fe923e82f91259551f73c142e"],["DERIVED-BED-OCCUPANCY",1974,"prefecture snapshot","de9c8767c8ce6c388f9acd8aa927a2764dea382a"],["H01_GOOGLE_MOBILITY_FDMA_PREFECTURE_WEEK_CANDIDATE_20261218",5922,"prefecture partial FDMA","6a0e4939062bf79d8f9232d288e9530131242754"]],"malformed_rows":0,"regional_direct_join_rows":0,"scope":"four existing CSVs only; no regional severe/death in E00-7/8; no national replication; G-MIS reporting facility scope unverified","next":"Targeted search for regional severe stock and death reports, then disposition per stage 384; no repeated existing QA","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第391段階：E06/E08地域別一次資料特定
{"recorded_jst":"2026-12-19T21:27:50.898+09:00","sources":[{"url":"https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00023.html","scope":"weekly prefectural療養状況 survey PDF and XLS, severe stock and bed capacity"},{"url":"https://www.mhlw.go.jp/content/10900000/000985103.pdf","date":"2022-08-31","scope":"47 prefectures, corrected 2022-09-28"},{"url":"https://www.mhlw.go.jp/stf/covid-19/open-data.html","scope":"cumulative death download entry; regional columns not yet verified"},{"url":"https://www.mhlw.go.jp/content/000830401.pdf","scope":"HER-SYS severe definition and reporting suppression"}],"disposition":"E06 source located; raw XLS not acquired, E08 regional death columns unverified. Do not infer independent association from occupancy ratio containing severe count. Next acquire actual weekly XLS and death CSV, match dates and definitions; no repeated source search.","new_rows":0,"formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第392段階：地域別重症者実測値47県抽出
{"recorded_jst":"2026-12-19T21:28:52.092+09:00","path":"data/analysis_ready/H01_MHLW_PREFECTURE_SEVERE_STOCK_20220831_CANDIDATE.csv","rows":47,"sums":[1577,1571,4878,5563],"rate_checks":47,"readback":true,"blob":"1fd6db09617ae8c1e7a591e4febdcddc15bb1624","death_csv":"https://covid19.mhlw.go.jp/public/opendata/deaths_cumulative_daily.csv","death_csv_status":"inaccessible via web; columns unverified","limitations":"single snapshot PDF text, visual pending, XLS not obtained, no join yet; all-bed occupancy includes severe patients","next":"verify image and join existing prefecture-week by explicit snapshot week; expand only if feasible; otherwise stop rule","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第393段階：地域別重症者原典画像照合・47県週結合
{"recorded_jst":"2026-12-19T21:29:57.798+09:00","path":"data/analysis_ready/H01_SEVERE_STOCK_FDMA_PREFECTURE_WEEK_20220831_CANDIDATE.csv","rows":47,"week":["2022-08-29","2022-09-04"],"snapshot":"2022-08-31 00:00 JST","visual_verified":47,"source_blob":"c2de01f2c04005b0aa0ea72beb14367bc08baa68","join_blob":"d55939104720f5d47281954956ab0985ae2beb1f","readback":[true,true],"limitations":"single cross section; partial FDMA coverage; week includes days after snapshot; no temporal causality; occupancy mechanically related; regional deaths not acquired; no expansion in this stage","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED","next":"apply stage 384 stop rule and reconcile H01 remaining gaps and method eligibility before transition"}


## 第394段階：H01補完作業の収束判定
{"recorded_jst":"2026-12-19T21:31:08.626+09:00","scope":"H01 E01–E08 gap disposition, not formal adoption","matrix":{"E01":["D","H","C","C","C","C","C","C","C","C","C","C"],"E02":["D","H","C","C","C","C","C","H","C","H","H","H"],"E03":["D","H","P","P","P","P","P","H","H","H","H","H"],"E04":["D","H","P","P","P","P","P","H","H","H","H","H"],"E05":["D","H","P","P","P","P","P","H","H","H","H","H"],"E06":["D","H","P","P","P","P","P","H","H","H","H","H"],"E07":["D","H","P","P","P","P","P","H","H","H","H","H"],"E08":["D","H","P","P","P","P","P","H","H","H","H","H"]},"counts":{"D":8,"H":42,"C":16,"P":30},"additional_designs":{"E04":{"rows":287,"valid_rates":212,"methods":["M01"],"limit":"separate classification epochs; no causal VE"},"E06":{"rows":47,"methods":["M01","M03 conditional","M04 conditional"],"limit":"single snapshot; independent FDMA outcome only, partial coverage, no temporal causality"}},"remaining":{"E01":"survey and mobility distinct","E02":"reported cases not incidence","E03":"incident severe onset unavailable","E04":"individual exposure and time since dose unavailable","E05":"dose-specific severe incidence and follow-up unavailable","E06":"repeated regional severe stock and FDMA denominator unavailable","E07":"linked severe-to-death follow-up unavailable","E08":"regional death series not acquired; published registry association only"},"stop_rule":"All three targeted priority passes completed; suspend unchanged acquisition, reopen only on new source or design need. No claim of full data sufficiency.","next":"H02 medical provision six canonical edges; audit existing candidates and direct gaps before new acquisition; H01 formal analysis requires separate approval","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第395段階：H02既存候補初期監査
{"recorded_jst":"2026-12-19T21:33:54.442+09:00","scope":"H02 initial existing candidate audit, six edges","edges":[["H02-E01","HOLD","admission requests and ambulance requests not verified; positive reports and severe stock not demand"],["H02-E02","HOLD","same demand gap; FDMA difficulty not total demand"],["H02-E03","PROXY_HOLD","1933 previously recorded common rows, G-MIS ready beds vs selected FDMA difficulty; header and 3 rows verified, full audit pending; scope unverified"],["H02-E04","HOLD","FDMA difficulty cannot be both predictor and outcome; independent unmet care needed"],["H02-E05","LITERATURE_ONLY","REQ014 four published cells anxiety vs reduced visits or medication difficulty, not joint avoidance vs unmet care"],["H02-E06","HOLD","HBCR 12 months, 7 complete epi months, registration ratio not diagnosis delay; Takakubo 6 published estimates disease worsening not delay"]],"method_screen":"M01 candidate descriptions only for available proxies; M02–M12 not certified for any direct edge; E03 M03–M07/M09 potential after scope and full numeric QA, no causal design certified","sources":["0b53fec40aaf9b0f42f589cd28fe26e0e83b1f89","2ed2f19dc4c6ce04ff3f5d43f3cec6b19fe231fd","d4c9a7460f80520a3a0a2c43a8cb0eea2a7505f3","cb5a330fad8fa071b7f68abd2b2aef0a974c8cca"],"next":"audit demand variables in existing catalog and full E03 common numeric file; prioritize independent demand and unmet care, then direct diagnosis delay","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## 第396段階：H02医療需要照合・地域パネル全行検査
{"recorded_jst":"2026-12-19T21:36:30.883+09:00","stage":396,"scope":"H02 E01/E02 demand register review and E03 full numeric QA","source_blob":"0b53fec40aaf9b0f42f589cd28fe26e0e83b1f89","register_blob":"2b642f40250d1147c05754a1761aebd3d1afd4d4","rows":1933,"columns":24,"regions":47,"dates":42,"period":["2021-12-01","2024-02-07"],"potential_grid":1974,"qa":{"width_errors":0,"duplicate_keys":0,"missing_or_nonnumeric_primary_four":0,"ratio_errors":0,"week_alignment_errors":0,"agency_count_mismatch":0},"demand":{"REQ005":"single Tokyo referral pathway day 616 per existing register; no time series","REQ006":"e-Stat dispatch count related only; no direct request series"},"limitations":"different G-MIS reporting facilities and selected FDMA headquarters; full grid missing 41; no original source revalidation; all rows HOLD NOT_AUTHORIZED","next":"targeted acquisition of Tokyo admission coordination time series and FDMA demand denominator; if unavailable retain proxy and proceed independent unmet care","formal_promotions":0,"analysis_permission":"NOT_AUTHORIZED"}


## H01優先・仮説移行条件の訂正（ユーザー指示）
{"recorded_jst":"2026-12-19T21:38:05.043+09:00","user_instruction":"H01 formal analysis must be completed before proceeding","active_hypothesis":"H01","H02":"PAUSED","supersedes_transition_stages":[394,395,396],"analysis_permission":"NOT_AUTHORIZED_PENDING_EXPLICIT_APPROVAL","next":"H01 formal analysis design and explicit approval; execute eligible methods, document ineligible methods and unresolved edges; obtain acceptance before H02","formal_analysis_completed":false}


## H01正式分析実行計画案（承認待ち）
{"stage":"H01 formal analysis design proposal","recorded_jst":"2026-12-19T21:41:18.313+09:00","status":"PROPOSED_PENDING_APPROVAL","sources":{"regional":{"path":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1"},"national":{"path":"data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv","blob":"9e115ed994e6c3a7872857cab389f1faa193861b"}},"designs":[["E01","emergency_days_lower/7 and priority_days_lower/7 separately in same model","residential_week_mean","0 primary,1 sensitivity","M09 primary adjusted association; M08/10/11/12 conditional separate event designs"],["E02","residential_week_mean","weekly_positive_reports_per_100k","1 primary,2 sensitivity","M09 adjusted association"],["E03","new_positive_reports_sum","severe_daily_mean","1 primary,0/2/3 sensitivity","M07 proxy"],["E04","vrs_second_week_sum","new_positive_reports_sum","2 primary,0/1/3 sensitivity","M07 proxy; age/status M01 separate"],["E05","vrs_second_week_sum","severe_daily_mean","3 primary,0/1/2 sensitivity","M07 proxy; local cohorts separate"],["E06","severe_daily_mean","transport_difficulty_52_departments_sum","0 primary,1/2/3 sensitivity","M07 proxy; snapshot separate"],["E07","severe_daily_mean","death_report_increment_sum","1 primary,0/2/3 sensitivity","M07 proxy"],["E08","transport_difficulty_52_departments_sum","death_report_increment_sum","1 primary,0/2/3 sensitivity","M07 proxy"]],"rules":["Regional pre-2022-09-26, both exposure and outcome weeks; region and week FE, region-cluster SE; prior-week case rate primary covariate; prior-four-week mean alternative not simultaneous; E02 policy exposure as potential common cause, sensitivity for prior testing separately by source; no contemporaneous testing adjustment for total policy effect.","National pre-change, exact lag keys; season sin/cos and time trend; prior cases only if temporally antecedent and not mediator or redundant exposure; variant shares only after week convention QA, age unavailable explicit limitation; no causal inference. HAC lag 4 weeks proposed, 2/8 sensitivity; counts as counts only if linear assumptions and population scope justified, otherwise descriptive or suitable rates.","M01 descriptive, M03/04/05 association with dependence-aware inference or descriptive only; M06/07 conditional on covariate validity and residual diagnostics; M02 hold absent comparable baseline; M08/10/11/12 E01 only after event-specific design checks; M08 April 14-day post design held due no controls. No automatic promotion of 54 candidates.","Primary family one prespecified coefficient per edge, BH across estimable primary tests, secondary family separately; report effect units, n, CI, raw p and q, missingness, diagnostic failure; no p fabrication. Proposed lags not preregistered, prior exploratory work disclosed.","HOLD source flags must be resolved or explicitly excluded; unverified FDMA provenance and original visual checks not assumed cleared by arithmetic QA. No individual VE, severity risk or fatality inference from stock/flow. No multiplication of edge coefficients or mediation claims without identification.","Completion: all eight edges results or justified nonestimability, 96 method dispositions, sensitivity and network synthesis, ethical judgment separate, user acceptance before H02."],"analysis_permission":"NOT_AUTHORIZED","formal_analysis_completed":false}


## H01正式分析開始承認
{"recorded_jst":"2026-12-19T21:42:15.895+09:00","scope":"H01 only","user_approval":"H01の正式分析実行計画を承認します。正式分析方法論v1.3に従って、E01から正式分析を開始してください。","status":"AUTHORIZED","H02":"PAUSED"}


## H01 E01 M09 初回推定
{"recorded_jst":"2026-12-19T21:42:44.672+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","method":"M09 two-way FE, region clustered CR1, t46 critical 2.012896","n":5773,"regions":47,"weeks":123,"excluded":55,"terms":["emergency full week","priority full week","prior week cases per100k"],"beta":[1.9484492613875326,0.7262027940063298,0.0008679669620325796],"se":[0.16136463801942558,0.075047871618281,0.0002741145762035713],"ci":[[1.6236390269767829,2.2732594957982823],[0.5751392334173785,0.8772663545952811],[0.0003162028280507158,0.0014197310960144434]],"t":[12.074821877349436,9.676527506336813,3.166438553008519],"withinR2":0.18537472761850726,"limitations":"residential mobility proxy; prior cases may reflect earlier policy; no causal identification; source HOLD flags and sensitivity pending; BH pending; no final promotion"}


## H01 E01 M09 感度分析
{"recorded_jst":"2026-12-19T21:45:03.327+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","results":[{"name":"primary","n":5773,"weeks":123,"regions":47,"beta":[1.9484492613875326,0.7262027940063298,0.0008679669620325796],"se":[0.16136463801942558,0.075047871618281,0.0002741145762035713],"ci":[[1.6236390269767829,2.2732594957982823],[0.5751392334173785,0.8772663545952811],[0.0003162028280507158,0.0014197310960144434]],"withinR2":0.18537472761850726,"residual_lag1_uncentered":0.5638391903255577,"pairs":5721,"vif":[1.0649182806337392,1.0687228099528112,1.0037169159044483],"convergence":6},{"name":"lag1","n":5726,"weeks":122,"regions":47,"beta":[1.8019756371833577,0.6450342903932176,0.0006776050307283237],"se":[0.15883937862793182,0.0878017593570956,0.0002850150169665117],"ci":[[1.4822484873007082,2.121702787066007],[0.46829848019035725,0.8217701005960779],[0.00010389944313650022,0.001251310618320147]],"withinR2":0.16172200733654385,"residual_lag1_uncentered":0.546423104582672,"pairs":5674,"vif":[1.065346741473339,1.0691544565024054,1.003706670473035],"convergence":6},{"name":"prior4","n":5640,"weeks":120,"regions":47,"beta":[1.9209736892380933,0.749234457099232,0.0006708547759644515],"se":[0.15190598643177466,0.0746392700852457,0.00034734054385405475],"ci":[[1.6152027367735198,2.2267446417026666],[0.5989933689017213,0.8994755452967427],[-0.00002830561539719995,0.0013700151673261029]],"withinR2":0.1883774923935192,"residual_lag1_uncentered":0.5443164413647043,"pairs":5593,"vif":[1.0660216388219603,1.070169512847607,1.0040266816723973],"convergence":2},{"name":"unadjusted","n":5781,"weeks":124,"regions":47,"beta":[1.9507109284709643,0.7490375981092376],"se":[0.15893409157480942,0.07524615853615911],"ci":[[1.6307931312763966,2.270628725665532],[0.5975749065764371,0.9005002896420382]],"withinR2":0.17528246867357145,"residual_lag1_uncentered":0.5675775796903298,"pairs":5726,"vif":[1.0647789354595283,1.064778935459528],"convergence":7},{"name":"lower_all","n":5781,"weeks":123,"regions":47,"beta":[1.9349722249339807,0.7156730315276109,0.00085628263384328],"se":[0.15653280449680065,0.07375014677885462,0.00027833974039912705],"ci":[[1.6198879688935888,2.2500564809743726],[0.5672216560770416,0.8641244069781802],[0.00029601368375283877,0.0014165515839337213]],"withinR2":0.1791965731079599,"residual_lag1_uncentered":0.5811472097967292,"pairs":5734,"vif":[1.0647615149259029,1.0685763130936006,1.0037258509530704],"convergence":2},{"name":"upper_all","n":5781,"weeks":123,"regions":47,"beta":[1.9517166839552418,0.7199838513526607,0.0008570187385185124],"se":[0.1585221280178959,0.07419007259811271,0.0002776631347637446],"ci":[[1.6326281265565312,2.270805241353952],[0.5706469509802101,0.8693207517251114],[0.00029811172520510993,0.0014159257518319148]],"withinR2":0.18213790163953547,"residual_lag1_uncentered":0.5801968833307095,"pairs":5734,"vif":[1.0649300895450824,1.068742933218016,1.0037192859564101],"convergence":2}],"limitations":"sensitivity estimates conditional on source QA; lag1 uses supplied next-week outcome, not independently verified against keys; no causal claim; BH pending; unadjusted and bound variants exploratory; no final adoption"}


## H01 E01 M01・M03–M06 記述的分析
{"recorded_jst":"2026-12-19T21:49:33.588+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","total":5828,"unique":5828,"width_errors":0,"n":5773,"desc":[{"term":"emergency_days_lower","n":5773,"mean":0.05033283017000322,"sd":0.213677329640473,"min":0,"q1":0,"median":0,"q3":0,"max":1,"zero":5453,"distinct":6},{"term":"priority_days_lower","n":5773,"mean":0.07945856326247804,"sd":0.2629333099334254,"min":0,"q1":0,"median":0,"q3":0,"max":1,"zero":5246,"distinct":7},{"term":"residential_week_mean","n":5773,"mean":5.45643512904902,"sd":2.8292697795068555,"min":-0.7142857142857143,"q1":3.4285714285714284,"median":4.857142857142857,"q3":6.857142857142857,"max":21.571428571428573,"zero":0,"distinct":137},{"term":"prior_1week_reports_per_100k","n":5773,"mean":120.8298379956106,"sd":269.2919717186729,"min":0,"q1":1.13144525,"median":8.43702813,"q3":109.01766202,"max":2407.99336384,"zero":485,"distinct":4830}],"associations":[{"policy":0,"pearson":0.28122693139366156,"spearman":0.2734084426196113,"partial":0.29877084082529665,"lags":[{"lag":0,"n":5773,"r":0.28122693139366156},{"lag":1,"n":5726,"r":0.24565833530182854}]},{"policy":1,"pearson":0.19495259172663726,"spearman":0.2618200785909636,"partial":0.18554712868596596,"lags":[{"lag":0,"n":5773,"r":0.19495259172663726},{"lag":1,"n":5726,"r":0.17540789563736514}]}],"lag_check":{"checked":5781,"mismatch":0},"limitations":"M01/M03/M04/M05/M06 descriptive conditional estimates only; no independent-observation p or CI; partial adjusts prior week case rate only, not other policy or fixed effects; source QA unresolved; M07 next; policy fractions in descriptive statistics; quantiles lower order statistic"}


## H01 E01 M07 重回帰・因果設計一次判定
{"recorded_jst":"2026-12-19T21:52:06.065+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","method":"M07 pooled OLS, CR1 region cluster, t46 CI; prior cases per 100 cases/100k; policy full-week fraction","results":[{"name":"pooled_primary","n":5773,"G":47,"beta":[4.827194568043176,4.023098780087311,2.135834430092274,0.212725831990474],"se":[0.12954260122277875,0.5240134434977562,0.15169114069252576,0.00992726996283625],"ci":[[4.566438784212249,5.0879503518741025],[2.968314215724452,5.0778833444501705],[1.8304959397568514,2.441172920427696],[0.19274326999136077,0.23270839398958726]],"t":[37.263375310348195,7.677472458022039,14.08015273892335,21.42843226655817],"r2":0.1644391440808386,"rmse":2.5868800735851707,"vif":[1.0059935693584114,1.007520365492053,1.0073898461325086],"residual_lag1":0.4367236864690791,"pairs":5721,"residual_max_abs":16.665913260120718},{"name":"season_trend_sensitivity","n":5773,"G":47,"beta":[5.695650785920222,4.0367433824051515,2.1744815657345686,0.3541378095653207,0.19998559841848218,0.2994024074504835,-0.8385896073837635],"se":[0.18751340972572278,0.5073411419862813,0.15396664867685775,0.01648793051893064,0.03706673506613682,0.05869169715193792,0.07397887280776452],"ci":[[5.318205793536953,6.0730957783034905],[3.0155184270655337,5.05796833774477],[1.8645627144795163,2.484400416989621],[0.3209493201754873,0.38732629895515414],[0.12537411567079565,0.2745970811661687],[0.18126212502013628,0.41754268988083076],[-0.9875013845430215,-0.6896778302245056]],"t":[30.374631842337525,7.956664753426022,14.123068758210934,21.47860880167568,5.395284965391616,5.101273637996983,-11.335528314453429],"r2":0.1942918912594681,"rmse":2.5409087579140097,"vif":[1.0069371850612376,1.0485268489870678,1.6220570683561972,1.0705246446403567,1.050113788620804,1.5796344617930735],"residual_lag1":0.4135474844777401,"pairs":5721,"residual_max_abs":15.989786948262562},{"name":"prior4_sensitivity","n":5640,"G":47,"beta":[4.803151107476765,3.9236787226634546,2.2436839586660153,0.19893972461683285],"se":[0.1276031121659081,0.4882314350339646,0.15098176474330444,0.010296415251782608],"ci":[[4.546299313410457,5.060002901543073],[2.9409196200093275,4.906437825317582],[1.9397733683412768,2.547594548990754],[0.17821411154218064,0.21966533769148505]],"t":[37.641331985945314,8.03651391760651,14.860628781764955,19.32126082253633],"r2":0.15709810873631003,"rmse":2.5877251506510293,"vif":[1.005837805560329,1.0052192939223152,1.0045545975284205],"residual_lag1":0.43606130979931934,"pairs":5593,"residual_max_abs":16.711605336113184}],"screen":{"M08":"HOLD: repeated interventions; event-specific parallel trends and uncontaminated comparison not established","M10":"HOLD: repeated interventions and concurrent epidemic changes; no isolated event design established","M11":"HOLD: binary treatment definition, overlap and balance not yet tested","M12":"HOLD: untreated donor pool and prefit not established"},"limitations":"conditional estimates; source NOT_AUTHORIZED flags remain despite H01 analysis approval; no final adoption; raw p and BH pending; region cluster does not address all cross-region dependence; seasonal trend sensitivity exploratory; residual diagnostics partial","next":"event-specific feasibility audit M08/M10/M11/M12; preserve reproducible code and inference; resolve source QA"}


## H01 E01 M08–M12 介入イベント適格性探索
{"recorded_jst":"2026-12-19T21:53:48.899+09:00","source":"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv","blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","design":"exploratory event screen: 8 preceding weeks both policies zero, onset positive then 3 full weeks same policy, other policy zero; controls both zero all 12 weeks; exact policy bounds and residential outcome required","events":[{"week":"2021-01-04","policy":"emergency","treated":["11","12","13","14"],"controls":["01","02","03","04","05","06","07","08","10","15","16","17","18","19","20","22","24","25","29","30","31","32","33","34","35","36","37","38","39","41","42","43","44","45","46","47"],"preGap":[3.15079365079365,2.900793650793651,3.15873015873016,3.4246031746031744,3.333333333333335,2.908730158730157,3.4325396825396814,3.26190476190477],"postGap":[2.9563492063492074,5.638888888888887,6.111111111111113,5.6388888888888875],"preSlope":0.030895691609977828,"preRms":0.19510133615150618,"preCaseRange":[[23.0640463,43.58041669],[0.55589604,18.85915001]]},{"week":"2021-01-11","policy":"emergency","treated":["09","21","23","26","27","28","40"],"controls":["01","02","03","04","05","06","07","08","10","15","16","17","18","19","20","22","24","25","29","30","31","32","33","34","35","36","37","38","39","41","42","43","44","45","46","47"],"preGap":[0.44671201814058925,0.3219954648526073,0.5980725623582761,0.7925170068027221,0.6077097505668934,0.8509070294784569,0.9098639455782411,0.6604308390022684],"postGap":[1.0980725623582765,2.0702947845804998,1.7562358276643968,1.8605442176870728],"preSlope":0.05963178922362663,"preRms":0.18764771760160906,"preCaseRange":[[30.44456717,44.13584054],[1.95521946,42.5916852]]},{"week":"2021-04-05","policy":"priority","treated":["04"],"controls":["01","02","03","05","06","07","08","09","10","15","16","17","18","19","20","22","24","25","29","30","31","32","33","34","35","36","37","39","41","42","43","44","45","46"],"preGap":[0.7352941176470571,0.6470588235294104,0.6512605042016801,0.27731092436974825,1.2521008403361336,1.2563025210084033,2.407563025210084,2.4243697478991604],"postGap":[2.873949579831933,2.172268907563025,1.9747899159663866,1.9075630252100835],"preSlope":0.278761504601841,"preRms":0.7613320089008433,"preCaseRange":[[37.72663819,37.72663819],[0.30080299,21.81947011]]},{"week":"2021-04-12","policy":"priority","treated":["47"],"controls":["02","03","05","06","07","08","09","10","15","16","17","18","19","20","22","25","29","30","31","32","33","34","35","36","37","39","41","42","43","44","45","46"],"preGap":[1.6651785714285703,1.3883928571428559,1.4687500000000009,0.41964285714285676,0.5803571428571423,2.0044642857142856,2.4464285714285716,1.9017857142857149],"postGap":[1.7544642857142856,3.977678571428571,0.741071428571427,0.7232142857142883],"preSlope":0.10374149659863964,"preRms":0.6483942772046457,"preCaseRange":[[53.93394318,53.93394318],[0.60160599,42.04239363]]},{"week":"2021-04-19","policy":"priority","treated":["38"],"controls":["02","03","05","06","07","08","09","15","16","18","19","20","22","25","29","30","31","32","35","36","37","39","41","42","44","45","46"],"preGap":[-0.5555555555555554,-0.4761904761904754,-0.6719576719576725,-0.20634920634920695,0.047619047619047894,0.15873015873015905,0.7724867724867734,1.6402116402116405],"postGap":[2.174603174603174,1.947089947089946,1.1375661375661394,1.3703703703703702],"preSlope":0.28999748047367097,"preRms":0.7315364943864303,"preCaseRange":[[18.54766485,18.54766485],[0.75200748,41.20610732]]},{"week":"2021-05-03","policy":"priority","treated":["21","24"],"controls":["02","03","05","06","07","08","09","15","16","18","19","20","22","25","29","30","31","32","35","36","37","39","41","42","44","45","46"],"preGap":[0.6851851851851847,0.6507936507936503,0.6190476190476191,0.30158730158730185,0.41534391534391624,0.6402116402116405,0.3888888888888884,0.8756613756613749],"postGap":[1.851851851851853,1.227513227513228,1.219576719576719,1.2777777777777772],"preSlope":0.0023935500125976195,"preRms":0.17652536416507258,"preCaseRange":[[19.19474349,20.44936589],[2.73408806,45.00740874]]},{"week":"2021-05-10","policy":"emergency","treated":["33","34","40"],"controls":["02","03","05","06","07","08","09","15","16","18","19","20","22","25","29","30","31","32","35","36","37","39","41","42","44","45","46"],"preGap":[0.6507936507936498,0.4761904761904763,0.39682539682539764,0.24867724867724972,0.44973544973544977,0.6507936507936507,0.6613756613756614,1.0423280423280445],"postGap":[2.370370370370371,2.91005291005291,3.301587301587301,2.6878306878306875],"preSlope":0.05511463844797199,"preRms":0.22387639406537263,"preCaseRange":[[28.34909682,51.52478225],[3.30883293,42.11841966]]},{"week":"2021-05-10","policy":"priority","treated":["10","17","43"],"controls":["02","03","05","06","07","08","09","15","16","18","19","20","22","25","29","30","31","32","35","36","37","39","41","42","44","45","46"],"preGap":[0.5079365079365075,0.23809523809523858,-0.07936507936507864,0.10582010582010648,0.11640211640211628,0.36507936507936467,0.42328042328042237,0.7566137566137581],"postGap":[1.2751322751322762,1.4338624338624326,1.539682539682539,1.4497354497354502],"preSlope":0.047745023935500154,"preRms":0.24753480681643522,"preCaseRange":[[26.32701157,27.71834425],[3.30883293,42.11841966]]},{"week":"2021-08-02","policy":"priority","treated":["07"],"controls":["02","03","05","06","15","18","20","29","30","31","32","35","36","44"],"preGap":[-0.1020408163265305,0.07142857142857162,0.204081632653061,0.4285714285714284,0.24489795918367419,0.010204081632652962,0.9285714285714279,1.0510204081632653],"postGap":[0.8775510204081631,1.8367346938775526,1.1020408163265305,0.5816326530612237],"preSlope":0.13799805636540327,"preRms":0.39716528608771445,"preCaseRange":[[27.92586951,27.92586951],[2.85743918,27.90155238]]},{"week":"2021-08-16","policy":"priority","treated":["16","19","37","38","46"],"controls":["02","03","05","06","15","18","20","29","30","31","32","35","36","44"],"preGap":[0.8040816326530607,0.9142857142857141,0.30204081632653157,0.7244897959183669,0.5,0.39387755102040867,0.8204081632653062,0.8367346938775526],"postGap":[1.816326530612244,1.667346938775509,1.8061224489795906,1.6551020408163275],"preSlope":-0.002259475218658721,"preRms":0.21536883093956471,"preCaseRange":[[31.56888262,55.31622548],[10.37144593,55.27092255]]},{"week":"2021-08-23","policy":"priority","treated":["45"],"controls":["02","03","05","06","15","18","20","29","30","31","32","35","36","44"],"preGap":[1,-0.18367346938775464,1.2959183673469385,0.5,0.051020408163265696,1.4489795918367352,0.5510204081632661,2.1020408163265305],"postGap":[2.0102040816326525,1.8061224489795906,2.3979591836734695,2.3979591836734695],"preSlope":0.13568999028182707,"preRms":0.7129440296406512,"preCaseRange":[[73.310467,73.310467],[21.80120266,110.18898128]]},{"week":"2022-01-03","policy":"priority","treated":["34","35","47"],"controls":["03","04","05","16","18","19","25","29","30","31","36","38","39"],"preGap":[0.838827838827839,0.901098901098901,0.5714285714285721,0.681318681318682,0.1868131868131866,0.1062271062271063,0.39194139194139144,-1.0915750915750948],"postGap":[0.8058608058608066,2.813186813186814,2.824175824175825,1.655677655677656],"preSlope":-0.21367521367521403,"preRms":0.5980905168668985,"preCaseRange":[[3.34576904,16.95650486],[0,3.82840521]]},{"week":"2022-01-17","policy":"priority","treated":["10","11","12","13","14","15","21","23","24","37","42","43","45"],"controls":["03","04","05","16","18","19","25","29","31","36","38"],"preGap":[0.8581418581418578,1.103896103896103,1.280719280719281,0.9170829170829173,0.836163836163835,0.037962037962035566,0.9380619380619386,0.802197802197802],"postGap":[1.503496503496505,1.7652347652347657,1.59140859140859,1.7952047952047945],"preSlope":-0.05988059559488135,"preRms":0.33987180403176387,"preCaseRange":[[40.46849239,141.94873163],[7.2844625,99.86294574]]},{"week":"2022-01-24","policy":"priority","treated":["01","02","06","07","08","09","17","20","22","26","27","28","32","33","40","41","44","46"],"controls":["03","04","05","16","18","19","25","29","31","36","38"],"preGap":[0.28643578643578627,0.25324675324675416,0.08802308802308767,0.006493506493506107,-0.65007215007215,0.03391053391053411,-0.015873015873015817,0.2806637806637813],"postGap":[0.4898989898989887,0.5822510822510809,0.5894660894660895,0.46248196248196205],"preSlope":-0.026248883391740495,"preRms":0.28432781757062114,"preCaseRange":[[34.68922975,453.43663592],[15.75476772,271.63175097]]},{"week":"2022-01-31","policy":"priority","treated":["30"],"controls":["03","04","05","16","18","19","25","29","31","36","38"],"preGap":[-0.3896103896103895,-0.6103896103896105,-0.49350649350649345,-1.896103896103897,-0.9740259740259747,-0.5714285714285712,0.2727272727272734,-0.025974025974026205],"postGap":[-0.15584415584415634,-0.11688311688311614,0.16883116883116855,-0.2857142857142856],"preSlope":0.0910636982065554,"preRms":0.6088831056644919,"preCaseRange":[[322.27530127,322.27530127],[67.84714487,458.87156804]]},{"week":"2022-02-07","policy":"priority","treated":["39"],"controls":["03","04","05","16","18","19","25","29","31","36","38"],"preGap":[-0.03896103896103886,-0.49350649350649345,-1.7532467532467546,-1.116883116883117,-0.7142857142857135,-0.012987012987012214,-0.16883116883116944,-0.15584415584415634],"postGap":[0.025974025974026205,0.5974025974025965,-0.14285714285714235,0.45454545454545414],"preSlope":0.07653061224489796,"preRms":0.5754520944473829,"preCaseRange":[[225.83819862,225.83819862],[86.82062858,547.55202127]]}],"limitations":"not prespecified; no spillover or parallel trends certification; pre slopes descriptive; case range not propensity overlap; no causal estimates; ITS/PSM/SCM not yet qualified","next":"assess strongest event pretrend and covariate balance, donor fit, concurrent interventions; do not select on post outcomes"}


## H01再現性確保・第1段階
{"recorded_jst":"2026-12-19T21:56:57.094+09:00","source_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","n":5773,"total":5828,"independent_js_pearson":[0.28122693139366156,0.19495259172663726],"matches":2,"script":"scripts/reproduce_h01_e01.py","script_commit":"83ce6fb2b4f7c5124a43cedb89d06faa721aa81f","script_readback":true,"python_execution":"PENDING","scope":"M01 partial descriptive, M03 M04 M06 reconstructed; only M03 independently executed","next":"execute Python script, add M05 M07 M09 and event screen, workflow and independent numeric checks; pause new analyses","source_QA":"unchanged"}

## H01再現性確保・第2段階
{"recorded_jst":"2026-12-19T22:01:41.609+09:00","source_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","n":5773,"independent_js":[[0.28122693139366156,0.2734084426196113,0.29877084082529665],[0.19495259172663726,0.2618200785909636,0.18554712868596596]],"expected":[[0.28122693139366156,0.2734084426196113,0.29877084082529665],[0.19495259172663726,0.2618200785909636,0.18554712868596596]],"match":[[true,true,true],[true,true,true]],"descriptive":[{"term":"emergency_days_lower","n":5773,"mean":0.050332830170003125,"sd":0.21367732964048197,"min":0,"max":1},{"term":"priority_days_lower","n":5773,"mean":0.07945856326247813,"sd":0.26293330993343456,"min":0,"max":1},{"term":"residential_week_mean","n":5773,"mean":5.456435129049029,"sd":2.8292697795068236,"min":-0.7142857142857143,"max":21.571428571428573},{"term":"prior_1week_reports_per_100k","n":5773,"mean":120.8298379956105,"sd":269.291971718673,"min":0,"max":2407.99336384}],"python_execution":"PENDING","next":"Python execution and M05 M07 M09 reproduction","source_QA":"unchanged"}

## H01再現性確保・第3段階
{"recorded_jst":"2026-12-19T22:04:02.650+09:00","script":"scripts/reproduce_h01_e01.py","script_commit":"de678b1cb4b97e15467588e061dd41d7ffde4ca9","script_readback":true,"added":["M05 exact key lag","M07 primary pooled OLS CR1","M09 primary two-way FE CR1"],"python_execution":"PENDING","scope":"primary models only; sensitivity and event screen not yet reproduced; no new estimates or source approval","next":"execute script with NumPy and verify assertions; correct any discrepancies; then sensitivity and event screen"}

## H01再現性確保・第4段階
{"recorded_jst":"2026-12-19T22:07:41.281+09:00","workflow":".github/workflows/h01-e01-reproduction.yml","commit":"ce7bc74ac369ad94fb068835fa018dd5443a04dd","readback":true,"runs":[{"id":50491097038,"name":"H01 E01 independent reproduction","status":"queued","conclusion":null}],"python_execution":"NOT_VERIFIED","next":"check workflow run and logs; if absent investigate trigger; no new analysis or H02 transition"}

## H01再現性確保・第5段階
{"recorded_jst":"2026-12-19T22:09:13.965+09:00","run_id":50491097038,"job_id":155793697055,"execution_jst":"2026-12-19T22:08:38.393858+09:00","conclusion":"success","source_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","n":5773,"lag_n":5726,"methods_executed":["M01","M03","M04","M05","M06","M07","M09"],"M01":"recomputed descriptive; no automatic numeric assertion except sample count","M03_M04_M06":[[0.2812269313936674,0.2734084426196113,0.2987708408253029],[0.19495259172664234,0.2618200785909636,0.18554712868597076]],"M05":[0.2456583353018353,0.1754078956373699],"M07_beta":[4.827194568043169,4.023098780087302,2.135834430092288,0.21272583199047645],"M07_se":[0.12954260122277875,0.5240134434977558,0.15169114069252596,0.009927269962836306],"M09_beta":[1.9484492613875122,0.7262027940063578,0.0008679669620325433],"M09_se":[0.1613646380194246,0.07504787161828262,0.0002741145762035734],"scope":"primary numeric reproduction PASS; source QA, sensitivity, event design, BH and H01 completion not certified","warning":"Node20 action deprecation, no execution failure","next":"reproduce sensitivity models and event screens; retain H02 pause"}

## H01再現性確保・第6段階
{"recorded_jst":"2026-12-19T22:10:52.531+09:00","script_commit":"86598551acf23480f8ddeee21e6b842a33d65a45","script_readback":true,"run_id":50491398525,"job_id":155794608063,"models":["lag1","prior4","unadjusted","lower_all","upper_all"],"assertions":"sample size, all beta and cluster CR1 SE; lag exact-key reconstruction","execution":"IN_PROGRESS_NOT_VERIFIED","next":"inspect job logs and fix discrepancies; event screen thereafter; H02 paused"}

## H01再現性確保・第7段階
{"recorded_jst":"2026-12-19T22:13:29.849+09:00","run_id":50491398525,"job_id":155794608063,"conclusion":"success","models":[{"sensitivity":"lag1","n":5726,"beta":[1.8019756371831963,0.6450342903931815,0.0006776050307281123],"se":[0.15883937862792455,0.08780175935709267,0.00028501501696651815],"status":"PASS"},{"sensitivity":"prior4","n":5640,"beta":[1.9209736892379647,0.7492344570992122,0.0006708547759645134],"se":[0.15190598643177042,0.07463927008524515,0.00034734054385405404],"status":"PASS"},{"sensitivity":"unadjusted","n":5781,"beta":[1.9507109284707729,0.7490375981092176],"se":[0.158934091574804,0.07524615853615883],"status":"PASS"},{"sensitivity":"lower_all","n":5781,"beta":[1.9349722249341206,0.7156730315276508,0.0008562826338431861],"se":[0.15653280449680448,0.07375014677885529,0.0002783397403991288],"status":"PASS"},{"sensitivity":"upper_all","n":5781,"beta":[1.9517166839553053,0.7199838513526512,0.0008570187385185113],"se":[0.1585221280178975,0.07419007259811201,0.00027766313476374345],"status":"PASS"}],"beta_assertions":14,"se_assertions":14,"source_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","scope":"numeric reproduction only; no source QA or causal certification","next":"event eligibility and intervention method reproduction; H02 paused"}

## H01再現性確保・第8段階
{"recorded_jst":"2026-12-19T22:18:02.894+09:00","script_commit":"a63023a18bb2bf53063b11a98d41e93208a39382","script_readback":true,"run_id":50492082939,"job_id":155796694086,"execution":"in_progress","conclusion":null,"event_assertions_pass":false,"log_tail":"","next":"verify CI logs and correct discrepancies; H02 paused","scope":"event enumeration only, not causal identification"}

## H01 E01 介入前共変量バランス検査
{"recorded_jst":"2026-12-19T22:19:41.303+09:00","run_id":50492082939,"independent_event_reproduction":"PASS_16_OF_16","source_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","metrics":["pre8 mean residential","log1p last preweek cases per100k","mean log1p pre4 cases per100k","log population"],"smd":"difference divided by sqrt mean sample variances; undefined single treated","overlap":"treated within marginal control ranges, joint is rectangular not propensity support","results":[{"week":"2021-01-04","policy":"emergency","nT":4,"nC":36,"preSlope":0.030895691609977828,"metrics":[{"smd":3.6455117318867494,"overlap":0},{"smd":2.9849681608160217,"overlap":0},{"smd":2.566633768073554,"overlap":2},{"smd":4.3345221445219275,"overlap":0}],"joint":0},{"week":"2021-01-11","policy":"emergency","nT":7,"nC":36,"preSlope":0.05963178922362663,"metrics":[{"smd":1.6786584852564175,"overlap":5},{"smd":2.2021648329823353,"overlap":6},{"smd":2.4392506033187176,"overlap":4},{"smd":1.9261950909548282,"overlap":4}],"joint":2},{"week":"2021-04-05","policy":"priority","nT":1,"nC":34,"preSlope":0.278761504601841,"metrics":[{"smd":null,"overlap":1},{"smd":null,"overlap":0},{"smd":null,"overlap":0},{"smd":null,"overlap":1}],"joint":0},{"week":"2021-04-12","policy":"priority","nT":1,"nC":32,"preSlope":0.10374149659863964,"metrics":[{"smd":null,"overlap":0},{"smd":null,"overlap":0},{"smd":null,"overlap":0},{"smd":null,"overlap":1}],"joint":0},{"week":"2021-04-19","policy":"priority","nT":1,"nC":27,"preSlope":0.28999748047367097,"metrics":[{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1}],"joint":1},{"week":"2021-05-03","policy":"priority","nT":2,"nC":27,"preSlope":0.0023935500125976195,"metrics":[{"smd":1.2995413835012743,"overlap":2},{"smd":1.2719652829086114,"overlap":2},{"smd":0.8222403846438477,"overlap":2},{"smd":1.3575749231254544,"overlap":2}],"joint":2},{"week":"2021-05-10","policy":"emergency","nT":3,"nC":27,"preSlope":0.05511463844797199,"metrics":[{"smd":1.0364406633104795,"overlap":3},{"smd":2.1695319036102774,"overlap":1},{"smd":1.305820854360083,"overlap":3},{"smd":1.912064401237463,"overlap":2}],"joint":1},{"week":"2021-05-10","policy":"priority","nT":3,"nC":27,"preSlope":0.047745023935500154,"metrics":[{"smd":0.5831773400009175,"overlap":3},{"smd":1.5237242970408165,"overlap":3},{"smd":1.0119897808149019,"overlap":3},{"smd":0.7022616957334818,"overlap":3}],"joint":3},{"week":"2021-08-02","policy":"priority","nT":1,"nC":14,"preSlope":0.13799805636540327,"metrics":[{"smd":null,"overlap":1},{"smd":null,"overlap":0},{"smd":null,"overlap":1},{"smd":null,"overlap":1}],"joint":0},{"week":"2021-08-16","policy":"priority","nT":5,"nC":14,"preSlope":-0.002259475218658721,"metrics":[{"smd":0.8627687198431029,"overlap":5},{"smd":1.791336690048528,"overlap":4},{"smd":0.823832403500364,"overlap":5},{"smd":0.11289332355568692,"overlap":5}],"joint":4},{"week":"2021-08-23","policy":"priority","nT":1,"nC":14,"preSlope":0.13568999028182707,"metrics":[{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1}],"joint":1},{"week":"2022-01-03","policy":"priority","nT":3,"nC":13,"preSlope":-0.21367521367521403,"metrics":[{"smd":0.6067097520878455,"overlap":2},{"smd":2.8794797605023956,"overlap":1},{"smd":1.5711884205441125,"overlap":2},{"smd":1.4458065844878865,"overlap":2}],"joint":0},{"week":"2022-01-17","policy":"priority","nT":13,"nC":11,"preSlope":-0.05988059559488135,"metrics":[{"smd":0.7222207820280054,"overlap":8},{"smd":1.1511394550123661,"overlap":11},{"smd":0.9607047806830871,"overlap":11},{"smd":1.4904691883251622,"overlap":8}],"joint":5},{"week":"2022-01-24","policy":"priority","nT":18,"nC":11,"preSlope":-0.026248883391740495,"metrics":[{"smd":0.06999807171833408,"overlap":15},{"smd":0.8774304736596025,"overlap":14},{"smd":0.8321996746379728,"overlap":16},{"smd":1.1966576854027002,"overlap":11}],"joint":9},{"week":"2022-01-31","policy":"priority","nT":1,"nC":11,"preSlope":0.0910636982065554,"metrics":[{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1}],"joint":1},{"week":"2022-02-07","policy":"priority","nT":1,"nC":11,"preSlope":0.07653061224489796,"metrics":[{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1},{"smd":null,"overlap":1}],"joint":1}],"next":"M08/10/11/12 disposition and exploratory estimates where defensible; H02 paused"}

## H01 E01 介入手法の暫定収束
{"recorded_jst":"2026-12-19T22:21:31.281+09:00","results":[{"week":"2021-01-04","policy":"emergency","nT":4,"nC":36,"pre":3.196428571428572,"post":5.086309523809524,"did":1.8898809523809517,"placebo":0.07539682539682735},{"week":"2021-01-11","policy":"emergency","nT":7,"nC":36,"pre":0.6485260770975068,"post":1.6962868480725615,"did":1.0477607709750547,"placebo":0.21740362811791625},{"week":"2021-04-05","policy":"priority","nT":1,"nC":34,"pre":1.2064075630252096,"post":2.2321428571428568,"did":1.0257352941176472,"placebo":1.257352941176471},{"week":"2021-04-12","policy":"priority","nT":1,"nC":32,"pre":1.4843749999999998,"post":1.799107142857143,"did":0.31473214285714324,"placebo":0.4977678571428579},{"week":"2021-04-19","policy":"priority","nT":1,"nC":27,"pre":0.08862433862433883,"post":1.6574074074074074,"did":1.5687830687830686,"placebo":1.1322751322751328},{"week":"2021-05-03","policy":"priority","nT":2,"nC":27,"pre":0.572089947089947,"post":1.3941798941798944,"did":0.8220899470899474,"placebo":0.01587301587301604},{"week":"2021-05-10","policy":"emergency","nT":3,"nC":27,"pre":0.5720899470899474,"post":2.817460317460317,"did":2.24537037037037,"placebo":0.25793650793650824},{"week":"2021-05-10","policy":"priority","nT":3,"nC":27,"pre":0.3042328042328044,"post":1.4246031746031746,"did":1.1203703703703702,"placebo":0.22222222222222188},{"week":"2021-08-02","policy":"priority","nT":1,"nC":14,"pre":0.35459183673469385,"post":1.0994897959183674,"did":0.7448979591836735,"placebo":0.40816326530612246},{"week":"2021-08-16","policy":"priority","nT":5,"nC":14,"pre":0.6619897959183676,"post":1.7362244897959178,"did":1.0742346938775502,"placebo":-0.048469387755101456},{"week":"2021-08-23","policy":"priority","nT":1,"nC":14,"pre":0.8456632653061227,"post":2.1530612244897958,"did":1.307397959183673,"placebo":0.3852040816326534},{"week":"2022-01-03","policy":"priority","nT":3,"nC":13,"pre":0.32326007326007294,"post":2.0247252747252755,"did":1.7014652014652025,"placebo":-0.8498168498168511},{"week":"2022-01-17","policy":"priority","nT":13,"nC":11,"pre":0.8467782217782214,"post":1.6638361638361638,"did":0.8170579420579425,"placebo":-0.38636363636363713},{"week":"2022-01-24","policy":"priority","nT":18,"nC":11,"pre":0.03535353535353547,"post":0.5310245310245303,"did":0.4956709956709948,"placebo":-0.24639249639249616},{"week":"2022-01-31","policy":"priority","nT":1,"nC":11,"pre":-0.5860389610389611,"post":-0.09740259740259738,"did":0.48863636363636376,"placebo":0.5227272727272729},{"week":"2022-02-07","policy":"priority","nT":1,"nC":11,"pre":-0.556818181818182,"post":0.23376623376623362,"did":0.7905844155844156,"placebo":0.5876623376623381}],"estimand":"unweighted regional mean post4 minus pre8 group gap, descriptive DID contrast; placebo pre4 minus earlier pre4","M08":"DESCRIPTIVE_ONLY: all 16, imbalance, repeated intervention, spillover and parallel trends unresolved","M10":"HOLD: short clean post windows, concurrent epidemic changes and seasonal/autocorrelation identification unresolved","M11":"HOLD: no demonstrated matched balance or joint support; small treated groups; not proof matching impossible","M12":"HOLD: donor prefit alone insufficient, placebo and donor sensitivity not established","M02":"HOLD: comparable baseline absent","M01_M03_M04_M05_M06_M07_M09":"numeric estimates previously reproduced; source QA and inference family remain open","next":"E01 source QA and final inference/disposition consolidation then E02; H02 paused","limitations":"post outcomes previously inspected; no causal interpretation, no inferential p or CI for descriptive contrasts; no new code or Notion update"}

## H01 E01 推論・再現性統合
{"recorded_jst":"2026-12-19T22:24:51.957+09:00","event_run":50492082939,"event_job":155796694086,"event_execution":"SUCCESS","event_group_overlap":0,"primary_model":"M09","df":46,"n":5773,"terms":["emergency","priority"],"M09":[{"beta":1.9484492613875326,"se":0.16136463801942558,"ci":[1.6236390269767829,2.2732594957982823],"p":7.290851732356286e-16},{"beta":0.7262027940063298,"se":0.075047871618281,"ci":[0.5751392334173785,0.8772663545952811],"p":1.1460033078630533e-12}],"M07":[{"beta":4.023098780087311,"se":0.5240134434977562,"ci":[2.968314215724452,5.0778833444501705],"p":8.873591198308362e-10},{"beta":2.135834430092274,"se":0.15169114069252576,"ci":[1.8304959397568514,2.441172920427696],"p":2.720458800730433e-18}],"BH":"pending all H01 edges; E01 emergency designated primary for one-per-edge family after exploration, priority secondary; not preregistered; report both; nominal p conditional on cluster assumptions","source_QA":"unresolved; candidate only; no causal or final promotion","next":"resolve regional source provenance and then E02; H02 paused"}

## H01 E01 計算分析終了・原典採用保留
{"recorded_jst":"2026-12-19T22:27:59.485+09:00","edge":"H01-E01","status":"COMPUTATIONAL_ANALYSIS_CLOSED_CONDITIONAL_PROXY_SOURCE_HOLD","formal_adoption":false,"source_audit":{"rows":5828,"blobs":["4f34a76126d33fa64cb9dce28f7b64b469dde5b1","34cbd188d77917c248a8a9be602e216df3a3fd1d","6a0e4939062bf79d8f9232d288e9530131242754"],"parent_value_mismatches":0,"mobility_mismatches":0,"residential_days_not7":0,"rate_mismatches":0,"prior_week_mismatches":0,"first_week_prior_nonblank":0,"external":"Google official distribution unverified; policy notice completeness and confirmed nonapplication unresolved; P01 classification rules prohibit unverified zeros in formal analysis; exclude candidate estimates from confirmed evidence until resolved"},"methods":{"M01":"descriptive candidate","M02":"not estimable comparable baseline","M03":"descriptive Pearson","M04":"descriptive Spearman","M05":"descriptive lag correlation","M06":"descriptive partial correlation","M07":"conditional adjusted association","M08":"descriptive contrast only","M09":"conditional primary adjusted association","M10":"hold concurrent interventions and time-series identification","M11":"hold matched balance and support","M12":"hold donor prefit and placebo sensitivity"},"conclusion":"Positive association with residential duration proxy in stored candidate data; not direct protective behavior or causal effect; no formal evidence promotion","BH":"pending H01 family; both policy coefficients reported; emergency primary designation post exploration; exclude source-ineligible tests from confirmed family","next":"E01 computational closure; source eligibility remains HOLD, no E02 execution this turn; H02 paused","limitations":"No independent official source retrieval in this turn; no new ledger; no Notion update"}

## H01 E01 直接行動補助分析
{"recorded_jst":"2026-12-19T22:32:07.029+09:00","source":"data/analysis_ready/H01_YOUGOV_WAVE_NATIONAL_MOBILITY_EPI_CANDIDATE_20261219.csv","blob":"e9c697a166f65c58bc3f9315626e513936cd906e","rows":588,"results":[{"variable":"i12_health_1","n":46,"r7":0.7337973836923224,"r14":0.7328543859232678,"min":85.839958,"max":95.042138},{"variable":"i12_health_2","n":45,"r7":0.2919959275984486,"r14":0.2866940806643025,"min":80.413824,"max":90.448441},{"variable":"i12_health_3","n":46,"r7":0.8645902407345211,"r14":0.8693571822182736,"min":34.561617,"max":59.814014},{"variable":"i12_health_4","n":46,"r7":0.6591735931304109,"r14":0.6673060220912257,"min":83.987203,"max":93.305867},{"variable":"i12_health_5","n":46,"r7":0.847445695927361,"r14":0.85486352293218,"min":68.255709,"max":87.055581},{"variable":"i12_health_6","n":46,"r7":0.48739646170017986,"r14":0.4757682268891935,"min":34.948394,"max":55.954239},{"variable":"i12_health_7","n":46,"r7":0.24896228205115972,"r14":0.23860389681565689,"min":38.450853,"max":57.46671},{"variable":"i12_health_8","n":46,"r7":0.38027699046667696,"r14":0.3786506720496489,"min":49.101083,"max":68.018582},{"variable":"i12_health_12","n":46,"r7":0.7545863509120069,"r14":0.7498158299718112,"min":36.282996,"max":62.020803},{"variable":"i12_health_13","n":46,"r7":0.6684503066413042,"r14":0.670136734820451,"min":60.666483,"max":81.424997},{"variable":"i12_health_14","n":46,"r7":0.6699907941291783,"r14":0.6728529466708008,"min":69.835019,"max":88.379839},{"variable":"i12_health_15","n":46,"r7":0.4382853198645664,"r14":0.44172342277850957,"min":64.069923,"max":85.165666}],"method":"Pearson across national survey waves, weighted Always/Frequently percentages, equal wave weighting, pre7 complete and valid n>=30; pre14 sensitivity on same waves","limitations":"exploratory descriptive only; national stringency differs from regional declarations; serial dependence, source HOLD, no p or causal claims; hospital avoidance is adverse behavior not protective benefit","next":"E01 official policy and Google source validation; H02 paused"}

## H01 E01 政策原典監査対象の確定
{"recorded_jst":"2026-12-19T22:35:53.843+09:00","source":"data/analysis_ready/P01_INTERVAL_BOUNDARY_CANDIDATES_20261215.csv","total":177,"prior_text_match":89,"not_revalidated":88,"source_alias_only":34,"independent_external_verification":0,"decision":"retain HOLD; prioritize 88 emergency intervals and resolve MEXT2023 alias for 34 priority intervals; historical text match does not establish complete legal coverage or confirmed nonapplication","next":"retrieve original notices and Google official data; H02 paused"}

## H01 E01 政府公表資料による期間照合
{"recorded_jst":"2026-12-19T22:37:51.413+09:00","input_blob":"d1e02f1eb60a8798e73f61dbc4feb2df4c6ca55d","emergency2020_end_match":47,"emergency2020":[{"id":"P001","pref":"三重県","match":true},{"id":"P002","pref":"京都府","match":true},{"id":"P003","pref":"佐賀県","match":true},{"id":"P004","pref":"兵庫県","match":true},{"id":"P005","pref":"北海道","match":true},{"id":"P006","pref":"千葉県","match":true},{"id":"P007","pref":"和歌山県","match":true},{"id":"P008","pref":"埼玉県","match":true},{"id":"P009","pref":"大分県","match":true},{"id":"P010","pref":"大阪府","match":true},{"id":"P011","pref":"奈良県","match":true},{"id":"P012","pref":"宮城県","match":true},{"id":"P013","pref":"宮崎県","match":true},{"id":"P014","pref":"富山県","match":true},{"id":"P015","pref":"山口県","match":true},{"id":"P016","pref":"山形県","match":true},{"id":"P017","pref":"山梨県","match":true},{"id":"P018","pref":"岐阜県","match":true},{"id":"P019","pref":"岡山県","match":true},{"id":"P020","pref":"岩手県","match":true},{"id":"P021","pref":"島根県","match":true},{"id":"P022","pref":"広島県","match":true},{"id":"P023","pref":"徳島県","match":true},{"id":"P024","pref":"愛媛県","match":true},{"id":"P025","pref":"愛知県","match":true},{"id":"P026","pref":"新潟県","match":true},{"id":"P027","pref":"東京都","match":true},{"id":"P028","pref":"栃木県","match":true},{"id":"P029","pref":"沖縄県","match":true},{"id":"P030","pref":"滋賀県","match":true},{"id":"P031","pref":"熊本県","match":true},{"id":"P032","pref":"石川県","match":true},{"id":"P033","pref":"神奈川県","match":true},{"id":"P034","pref":"福井県","match":true},{"id":"P035","pref":"福岡県","match":true},{"id":"P036","pref":"福島県","match":true},{"id":"P037","pref":"秋田県","match":true},{"id":"P038","pref":"群馬県","match":true},{"id":"P039","pref":"茨城県","match":true},{"id":"P040","pref":"長崎県","match":true},{"id":"P041","pref":"長野県","match":true},{"id":"P042","pref":"青森県","match":true},{"id":"P043","pref":"静岡県","match":true},{"id":"P044","pref":"香川県","match":true},{"id":"P045","pref":"高知県","match":true},{"id":"P046","pref":"鳥取県","match":true},{"id":"P047","pref":"鹿児島県","match":true}],"priority2022":[{"id":"P142","pref":"三重県","alias":true,"start":true,"end":true},{"id":"P143","pref":"京都府","alias":true,"start":true,"end":true},{"id":"P144","pref":"佐賀県","alias":true,"start":true,"end":true},{"id":"P145","pref":"兵庫県","alias":true,"start":true,"end":true},{"id":"P146","pref":"北海道","alias":true,"start":true,"end":true},{"id":"P147","pref":"千葉県","alias":true,"start":true,"end":true},{"id":"P148","pref":"和歌山県","alias":false,"start":true,"end":true},{"id":"P149","pref":"埼玉県","alias":true,"start":true,"end":true},{"id":"P150","pref":"大分県","alias":true,"start":true,"end":true},{"id":"P151","pref":"大阪府","alias":true,"start":true,"end":true},{"id":"P152","pref":"宮崎県","alias":true,"start":true,"end":true},{"id":"P153","pref":"山口県","alias":true,"start":true,"end":true},{"id":"P154","pref":"山形県","alias":true,"start":true,"end":true},{"id":"P155","pref":"岐阜県","alias":true,"start":true,"end":true},{"id":"P156","pref":"岡山県","alias":true,"start":true,"end":true},{"id":"P157","pref":"島根県","alias":true,"start":true,"end":true},{"id":"P158","pref":"広島県","alias":true,"start":true,"end":true},{"id":"P159","pref":"愛知県","alias":true,"start":true,"end":true},{"id":"P160","pref":"新潟県","alias":true,"start":true,"end":true},{"id":"P161","pref":"東京都","alias":true,"start":true,"end":true},{"id":"P162","pref":"栃木県","alias":true,"start":true,"end":true},{"id":"P163","pref":"沖縄県","alias":true,"start":true,"end":true},{"id":"P164","pref":"熊本県","alias":true,"start":true,"end":true},{"id":"P165","pref":"石川県","alias":true,"start":true,"end":true},{"id":"P166","pref":"神奈川県","alias":true,"start":true,"end":true},{"id":"P167","pref":"福岡県","alias":true,"start":true,"end":true},{"id":"P168","pref":"福島県","alias":true,"start":true,"end":true},{"id":"P169","pref":"群馬県","alias":true,"start":true,"end":true},{"id":"P170","pref":"茨城県","alias":true,"start":true,"end":true},{"id":"P171","pref":"長崎県","alias":true,"start":true,"end":true},{"id":"P172","pref":"長野県","alias":true,"start":true,"end":true},{"id":"P173","pref":"青森県","alias":true,"start":true,"end":true},{"id":"P174","pref":"静岡県","alias":true,"start":true,"end":true},{"id":"P175","pref":"香川県","alias":true,"start":true,"end":true},{"id":"P176","pref":"高知県","alias":false,"start":true,"end":true},{"id":"P177","pref":"鹿児島県","alias":true,"start":true,"end":true}],"priority2022_both":36,"alias_both":34,"sources":["https://www.caicm.go.jp/news/pdf/kinkyujitaisengen_houkoku0604.pdf#page=3","https://www.mext.go.jp/content/20220913-mxt_kouhou01-000007004_01.pdf#page=21","https://www.mext.go.jp/content/20230215-mxt_kouhou01-000007004_2.pdf#page=20","https://www.mext.go.jp/magazine/backnumber/mext_00168.html","https://www.mext.go.jp/content/20220214-mxt_kouhou01-000007004_1.pdf#page=1"],"limitations":"Government published text excerpts, not original gazette or full PDF visual verification. 2020 start dates and 2021 intervals not checked here. MEXT2023 exact historical alias identity not established; alternative official corroboration. HOLD unchanged."}

## H01 E01 緊急事態宣言開始・終了日追加照合
{"recorded_jst":"2026-12-19T22:39:36.784+09:00","input_blob":"d1e02f1eb60a8798e73f61dbc4feb2df4c6ca55d","r20":[{"id":"P001","pref":"三重県","start":"2020-04-16","match":true},{"id":"P002","pref":"京都府","start":"2020-04-16","match":true},{"id":"P003","pref":"佐賀県","start":"2020-04-16","match":true},{"id":"P004","pref":"兵庫県","start":"2020-04-07","match":true},{"id":"P005","pref":"北海道","start":"2020-04-16","match":true},{"id":"P006","pref":"千葉県","start":"2020-04-07","match":true},{"id":"P007","pref":"和歌山県","start":"2020-04-16","match":true},{"id":"P008","pref":"埼玉県","start":"2020-04-07","match":true},{"id":"P009","pref":"大分県","start":"2020-04-16","match":true},{"id":"P010","pref":"大阪府","start":"2020-04-07","match":true},{"id":"P011","pref":"奈良県","start":"2020-04-16","match":true},{"id":"P012","pref":"宮城県","start":"2020-04-16","match":true},{"id":"P013","pref":"宮崎県","start":"2020-04-16","match":true},{"id":"P014","pref":"富山県","start":"2020-04-16","match":true},{"id":"P015","pref":"山口県","start":"2020-04-16","match":true},{"id":"P016","pref":"山形県","start":"2020-04-16","match":true},{"id":"P017","pref":"山梨県","start":"2020-04-16","match":true},{"id":"P018","pref":"岐阜県","start":"2020-04-16","match":true},{"id":"P019","pref":"岡山県","start":"2020-04-16","match":true},{"id":"P020","pref":"岩手県","start":"2020-04-16","match":true},{"id":"P021","pref":"島根県","start":"2020-04-16","match":true},{"id":"P022","pref":"広島県","start":"2020-04-16","match":true},{"id":"P023","pref":"徳島県","start":"2020-04-16","match":true},{"id":"P024","pref":"愛媛県","start":"2020-04-16","match":true},{"id":"P025","pref":"愛知県","start":"2020-04-16","match":true},{"id":"P026","pref":"新潟県","start":"2020-04-16","match":true},{"id":"P027","pref":"東京都","start":"2020-04-07","match":true},{"id":"P028","pref":"栃木県","start":"2020-04-16","match":true},{"id":"P029","pref":"沖縄県","start":"2020-04-16","match":true},{"id":"P030","pref":"滋賀県","start":"2020-04-16","match":true},{"id":"P031","pref":"熊本県","start":"2020-04-16","match":true},{"id":"P032","pref":"石川県","start":"2020-04-16","match":true},{"id":"P033","pref":"神奈川県","start":"2020-04-07","match":true},{"id":"P034","pref":"福井県","start":"2020-04-16","match":true},{"id":"P035","pref":"福岡県","start":"2020-04-07","match":true},{"id":"P036","pref":"福島県","start":"2020-04-16","match":true},{"id":"P037","pref":"秋田県","start":"2020-04-16","match":true},{"id":"P038","pref":"群馬県","start":"2020-04-16","match":true},{"id":"P039","pref":"茨城県","start":"2020-04-16","match":true},{"id":"P040","pref":"長崎県","start":"2020-04-16","match":true},{"id":"P041","pref":"長野県","start":"2020-04-16","match":true},{"id":"P042","pref":"青森県","start":"2020-04-16","match":true},{"id":"P043","pref":"静岡県","start":"2020-04-16","match":true},{"id":"P044","pref":"香川県","start":"2020-04-16","match":true},{"id":"P045","pref":"高知県","start":"2020-04-16","match":true},{"id":"P046","pref":"鳥取県","start":"2020-04-16","match":true},{"id":"P047","pref":"鹿児島県","start":"2020-04-16","match":true}],"r21":[{"id":"P048","pref":"三重県","start":"2021-08-27","end":"2021-09-30","match":true},{"id":"P049","pref":"京都府","start":"2021-01-14","end":"2021-02-28","match":true},{"id":"P050","pref":"京都府","start":"2021-04-25","end":"2021-06-20","match":true},{"id":"P051","pref":"京都府","start":"2021-08-20","end":"2021-09-30","match":true},{"id":"P052","pref":"兵庫県","start":"2021-01-14","end":"2021-02-28","match":true},{"id":"P053","pref":"兵庫県","start":"2021-04-25","end":"2021-06-20","match":true},{"id":"P054","pref":"兵庫県","start":"2021-08-20","end":"2021-09-30","match":true},{"id":"P055","pref":"北海道","start":"2021-05-16","end":"2021-06-20","match":true},{"id":"P056","pref":"北海道","start":"2021-08-27","end":"2021-09-30","match":true},{"id":"P057","pref":"千葉県","start":"2021-01-08","end":"2021-03-21","match":true},{"id":"P058","pref":"千葉県","start":"2021-08-02","end":"2021-09-30","match":true},{"id":"P059","pref":"埼玉県","start":"2021-01-08","end":"2021-03-21","match":true},{"id":"P060","pref":"埼玉県","start":"2021-08-02","end":"2021-09-30","match":true},{"id":"P061","pref":"大阪府","start":"2021-01-14","end":"2021-02-28","match":true},{"id":"P062","pref":"大阪府","start":"2021-04-25","end":"2021-06-20","match":true},{"id":"P063","pref":"大阪府","start":"2021-08-02","end":"2021-09-30","match":true},{"id":"P064","pref":"宮城県","start":"2021-08-27","end":"2021-09-12","match":true},{"id":"P065","pref":"岐阜県","start":"2021-01-14","end":"2021-02-28","match":true},{"id":"P066","pref":"岐阜県","start":"2021-08-27","end":"2021-09-30","match":true},{"id":"P067","pref":"岡山県","start":"2021-05-16","end":"2021-06-20","match":true},{"id":"P068","pref":"岡山県","start":"2021-08-27","end":"2021-09-12","match":true},{"id":"P069","pref":"広島県","start":"2021-05-16","end":"2021-06-20","match":true},{"id":"P070","pref":"広島県","start":"2021-08-27","end":"2021-09-30","match":true},{"id":"P071","pref":"愛知県","start":"2021-01-14","end":"2021-02-28","match":true},{"id":"P072","pref":"愛知県","start":"2021-05-12","end":"2021-06-20","match":true},{"id":"P073","pref":"愛知県","start":"2021-08-27","end":"2021-09-30","match":true},{"id":"P074","pref":"東京都","start":"2021-01-08","end":"2021-03-21","match":true},{"id":"P075","pref":"東京都","start":"2021-04-25","end":"2021-06-20","match":true},{"id":"P076","pref":"東京都","start":"2021-07-12","end":"2021-09-30","match":true},{"id":"P077","pref":"栃木県","start":"2021-01-14","end":"2021-02-07","match":true},{"id":"P078","pref":"栃木県","start":"2021-08-20","end":"2021-09-30","match":true},{"id":"P079","pref":"沖縄県","start":"2021-05-23","end":"2021-09-30","match":true},{"id":"P080","pref":"滋賀県","start":"2021-08-27","end":"2021-09-30","match":true},{"id":"P081","pref":"神奈川県","start":"2021-01-08","end":"2021-03-21","match":true},{"id":"P082","pref":"神奈川県","start":"2021-08-02","end":"2021-09-30","match":true},{"id":"P083","pref":"福岡県","start":"2021-01-14","end":"2021-02-28","match":true},{"id":"P084","pref":"福岡県","start":"2021-05-12","end":"2021-06-20","match":true},{"id":"P085","pref":"福岡県","start":"2021-08-20","end":"2021-09-30","match":true},{"id":"P086","pref":"群馬県","start":"2021-08-20","end":"2021-09-30","match":true},{"id":"P087","pref":"茨城県","start":"2021-08-20","end":"2021-09-30","match":true},{"id":"P088","pref":"静岡県","start":"2021-08-20","end":"2021-09-30","match":true}],"missing":[],"expected_count":41,"sources":["https://www.fdma.go.jp/laws/tutatsu/items/0417jimurennraku.pdf#page=8","https://www.shugiin.go.jp/Internet/itdb_kaigiroku.nsf/html/kaigiroku/002020420210318018.htm","https://www.cas.go.jp/jp/seisaku/coronavirus_yushiki/pdf/gijisidai_3-1.pdf#page=78","https://www.cas.go.jp/jp/seisaku/coronavirus_yushiki/pdf/gijisidai_3-1.pdf#page=80","https://www.mhlw.go.jp/content/001292226.pdf#page=2"],"limitations":"2020 release dates are date labels, not necessarily full-day exposure; 2021 end dates last applicable day; retain lower/upper sensitivity. Government retrospective tables and text, not gazette visual check. No permission change."}

## H01 E01 週次政策適用日数の独立再計算
{"recorded_jst":"2026-12-19T22:41:53.003+09:00","interval_blob":"d1e02f1eb60a8798e73f61dbc4feb2df4c6ca55d","panel_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","intervals":177,"rows":5828,"duplicates":0,"counts":[5828,5828,5828,5828],"zero":[5453,5301],"uncertain":[47,0],"mismatch_count":0,"mismatches":[],"method":"For each prefecture and Monday week count union of calendar days in intervals, lower through column 8, upper through original_end; zero only relative to recorded national designations, not absence of local measures. No source or adoption flag change."}

## H01 E01 Google住宅滞在週次集計独立照合
{"recorded_jst":"2026-12-19T22:43:31.493+09:00","sources":[{"year":2020,"sha":"41b359e828d938e16838ee35b7d39ad84465d384","rows":15408},{"year":2021,"sha":"8c846565bb5f348445a882a5f910a97dd8edbcfc","rows":17520},{"year":2022,"sha":"7c2dc90057bc462e98efe68f873af822784d6dc1","rows":13824}],"panel_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","rows":5828,"matched":5828,"missing":0,"duplicates":0,"max_abs_difference":0,"method":"Seven daily residential values per prefecture Monday week, arithmetic mean, tolerance 1e-8. Archived mirror derived CSV only; official distribution byte identity unresolved. Retain conditional proxy status, not direct preventive behavior. Next consolidate E01 and proceed E02 conditional on provenance; no repeated identical QA."}

## H01 E01 最終手法判定・主分析未補正p値
{"recorded_jst":"2026-12-19T22:45:16.871+09:00","edge":"E01","status":"NUMERICAL_COMPLETE_CONDITIONAL_SOURCE_HOLD","results":[{"policy":"emergency","beta":1.9484492614,"se":0.161364638,"t":12.074821878880304,"p":7.290851700634074e-16},{"policy":"priority","beta":0.726202794,"se":0.0750478716,"t":9.676527508609585,"p":1.146003299730911e-12}],"df":46,"p_method":"two-sided Student t, CR1 region clusters, numerical Simpson integration","BH":"Pending all eligible primary tests; both E01 coefficients retained in family (deviation from one coefficient per edge, avoids post-result selection); conditional results separate from source-cleared confirmatory claims.","methods":["M01 descriptive","M02 HOLD no comparable baseline","M03 descriptive Pearson","M04 descriptive Spearman","M05 descriptive lag correlation","M06 descriptive partial correlation","M07 adjusted pooled association","M08 descriptive DID only; causal HOLD","M09 primary conditional adjusted association","M10 HOLD identification","M11 HOLD balance/support","M12 HOLD donor/placebo"],"limitations":"Official Google mirror identity unresolved; no direct preventive behavior or causal claim; cross-region dependence not addressed by region clustering. Exclude from unconditional evidence; no source flag promotion.","next":"E02 conditional formal analysis; H02 paused"}


## H01 E01 M08 地域単位推定・事前傾向追加診断
{"recorded_jst":"2026-12-19T23:06:45.543+09:00","input_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","selection":"M08 priority; M09 supplementary; no mechanical requirement for all methods; exploratory after prior outcome inspection","method":"Region-level 4-week post minus 8-week pre mean, treated minus control; Welch SE and df conditional on independent regions, not valid confirmatory inference under spatial dependence or endogenous assignment. Pre placebo last4 minus first4; pre slope OLS. Single treated no Welch SE.","results":[{"week":"2021-01-04","policy":"emergency","nT":4,"nC":36,"did":{"diff":1.889880952380952,"se":0.294900637939092,"df":4.221436240948786},"placebo":{"diff":0.07539682539682557,"se":0.1234191236451822,"df":18.613999828766516},"slope":{"diff":0.03089569160997696,"se":0.032602867622231954,"df":21.236284515439575}},{"week":"2021-01-11","policy":"emergency","nT":7,"nC":36,"did":{"diff":1.0477607709750563,"se":0.1808285726383455,"df":12.227060854594242},"placebo":{"diff":0.21740362811791414,"se":0.24007173498759288,"df":13.168905037925509},"slope":{"diff":0.059631789223626,"se":0.05968911824379812,"df":13.4201234061502}},{"week":"2021-04-05","policy":"priority","nT":1,"nC":34,"did":{"diff":1.0257352941176476,"se":null},"placebo":{"diff":1.2573529411764706,"se":null},"slope":{"diff":0.2787615046018408,"se":null}},{"week":"2021-04-12","policy":"priority","nT":1,"nC":32,"did":{"diff":0.31473214285714324,"se":null},"placebo":{"diff":0.4977678571428559,"se":null},"slope":{"diff":0.10374149659863938,"se":null}},{"week":"2021-04-19","policy":"priority","nT":1,"nC":27,"did":{"diff":1.568783068783068,"se":null},"placebo":{"diff":1.132275132275133,"se":null},"slope":{"diff":0.2899974804736709,"se":null}},{"week":"2021-05-03","policy":"priority","nT":2,"nC":27,"did":{"diff":0.822089947089947,"se":0.15129031500142465,"df":26.60180769161365},"placebo":{"diff":0.015873015873015928,"se":0.1781061636533935,"df":2.3878367095912045},"slope":{"diff":0.002393550012597584,"se":0.03560385794474122,"df":4.722638326987523}},{"week":"2021-05-10","policy":"emergency","nT":3,"nC":27,"did":{"diff":2.2453703703703702,"se":0.2328662285177645,"df":6.71618849251082},"placebo":{"diff":0.25793650793650746,"se":0.15009316124249825,"df":20.108391869127797},"slope":{"diff":0.0551146384479716,"se":0.037624989602863305,"df":10.961993699352753}},{"week":"2021-05-10","policy":"priority","nT":3,"nC":27,"did":{"diff":1.12037037037037,"se":0.4190617314977072,"df":2.7308631485639405},"placebo":{"diff":0.22222222222222232,"se":0.20306511282089754,"df":5.6997666973228105},"slope":{"diff":0.047745023935500175,"se":0.041383378512523175,"df":7.483901819601468}},{"week":"2021-08-02","policy":"priority","nT":1,"nC":14,"did":{"diff":0.7448979591836733,"se":null},"placebo":{"diff":0.4081632653061227,"se":null},"slope":{"diff":0.13799805636540322,"se":null}},{"week":"2021-08-16","policy":"priority","nT":5,"nC":14,"did":{"diff":1.0742346938775513,"se":0.20753821908520628,"df":9.199830647382207},"placebo":{"diff":-0.048469387755102566,"se":0.2162685324787643,"df":6.145514675353426},"slope":{"diff":-0.0022594752186589906,"se":0.0444493689935375,"df":6.112236403409239}},{"week":"2021-08-23","policy":"priority","nT":1,"nC":14,"did":{"diff":1.3073979591836733,"se":null},"placebo":{"diff":0.38520408163265296,"se":null},"slope":{"diff":0.13568999028182693,"se":null}},{"week":"2022-01-03","policy":"priority","nT":3,"nC":13,"did":{"diff":1.701465201465202,"se":0.6760399725703161,"df":2.0660720044998504},"placebo":{"diff":-0.8498168498168501,"se":0.4231239963980683,"df":2.5507747763087347},"slope":{"diff":-0.2136752136752138,"se":0.10553902673063081,"df":2.919565715066215}},{"week":"2022-01-17","policy":"priority","nT":13,"nC":11,"did":{"diff":0.8170579420579418,"se":0.22257525794329466,"df":19.502721679708408},"placebo":{"diff":-0.38636363636363846,"se":0.20856415417048668,"df":17.83642479197977},"slope":{"diff":-0.059880595594881236,"se":0.03788835106498291,"df":17.875447267152946}},{"week":"2022-01-24","policy":"priority","nT":18,"nC":11,"did":{"diff":0.4956709956709957,"se":0.13079871320638814,"df":21.502095356046066},"placebo":{"diff":-0.2463924963924944,"se":0.2264369003933341,"df":17.959443120574687},"slope":{"diff":-0.026248883391740585,"se":0.03699576827817217,"df":17.097865923336652}},{"week":"2022-01-31","policy":"priority","nT":1,"nC":11,"did":{"diff":0.4886363636363624,"se":null},"placebo":{"diff":0.5227272727272718,"se":null},"slope":{"diff":0.09106369820655547,"se":null}},{"week":"2022-02-07","policy":"priority","nT":1,"nC":11,"did":{"diff":0.7905844155844162,"se":null},"placebo":{"diff":0.5876623376623373,"se":null},"slope":{"diff":0.07653061224489788,"se":null}}],"decision":"No causal promotion: source HOLD, pretrend equivalence margin not prespecified, spillover and endogenous assignment unresolved. Next evaluate pre-only balancing for strongest multi-region event(s), no selection by post effect. H01 E01 active; E02 paused."}


## H01 E01 M08 介入前共変量バランス重み付け感度分析
{"recorded_jst":"2026-12-19T23:10:54.187+09:00","input_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","methodology_blob":"aa04d340f3853fa26e68372d4e9e4e75a48c693d","method":"Exploratory nonnegative simplex control weighting, minimize sum squared standardized mean differences plus lambda squared distance from uniform weights; projected gradient 10000 iterations tolerance 1e-10. Five pre-only covariates: pre8 residential mean, log1p last week cases, log1p pre4 cases mean, log population, pre8 residential slope. Fixed pooled unweighted SD. All nine multi-treated events, lambda .01,.1,1; no post-outcome selection. Not PSM or SCM.","diagnostic":"Exploratory threshold max absolute SMD <=0.1 and ESS>=5, not prespecified; no causal promotion even if passed; source HOLD and unmeasured confounding/spillovers.","results":[{"week":"2021-01-04","policy":"emergency","nT":4,"nC":36,"before":[3.6455117318867485,2.9849681608160212,2.566633768073554,4.334522144521932,0.2638081802422214],"unweighted":1.889880952380952,"fits":[{"lambda":0.01,"after":[2.72703276410905,1.203993019410255,0.27397204170802897,1.8725244599732522,0.6824268274409042],"ess":1.9867265923376627,"maxWeight":0.540868826570776,"did":2.4564352670041583,"placebo":0.12749817976369782,"weights":[["01",0.540868826570776],["02",0],["03",0],["04",0],["05",0],["06",0],["07",0],["08",0],["10",0],["15",0],["16",0],["17",0],["18",0],["19",0],["20",0],["22",0],["24",0],["25",0],["29",0],["30",0],["31",0],["32",0],["33",0],["34",0.4591311734292241],["35",0],["36",0],["37",0],["38",0],["39",0],["41",0],["42",0],["43",0],["44",0],["45",0],["46",0],["47",0]]},{"lambda":0.1,"after":[2.727184183579265,1.2038585803068842,0.27386833545229855,1.8728504015997225,0.681206478142953],"ess":1.9868715775265124,"maxWeight":0.5406435259889637,"did":2.4561093858054655,"placebo":0.126942974758518,"weights":[["01",0.5406435259889637],["02",0],["03",0],["04",0],["05",0],["06",0],["07",0],["08",0],["10",0],["15",0],["16",0],["17",0],["18",0],["19",0],["20",0],["22",0],["24",0],["25",0],["29",0],["30",0],["31",0],["32",0],["33",0],["34",0.45935647401103624],["35",0],["36",0],["37",0],["38",0],["39",0],["41",0],["42",0],["43",0],["44",0],["45",0],["46",0],["47",0]]},{"lambda":1,"after":[2.7286113538154373,1.202591454707806,0.27289087541183626,1.8759224912548171,0.6697043496960962],"ess":1.9881997098050634,"maxWeight":0.5385200059152389,"did":2.453037865698828,"placebo":0.12171001457683905,"weights":[["01",0.5385200059152389],["02",0],["03",0],["04",0],["05",0],["06",0],["07",0],["08",0],["10",0],["15",0],["16",0],["17",0],["18",0],["19",0],["20",0],["22",0],["24",0],["25",0],["29",0],["30",0],["31",0],["32",0],["33",0],["34",0.46147999408476115],["35",0],["36",0],["37",0],["38",0],["39",0],["41",0],["42",0],["43",0],["44",0],["45",0],["46",0],["47",0]]}]},{"week":"2021-01-11","policy":"emergency","nT":7,"nC":36,"before":[1.6786584852564213,2.2021648329823362,2.439250603318717,1.9253128633863394,0.34204415873697974],"unweighted":1.0477607709750563,"fits":[{"lambda":0.01,"after":[0.16330979921501018,1.1300506735810074,0.2526103559325752,0.43793691402054097,0.1330786528468038],"ess":1.9737286908610436,"maxWeight":0.6457794974418465,"did":1.0594937188299667,"placebo":-0.08672411161141014,"weights":[["01",0.2930585302558012],["02",0],["03",0],["04",0],["05",0],["06",0],["07",0],["08",0],["10",0],["15",0],["16",0],["17",0],["18",0],["19",0],["20",0],["22",0],["24",0],["25",0],["29",0],["30",0],["31",0],["32",0],["33",0],["34",0.6457794974418465],["35",0],["36",0],["37",0],["38",0],["39",0],["41",0],["42",0],["43",0],["44",0],["45",0.061161972302352346],["46",0],["47",0]]},{"lambda":0.1,"after":[0.16966954602096507,1.1260867087698645,0.2568536273237567,0.44068233808673796,0.14198135748310114],"ess":1.9878574294891527,"maxWeight":0.6422170089396223,"did":1.0557877064564758,"placebo":-0.07957439797639054,"weights":[["01",0.294232651544522],["02",0],["03",0],["04",0],["05",0],["06",0],["07",0],["08",0],["10",0],["15",0],["16",0],["17",0],["18",0],["19",0],["20",0],["22",0],["24",0],["25",0],["29",0],["30",0],["31",0],["32",0],["33",0],["34",0.6422170089396223],["35",0],["36",0],["37",0],["38",0],["39",0],["41",0],["42",0],["43",0],["44",0],["45",0.06355033951585577],["46",0],["47",0]]},{"lambda":1,"after":[0.19316080315788575,1.0987235113616372,0.30280317854201366,0.5239782593943183,0.21740724159190192],"ess":2.7260733767165974,"maxWeight":0.523921910416268,"did":1.057197583167484,"placebo":-0.025095673083643355,"weights":[["01",0.2657465580543923],["02",0],["03",0],["04",0],["05",0],["06",0],["07",0],["08",0],["10",0.12723134289957488],["15",0],["16",0],["17",0],["18",0],["19",0],["20",0],["22",0],["24",0],["25",0],["29",0],["30",0],["31",0],["32",0],["33",0],["34",0.523921910416268],["35",0],["36",0],["37",0],["38",0],["39",0],["41",0],["42",0],["43",0.07373663656283898],["44",0],["45",0.009363552066925775],["46",0],["47",0]]}]},{"week":"2021-05-03","policy":"priority","nT":2,"nC":27,"before":[1.2995413835012752,1.271965282908611,0.8222403846438474,1.3575749231254515,0.023903370899855333],"unweighted":0.822089947089947,"fits":[{"lambda":0.01,"after":[-0.01495230480256271,0.0317108865405446,0.0024180976304802315,0.031118427696533668,-0.00911594436172769],"ess":3.20301503566872,"maxWeight":0.44377005578049533,"did":0.44680026511502957,"placebo":-0.017716738192434578,"weights":[["02",0.016923456315161626],["03",0],["05",0],["06",0],["07",0.12384442229901729],["08",0.44377005578049533],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0],["25",0],["29",0.12604330610556183],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0.2894187594997638],["45",0],["46",0]]},{"lambda":0.1,"after":[-0.006025653907546016,0.054476262116887705,-0.004566182390627477,0.032374261329057366,-0.027781814251697116],"ess":3.7055365799136943,"maxWeight":0.4032018514380541,"did":0.45698605404106996,"placebo":-0.029490602277899458,"weights":[["02",0.0037747658771158424],["03",0],["05",0],["06",0],["07",0.15622792253412293],["08",0.4032018514380541],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.00461436016345727],["25",0],["29",0.14537820360321485],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0.2448638517850887],["45",0],["46",0.04193904459894634]]},{"lambda":1,"after":[-0.001221950880091166,0.17527383943139102,-0.01751764523745508,0.0980733781971743,-0.0792053687844604],"ess":6.461779627483118,"maxWeight":0.2352789867089855,"did":0.5063026933373771,"placebo":-0.05917063359230923,"weights":[["02",0.015077469792063288],["03",0],["05",0],["06",0],["07",0.12634936940441666],["08",0.2352789867089855],["09",0.04591762813594204],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.08177826702794412],["25",0.0625960825328155],["29",0.19553663161065293],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0.16381342851605607],["45",0],["46",0.07365213627112391]]}]},{"week":"2021-05-10","policy":"emergency","nT":3,"nC":27,"before":[1.0364406633104803,2.169531903610277,1.3058208543600838,1.912064401237461,0.4940803496584565],"unweighted":2.2453703703703702,"fits":[{"lambda":0.01,"after":[-0.06183376728507195,0.8507474035136334,0.17864748942630032,1.2369206178188792,-0.27155958427283644],"ess":3.1203776661514127,"maxWeight":0.4404154014527465,"did":1.9347715334579545,"placebo":-0.12969117839595068,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.3027277286682833],["08",0],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.09779757794960611],["25",0],["29",0.4404154014527465],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0],["45",0],["46",0.1590592919293641]]},{"lambda":0.1,"after":[-0.0655667424227116,0.8526039879293683,0.1816234706312625,1.236376588569959,-0.26547774851307265],"ess":3.1385820855941846,"maxWeight":0.4445485628943542,"did":1.9210955570620083,"placebo":-0.1300700391547478,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.2887679054505023],["08",0],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.10136652484637065],["25",0],["29",0.4445485628943542],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0],["45",0],["46",0.16531700680877282]]},{"lambda":1,"after":[-0.06609617850688371,0.8828839988799302,0.2102173138138862,1.224482282836608,-0.24185181548992424],"ess":3.431491055134484,"maxWeight":0.43174811786282347,"did":1.8925251589692678,"placebo":-0.1197216972228814,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.25595625561305285],["08",0.024754512015203487],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.10091180572362807],["25",0],["29",0.43174811786282347],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0.01819063338281945],["45",0],["46",0.16843867540247265]]}]},{"week":"2021-05-10","policy":"priority","nT":3,"nC":27,"before":[0.5831773400009183,1.5237242970408165,1.0119897808149023,0.702261695733479,0.42055397654208976],"unweighted":1.12037037037037,"fits":[{"lambda":0.01,"after":[-0.0003101736082432027,0.010403743937850624,-0.0009885476968050089,0.0100130217106658,-0.0013554298975632095],"ess":4.557275265409169,"maxWeight":0.2745016031601173,"did":0.48135252520473804,"placebo":-0.007000634403538264,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.20680436548090506],["08",0],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.08666867093610492],["25",0],["29",0.2745016031601173],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0.20058914513731135],["45",0],["46",0.23143621528556138]]},{"lambda":0.1,"after":[0.003038028841657714,0.03200015081438276,-0.0026237300421278476,0.024443824207672063,-0.008285408936300809],"ess":5.152175297734461,"maxWeight":0.2582744013937928,"did":0.4595620624439617,"placebo":-0.00861892059439251,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786242518978489],["08",0.02769486752019067],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290902615264215],["25",0.00823969001683871],["29",0.2582744013937928],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777314746659292],["42",0.028457638843510442],["44",0.19824140065036225],["45",0],["46",0.2217814087781548]]},{"lambda":1,"after":[-0.00041179182594985875,0.12482702949484908,0.016508721456321318,0.10782139612414493,-0.041366586497241786],"ess":8.199388328059314,"maxWeight":0.19156558637218168,"did":0.49911739623989126,"placebo":-0.009289948706505236,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.13725753112881692],["08",0.06661213504208695],["09",0],["15",0.011335393903779845],["16",0],["18",0],["19",0],["20",0],["22",0.05999889712018902],["25",0.06195738450760078],["29",0.19156558637218168],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.07319925981497674],["42",0.0791734101326657],["44",0.14461754571180346],["45",0.029301094318336177],["46",0.14498176194756268]]}]},{"week":"2021-08-16","policy":"priority","nT":5,"nC":14,"before":[0.8627687198431032,1.79133669004853,0.8238324035003635,0.11289332355569368,-0.02759398340142658],"unweighted":1.0742346938775513,"fits":[{"lambda":0.01,"after":[-0.008275390433607283,0.3221241403108034,-0.04301136942795922,0.01603292340548794,0.26851633033778144],"ess":3.0444192660868405,"maxWeight":0.4950294246471452,"did":1.009595774754413,"placebo":0.17248391483485603,"weights":[["02",0],["03",0],["05",0],["06",0],["15",0.01940968059580475],["18",0],["20",0.10821035226344904],["29",0.1968240917941923],["30",0],["31",0.18052645069940876],["32",0],["35",0],["36",0],["44",0.4950294246471452]]},{"lambda":0.1,"after":[-0.016318066260352426,0.32892477499248585,-0.05221019093317428,0.0041962262546176125,0.2595382227661865],"ess":3.1391952790177755,"maxWeight":0.4778921043959906,"did":1.0108579773586877,"placebo":0.17033916327184828,"weights":[["02",0],["03",0],["05",0],["06",0],["15",0.01416438620941525],["18",0],["20",0.11981125785093154],["29",0.206178585978776],["30",0],["31",0.18195366556488657],["32",0],["35",0],["36",0],["44",0.4778921043959906]]},{"lambda":1,"after":[0.0019514551953941084,0.38588304390707423,-0.11227782108652759,-0.05657950643013698,0.21923239131205602],"ess":4.017333776934381,"maxWeight":0.36173480778602407,"did":1.016403644220472,"placebo":0.15100522544012174,"weights":[["02",0],["03",0.06277207296793781],["05",0],["06",0],["15",0.02102577439377702],["18",0],["20",0.09985305161644041],["29",0.27460162868905846],["30",0],["31",0.167813336386136],["32",0],["35",0.01219932816062618],["36",0],["44",0.36173480778602407]]}]},{"week":"2022-01-03","policy":"priority","nT":3,"nC":13,"before":[0.6067097520878467,2.879479760502396,1.571188420544113,1.4458065844878836,-1.3131352050916123],"unweighted":1.701465201465202,"fits":[{"lambda":0.01,"after":[0.03716624906980748,1.4433464215753324,0.8820002966855769,0.7120494257044174,-1.130144400307334],"ess":1.3512317302587744,"maxWeight":0.8464574362813144,"did":1.8401526739309788,"placebo":-0.9018086444281554,"weights":[["03",0],["04",0],["05",0],["16",0],["18",0],["19",0],["25",0.1535425637186855],["29",0.8464574362813144],["30",0],["31",0],["36",0],["38",0],["39",0]]},{"lambda":0.1,"after":[0.027189153326981436,1.4333876449258405,0.8714481880925344,0.7095172483746195,-1.1531087226069183],"ess":1.3873044169046127,"maxWeight":0.8322817542426902,"did":1.842430908544329,"placebo":-0.9114278572400794,"weights":[["03",0],["04",0],["05",0],["16",0],["18",0],["19",0],["25",0.16771824575730976],["29",0.8322817542426902],["30",0],["31",0],["36",0],["38",0],["39",0]]},{"lambda":1,"after":[-0.040715600300019625,1.3656075722231855,0.7996298601215783,0.6922830870362917,-1.3094053732715762],"ess":1.6361139632111537,"maxWeight":0.7358011529595331,"did":1.8579367194648366,"placebo":-0.9768968366822215,"weights":[["03",0],["04",0],["05",0],["16",0],["18",0],["19",0],["25",0.2641988470404669],["29",0.7358011529595331],["30",0],["31",0],["36",0],["38",0],["39",0]]}]},{"week":"2022-01-17","policy":"priority","nT":13,"nC":11,"before":[0.7222207820280054,1.1511394550123657,0.9607047806830867,1.491973058923368,-0.6558910213409573],"unweighted":0.8170579420579418,"fits":[{"lambda":0.01,"after":[0.4288187834066266,0.3401528914811393,-0.017030908050193583,0.8867354900923577,-0.15988801057644345],"ess":2.608607489464539,"maxWeight":0.4956928323010281,"did":0.8776169242802561,"placebo":-0.18212701365956896,"weights":[["03",0],["04",0.3245139497296669],["05",0],["16",0],["18",0],["19",0],["25",0.17979321796930486],["29",0.4956928323010281],["31",0],["36",0],["38",0]]},{"lambda":0.1,"after":[0.4247972258554513,0.3425701425932539,-0.018484103737999635,0.8851250783447202,-0.17448567958416888],"ess":2.646770572585519,"maxWeight":0.4862393906917175,"did":0.8824949871998906,"placebo":-0.19064887471505276,"weights":[["03",0],["04",0.3254922329001305],["05",0],["16",0],["18",0],["19",0],["25",0.188268376408152],["29",0.4862393906917175],["31",0],["36",0],["38",0]]},{"lambda":1,"after":[0.4153966403681346,0.34875219764857096,-0.017419519749323483,0.8803074622254945,-0.2601171493184431],"ess":2.9644657766111995,"maxWeight":0.41646216214043963,"did":0.9043703416806248,"placebo":-0.23739801611843436,"weights":[["03",0],["04",0.3248423174334134],["05",0],["16",0],["18",0],["19",0],["25",0.24093619392542087],["29",0.41646216214043963],["31",0],["36",0],["38",0.017759326500726057]]}]},{"week":"2022-01-24","policy":"priority","nT":18,"nC":11,"before":[0.0699980717183357,0.8774304736596021,0.8321996746379731,1.197922831682561,-0.28007677061327135],"unweighted":0.4956709956709957,"fits":[{"lambda":0.01,"after":[-0.11323479777945666,0.08357865023240363,0.09601879367925996,0.5262186136408211,0.041869822830778836],"ess":3.408559014017647,"maxWeight":0.38408770526256975,"did":0.48043643527792956,"placebo":0.07028588670702618,"weights":[["03",0],["04",0.2720758161880578],["05",0],["16",0],["18",0],["19",0],["25",0.09217261239686736],["29",0.38408770526256975],["31",0],["36",0],["38",0.251663866152505]]},{"lambda":0.1,"after":[-0.1191870503967995,0.08488312442298047,0.09477254444561724,0.5260850769925827,0.028337311008709093],"ess":3.469250034429767,"maxWeight":0.3748543636612751,"did":0.4869692090412179,"placebo":0.06092946539161215,"weights":[["03",0],["04",0.2710949241230062],["05",0],["16",0],["18",0],["19",0],["25",0.10099072223375569],["29",0.3748543636612751],["31",0],["36",0],["38",0.253059989981963]]},{"lambda":1,"after":[-0.1568697828575536,0.09073506332363207,0.08512403124329172,0.5251966282820277,-0.048309168226855825],"ess":3.772913852310068,"maxWeight":0.32252457669580564,"did":0.5250522114113707,"placebo":0.006534197082832982,"weights":[["03",0],["04",0.2654655298817464],["05",0],["16",0],["18",0],["19",0],["25",0.15272733961419338],["29",0.32252457669580564],["31",0],["36",0],["38",0.2592825538082546]]}]}]}


## H01 E01 M08 地域除外感度分析・推論限界
{"recorded_jst":"2026-12-19T23:13:26.559+09:00","input_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","event":"2021-05-10","policy":"priority","method":"Leave one region out, refit pre-only simplex weights lambda .1, fixed original pooled SD. Treated exclusions change target population. No valid causal CI: 3 treated, selected event, source HOLD, assignment exchangeability not established. Ranges are sensitivity, not confidence intervals.","base":{"did":0.4595620624439617,"placebo":-0.00861892059439251,"maxSMD":0.03200015081438276,"ess":5.152175297734461,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786242518978489],["08",0.02769486752019067],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290902615264215],["25",0.00823969001683871],["29",0.2582744013937928],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777314746659292],["42",0.028457638843510442],["44",0.19824140065036225],["45",0],["46",0.2217814087781548]]},"controls":[{"excluded":"02","did":0.45956168500543426,"placebo":-0.008619211235858959,"maxSMD":0.03199928333794101,"ess":5.1521606633695844,"iterations":10000,"weights":[["03",0],["05",0],["06",0],["07",0.17862348683925006],["08",0.027693562830342466],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291015431639353],["25",0.008240702206806387],["29",0.258274515844104],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777183111862402],["42",0.028455717899754106],["44",0.19824269500410224],["45",0],["46",0.22178198194738485]]},{"excluded":"03","did":0.4595617343216568,"placebo":-0.00861917325435213,"maxSMD":0.031999396684556855,"ess":5.152162575230406,"iterations":10000,"weights":[["02",0],["05",0],["06",0],["07",0.17862358683523927],["08",0.027693733328200857],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291000687981143],["25",0.008240569907484058],["29",0.25827450090751874],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.0057772002929266],["42",0.02845596892908278],["44",0.1982425258592215],["45",0],["46",0.22178190706051484]]},{"excluded":"05","did":0.4595616443240069,"placebo":-0.008619242578821407,"maxSMD":0.031999189833656516,"ess":5.152159086805862,"iterations":10000,"weights":[["02",0],["03",0],["06",0],["07",0.17862340428928716],["08",0.02769342213490026],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.0729102759952554],["25",0.00824081142863137],["29",0.2582745281325688],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777168973501537],["42",0.028455510751438515],["44",0.19824283457884825],["45",0],["46",0.22178204371556864]]},{"excluded":"06","did":0.4595617475462985,"placebo":-0.008619163068403157,"maxSMD":0.03199942707984581,"ess":5.152163087874462,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["07",0.17862361365458712],["08",0.027693779052469985],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.0729099673391672],["25",0.008240534423933491],["29",0.2582744969044531],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.0057772048977587885],["42",0.028456036250213923],["44",0.1982424804980933],["45",0],["46",0.22178188697932313]]},{"excluded":"07","did":0.2565864214463339,"placebo":-0.04228852925170257,"maxSMD":0.046813646864208414,"ess":4.548697663970273,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["08",0.043443783366303314],["09",0],["15",0.0006709361680222503],["16",0],["18",0],["19",0],["20",0],["22",0.10422968605277794],["25",0],["29",0.2928782374384006],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0.08141747912309989],["44",0.21933038219178483],["45",0],["46",0.25802949565961114]]},{"excluded":"08","did":0.4735592830290779,"placebo":-0.011946646744813716,"maxSMD":0.02899819486816542,"ess":5.058499731054466,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.18662843483511904],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.08934555229276903],["25",0.014338413083703979],["29",0.26798394347441495],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.00969076003158693],["42",0.03006312862152592],["44",0.1778040288064459],["45",0],["46",0.22414573885443423]]},{"excluded":"09","did":0.4595618373320006,"placebo":-0.00861909392283522,"maxSMD":0.03199963343881217,"ess":5.152166568797925,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786237956870019],["08",0.027694089445626437],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290969893401794],["25",0.008240293588141878],["29",0.2582744696994011],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.00577723618968542],["42",0.02845649325244816],["44",0.1982421725665942],["45",0],["46",0.221781750637083]]},{"excluded":"15","did":0.45956190140124376,"placebo":-0.008619044554365018,"maxSMD":0.031999780700811234,"ess":5.1521690513836536,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862392572923125],["08",0.027694311054575788],["09",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290950727053305],["25",0.008240121526904969],["29",0.25827445036430074],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.0057772584373143405],["42",0.0284568195300221],["44",0.1982419527251601],["45",0],["46",0.22178165336195751]]},{"excluded":"16","did":0.4595617512339232,"placebo":-0.008619160228134248,"maxSMD":0.03199943555540889,"ess":5.152163230824106,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862362113285468],["08",0.027693791802313444],["09",0],["15",0],["18",0],["19",0],["20",0],["22",0.07290995631361548],["25",0.00824052452976424],["29",0.2582744957881276],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.00577720618188846],["42",0.028456055022173327],["44",0.1982424678494972],["45",0],["46",0.22178188137976546]]},{"excluded":"18","did":0.45956171269075896,"placebo":-0.008619189915482828,"maxSMD":0.03199934696832692,"ess":5.15216173674489,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862354296561975],["08",0.027693658537220937],["09",0],["15",0],["16",0],["19",0],["20",0],["22",0.07291007155681771],["25",0.008240627949710819],["29",0.2582745074538049],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777192762425215],["42",0.028455858812295017],["44",0.1982426000560409],["45",0],["46",0.2217819399060647]]},{"excluded":"19","did":0.4595617846794765,"placebo":-0.00861913446883511,"maxSMD":0.031999512425695584,"ess":5.152164527376791,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862368895290776],["08",0.027693907434896477],["09",0],["15",0],["16",0],["18",0],["20",0],["22",0.07290985632039292],["25",0.008240434800397782],["29",0.2582744856605711],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777217831510056],["42",0.028456225271507107],["44",0.1982423531347961],["45",0],["46",0.22178183059302067]]},{"excluded":"20","did":0.4595619086870868,"placebo":-0.008619038971236392,"maxSMD":0.03199979743770473,"ess":5.152169335172326,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786239403518089],["08",0.02769433612236426],["09",0],["15",0],["16",0],["18",0],["19",0],["22",0.07290948562639907],["25",0.008240102191197465],["29",0.25827444807819133],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777261058873904],["42",0.028456856442904292],["44",0.1982419278461129],["45",0],["46",0.22178164228214797]]},{"excluded":"22","did":0.5189509324469141,"placebo":0.01688493301233862,"maxSMD":0.044517867612211715,"ess":5.035766304009483,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.22870900844101413],["08",0.10185002474702426],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["25",0.0196023097186338],["29",0.20750684018412238],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0.006755445256519384],["44",0.2234902966568571],["45",0.0061152353459626285],["46",0.2059708396498664]]},{"excluded":"25","did":0.45468415058187417,"placebo":-0.008120763765953498,"maxSMD":0.031884142435458396,"ess":5.137183493903411,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17700695815782433],["08",0.02918371864806632],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07601864897138454],["29",0.26047651792573523],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.009571504168356436],["42",0.028752276552062226],["44",0.2007083864333467],["45",0],["46",0.2182819891432242]]},{"excluded":"29","did":0.7563117199438205,"placebo":0.044268057974604424,"maxSMD":0.16296699651247107,"ess":4.264653540945723,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.33314280570656396],["08",0.1274753460385331],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0],["25",0.15063785692424303],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.10935093860717034],["42",0],["44",0.2692571550073568],["45",0],["46",0.010135897716132804]]},{"excluded":"30","did":0.4595619710045804,"placebo":-0.008618990989798903,"maxSMD":0.03199994066193884,"ess":5.152171751638195,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862406663942956],["08",0.027694551512084394],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290929938539749],["25",0.008239935111803265],["29",0.2582744291667355],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777282808325133],["42",0.028457173570165414],["44",0.1982417141608476],["45",0],["46",0.22178154764521157]]},{"excluded":"31","did":0.4595615390933103,"placebo":-0.008619323651130717,"maxSMD":0.03199894796679874,"ess":5.152155008559221,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786231907709389],["08",0.027693058208882824],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291059072954285],["25",0.008241093933707937],["29",0.25827455992640325],["30",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777132394186337],["42",0.028454974936475263],["44",0.1982431956069777],["45",0],["46",0.22178220349288494]]},{"excluded":"32","did":0.45956143061380983,"placebo":-0.00861940724249699,"maxSMD":0.031998698627815875,"ess":5.152150805132669,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862297057452253],["08",0.027692682978080703],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291091525942775],["25",0.00824138528058348],["29",0.25827459265640396],["30",0],["31",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777094733166774],["42",0.028454422480009043],["44",0.1982435678440535],["45",0],["46",0.2217823681937524]]},{"excluded":"35","did":0.45956194349391,"placebo":-0.008619012171746654,"maxSMD":0.03199987743417079,"ess":5.152170684870498,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862401088813967],["08",0.027694456425870557],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290938160366467],["25",0.008240008871171094],["29",0.2582744375151847],["30",0],["31",0],["32",0],["36",0],["37",0],["39",0],["41",0.005777273207025026],["42",0.02845703357078262],["44",0.1982418084945845],["45",0],["46",0.22178158942357715]]},{"excluded":"36","did":0.4595618720831437,"placebo":-0.00861906715814742,"maxSMD":0.03199971330977855,"ess":5.152167915960922,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862386615364623],["08",0.027694209591389546],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290959503821161],["25",0.008240200357261036],["29",0.25827445917605407],["30",0],["31",0],["32",0],["35",0],["37",0],["39",0],["41",0.005777248294535209],["42",0.028456670146699285],["44",0.19824205337448117],["45",0],["46",0.22178169786772167]]},{"excluded":"37","did":0.4595619931742039,"placebo":-0.008618973936441954,"maxSMD":0.031999991609408154,"ess":5.1521726120696245,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786241114801142],["08",0.027694628068014697],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290923320876785],["25",0.008239875793383993],["29",0.2582744223933066],["30",0],["31",0],["32",0],["35",0],["36",0],["39",0],["41",0.005777290593594252],["42",0.0284572862894059],["44",0.19824163820488025],["45",0],["46",0.22178151396853232]]},{"excluded":"39","did":0.4595616648250622,"placebo":-0.008619226786081846,"maxSMD":0.031999236953638044,"ess":5.15215988141061,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786234458774569],["08",0.02769349302736476],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.0729102146873783],["25",0.008240756404199799],["29",0.2582745219334812],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["41",0.005777176105140098],["42",0.028455615128019408],["44",0.19824276425024712],["45",0],["46",0.22178201258671235]]},{"excluded":"41","did":0.45741871088460595,"placebo":-0.009814532518674035,"maxSMD":0.03140707339151991,"ess":5.127776206555534,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17696926937738025],["08",0.02881909153716502],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.06909291171335957],["25",0.012714812785944026],["29",0.25778939647009197],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["42",0.029894587147620676],["44",0.1984031982775725],["45",0],["46",0.22631673269086594]]},{"excluded":"42","did":0.4870023125839136,"placebo":-0.0009152926521620586,"maxSMD":0.027056476704676286,"ess":5.007575801904188,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.19954602606584168],["08",0.029788709105674487],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07137544001306502],["25",0.009761818328127165],["29",0.24803577728797482],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.012240002122782472],["44",0.21546110950440894],["45",0],["46",0.2137911175721253]]},{"excluded":"44","did":0.5257916207953383,"placebo":-0.014054586787618728,"maxSMD":0.07035754143518168,"ess":4.493550402895888,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.24832058760256417],["08",0],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.0436545408007476],["25",0],["29",0.3006318043772576],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0.11003318856118456],["45",0.07034057591480371],["46",0.22701930274344226]]},{"excluded":"45","did":0.4595619227172447,"placebo":-0.008619028281273255,"maxSMD":0.03199982964872004,"ess":5.1521698845757,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862396818218307],["08",0.027694384130979112],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07290944424688343],["25",0.008240065413988001],["29",0.25827444350289447],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777266288536916],["42",0.028456927147156263],["44",0.1982418801766829],["46",0.22178162091069586]]},{"excluded":"46","did":0.7873199058873201,"placebo":0.04031464216672598,"maxSMD":0.1057062084923576,"ess":3.9941555959495596,"iterations":10000,"weights":[["02",0.0036160772052290634],["03",0],["05",0],["06",0],["07",0.4048113689981333],["08",0],["09",0.050883092677973474],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07527322681464513],["25",0],["29",0.14132170149409803],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.108498760140814],["42",0],["44",0.21559577266910684],["45",0]]}],"treated":[{"excluded":"10","did":0.7862027890259483,"placebo":0.04891783079668599,"maxSMD":0.009978697849443253,"ess":7.290856506514592,"iterations":5024,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.13167898556807747],["08",0],["09",0],["15",0.07573000197749061],["16",0],["18",0],["19",0],["20",0],["22",0.032812610839627276],["25",0.06833161326307034],["29",0.12682217260867065],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0.00442880808128957],["39",0],["41",0.0240436717307847],["42",0.18393086470802267],["44",0.2186615746791877],["45",0.09016479812345142],["46",0.04339489842032751]]},{"excluded":"17","did":0.45843121320101904,"placebo":-0.07849326544016089,"maxSMD":0.2304704950125754,"ess":3.513746621234012,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.22716054312407583],["08",0],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.10804316788156589],["25",0],["29",0.34551704983985565],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0],["45",0],["46",0.31927923915450274]]},{"excluded":"43","did":0.2851721935322318,"placebo":-0.02428303271291421,"maxSMD":0.03171034188258211,"ess":5.937905997557873,"iterations":10000,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1245986978445215],["08",0.03945039819205586],["09",0.034177430843374795],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.041955265110780696],["25",0.04510645890528918],["29",0.27738362803281663],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0.003614834072139291],["39",0],["41",0.059604100157842135],["42",0],["44",0.15441783447346288],["45",0.015291384135120312],["46",0.2043999682325967]]}]}


## H01 E01 M08 最終最適化収束検証
{"recorded_jst":"2026-12-19T23:17:43.117+09:00","input_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","method":"Pairwise feasible coordinate descent on identical convex quadratic simplex objective lambda=.1; equal average group sample variances for scaling, pre4 mean log1p weekly cases (reproduces prior SMD). KKT half-gradient active-to-min gap <1e-10; warm start prior weights.","converged":31,"max_gap":9.995779204352573e-11,"max_delta":0.0033445869448789356,"base":{"excluded":null,"it":925,"gap":9.41897670969638e-11,"did":0.45956122055838133,"delta":-8.418855803604686e-7,"sum":1,"min":0,"ess":5.152142649266121,"maxSMD":0.03199821469290447,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254342396813],["08",0.02769195463110107],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154545745157],["25",0.008241950711395423],["29",0.2582746558868626],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022176101812],["42",0.02845334957784651],["44",0.19824429078358927],["45",0],["46",0.22178268735168347]]},"control_range":[0.2566537166088876,0.7906644928321991],"treated_range":[0.2846513889428719,0.7862027123259395],"positive":30,"eligible_controls":23,"source_status":"HOLD official Google distribution identity and policy coverage unresolved; causal inference HOLD; E01 computational closure only; E02 next conditional; H02 paused","fits":[{"excluded":null,"it":925,"gap":9.41897670969638e-11,"did":0.45956122055838133,"delta":-8.418855803604686e-7,"sum":1,"min":0,"ess":5.152142649266121,"maxSMD":0.03199821469290447,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254342396813],["08",0.02769195463110107],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154545745157],["25",0.008241950711395423],["29",0.2582746558868626],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022176101812],["42",0.02845334957784651],["44",0.19824429078358927],["45",0],["46",0.22178268735168347]]},{"excluded":"02","it":936,"gap":9.28338517169891e-11,"did":0.459561220569519,"delta":-4.6443591528166905e-7,"sum":1,"min":0,"ess":5.152142649289363,"maxSMD":0.03199821469140994,"weights":[["03",0],["05",0],["06",0],["07",0.17862254342908215],["08",0.027691954630154576],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154544393008],["25",0.008241950728874464],["29",0.25827465588542337],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.00577702216668125],["42",0.02845334958325986],["44",0.19824429076732147],["45",0],["46",0.2217826873652726]]},{"excluded":"03","it":887,"gap":9.657727395584459e-11,"did":0.4595612205702635,"delta":-5.137513933162197e-7,"sum":1,"min":0,"ess":5.1521426489376605,"maxSMD":0.03199821467905112,"weights":[["02",0],["05",0],["06",0],["07",0.17862254344778958],["08",0.027691954651694686],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154543080407],["25",0.008241950707892428],["29",0.2582746558789266],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022157054188],["42",0.028453349561163504],["44",0.1982442908070868],["45",0],["46",0.22178268735758808]]},{"excluded":"05","it":1031,"gap":9.656225818943653e-11,"did":0.45956122078905426,"delta":-4.235349526648946e-7,"sum":1,"min":0,"ess":5.15214264962418,"maxSMD":0.03199821471009734,"weights":[["02",0],["03",0],["06",0],["07",0.17862254354347537],["08",0.027691954215191713],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154565097667],["25",0.008241950825982948],["29",0.2582746560740139],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.00577702221718049],["42",0.028453349781420015],["44",0.198244290258104],["45",0],["46",0.22178268743365515]]},{"excluded":"06","it":1105,"gap":9.88133463941665e-11,"did":0.45956122088408624,"delta":-5.266622122857001e-7,"sum":1,"min":0,"ess":5.152142649439272,"maxSMD":0.03199821470178696,"weights":[["02",0],["03",0],["05",0],["07",0.17862254361690788],["08",0.02769195418258107],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154566692565],["25",0.008241950827854774],["29",0.2582746560666479],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.0057770222427360515],["42",0.028453349736666113],["44",0.1982442902481742],["45",0],["46",0.22178268741150625]]},{"excluded":"07","it":2065,"gap":9.787043397935236e-11,"did":0.2566537166088876,"delta":0.00006729516255365997,"sum":0.9999999999999996,"min":0,"ess":4.545968338353056,"maxSMD":0.046722658267169835,"weights":[["02",0],["03",0],["05",0],["06",0],["08",0.04278354493315681],["09",0],["15",0.0007157109917129139],["16",0],["18",0],["19",0],["20",0],["22",0.10462086347752383],["25",0],["29",0.2932990562110998],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0.08166009815584187],["44",0.2187212060804258],["45",0],["46",0.2581995201502385]]},{"excluded":"08","it":1170,"gap":8.318062905132706e-11,"did":0.47354953452718906,"delta":-0.000009748501888839911,"sum":1.0000000000000002,"min":0,"ess":5.058409810606776,"maxSMD":0.028991371927383006,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.18661946841386806],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.0893482556019144],["25",0.014343686472472266],["29",0.2679811511214679],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.009686792967469614],["42",0.030047211640412522],["44",0.17782402085936622],["45",0],["46",0.22414941292302917]]},{"excluded":"09","it":1044,"gap":9.571282655329583e-11,"did":0.45956122083165085,"delta":-6.165003497704546e-7,"sum":0.9999999999999997,"min":0,"ess":5.152142649360225,"maxSMD":0.03199821469967071,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254358126503],["08",0.027691954193760932],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154566613048],["25",0.008241950817242423],["29",0.25827465607673966],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.00577702223093651],["42",0.028453349751768105],["44",0.19824429025927962],["45",0],["46",0.22178268742287705]]},{"excluded":"15","it":1062,"gap":9.281225787916014e-11,"did":0.4595612207094195,"delta":-6.806918242396875e-7,"sum":0.9999999999999993,"min":0,"ess":5.152142649613583,"maxSMD":0.031998214710179565,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254348439427],["08",0.027691954217695842],["09",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154565248814],["25",0.008241950829820729],["29",0.2582746560879613],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022191334039],["42",0.028453349816856505],["44",0.1982442902606793],["45",0],["46",0.2217826874587692]]},{"excluded":"16","it":869,"gap":9.959821856142526e-11,"did":0.45956122061932425,"delta":-5.306145989258937e-7,"sum":1.0000000000000002,"min":0,"ess":5.152142649184166,"maxSMD":0.03199821468392154,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254347407203],["08",0.027691954644427395],["09",0],["15",0],["18",0],["19",0],["20",0],["22",0.07291154544432006],["25",0.008241950720532559],["29",0.2582746558522234],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022183761652],["42",0.028453349524612297],["44",0.1982442908296499],["45",0],["46",0.22178268732640077]]},{"excluded":"18","it":919,"gap":9.05042152332669e-11,"did":0.4595612205081756,"delta":-4.921825833559268e-7,"sum":1.0000000000000002,"min":0,"ess":5.152142649126709,"maxSMD":0.03199821468339793,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786225433792469],["08",0.0276919546162235],["09",0],["15",0],["16",0],["19",0],["20",0],["22",0.0729115454456084],["25",0.008241950749552744],["29",0.25827465590497733],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022134022493],["42",0.02845334960992674],["44",0.19824429075619526],["45",0],["46",0.22178268740424678]]},{"excluded":"19","it":901,"gap":9.801448541679747e-11,"did":0.45956122050990533,"delta":-5.641695711711137e-7,"sum":1.0000000000000002,"min":0,"ess":5.1521426493624105,"maxSMD":0.031998214692354324,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254338722577],["08",0.027691954660348555],["09",0],["15",0],["16",0],["18",0],["20",0],["22",0.0729115454096696],["25",0.008241950745726834],["29",0.2582746558827314],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022126846378],["42",0.02845334962051114],["44",0.1982442907727786],["45",0],["46",0.2217826873941619]]},{"excluded":"20","it":1085,"gap":9.995779204352573e-11,"did":0.4595612208546642,"delta":-6.878324225745303e-7,"sum":0.9999999999999996,"min":0,"ess":5.1521426497086225,"maxSMD":0.03199821470919488,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254358389754],["08",0.027691954171684827],["09",0],["15",0],["16",0],["18",0],["19",0],["22",0.07291154569677918],["25",0.008241950817341725],["29",0.25827465607258826],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.0057770222696118],["42",0.02845334974096651],["44",0.19824429024790977],["45",0],["46",0.22178268739921989]]},{"excluded":"22","it":937,"gap":9.212836049599105e-11,"did":0.5191695782936963,"delta":0.0002186458467821062,"sum":0.9999999999999999,"min":0,"ess":5.030953534033809,"maxSMD":0.04441116338875595,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.22898762312027965],["08",0.10189651671026224],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["25",0.019494072623823234],["29",0.20741060385617424],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0.006377031426345746],["44",0.2238437605714867],["45",0.006156805012474648],["46",0.20583358667915355]]},{"excluded":"25","it":885,"gap":9.976472425954341e-11,"did":0.45467964223559587,"delta":-0.000004508346278297992,"sum":1,"min":0,"ess":5.137166070196,"maxSMD":0.0318820326894758,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17700117429686632],["08",0.029179669781755464],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.0760261490733905],["29",0.2604768895881405],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.009575658324654972],["42",0.028745078411811],["44",0.20071523198640945],["45",0],["46",0.21828014853697195]]},{"excluded":"29","it":877,"gap":8.796623152118599e-11,"did":0.75771575509307,"delta":0.0014040351492494718,"sum":1,"min":0,"ess":4.2591628116197535,"maxSMD":0.163014653787304,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.3342850842979101],["08",0.12704022728506506],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0],["25",0.15069467885049975],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.10953792375702127],["42",0],["44",0.268507058785298],["45",0],["46",0.009935027024205807]]},{"excluded":"30","it":922,"gap":9.380013432647161e-11,"did":0.4595612205507462,"delta":-7.504538341862599e-7,"sum":1.0000000000000002,"min":0,"ess":5.152142649207947,"maxSMD":0.03199821468826361,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254342028772],["08",0.027691954656569668],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154543275784],["25",0.00824195071748151],["29",0.2582746558763749],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.00577702216355768],["42",0.02845334956946546],["44",0.1982442908024373],["45",0],["46",0.22178268736106804]]},{"excluded":"31","it":982,"gap":9.462622352351957e-11,"did":0.45956122080102735,"delta":-3.1829228297475254e-7,"sum":1,"min":0,"ess":5.152142649739206,"maxSMD":0.031998214715893286,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786225435440704],["08",0.02769195419942795],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154566519722],["25",0.008241950832712827],["29",0.25827465607459327],["30",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022229320893],["42",0.028453349777948292],["44",0.198244290246053],["45",0],["46",0.2217826874306761]]},{"excluded":"32","it":818,"gap":9.363274044993375e-11,"did":0.45956122059062665,"delta":-2.1002318317808744e-7,"sum":0.9999999999999999,"min":0,"ess":5.1521426492666365,"maxSMD":0.0319982146860555,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254343884085],["08",0.027691954635668595],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154542981558],["25",0.008241950761120947],["29",0.2582746558618744],["30",0],["31",0],["35",0],["36",0],["37",0],["39",0],["41",0.0057770221529179],["42",0.02845334955609783],["44",0.1982442907953894],["45",0],["46",0.22178268736827447]]},{"excluded":"35","it":1134,"gap":8.61546389785417e-11,"did":0.4595612207076428,"delta":-7.227862671710383e-7,"sum":0.9999999999999997,"min":0,"ess":5.152142649729959,"maxSMD":0.03199821471681613,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254347587414],["08",0.027691954230531116],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154563977129],["25",0.008241950842632073],["29",0.2582746560805774],["30",0],["31",0],["32",0],["36",0],["37",0],["39",0],["41",0.00577702218516547],["42",0.028453349818214846],["44",0.19824429026180462],["45",0],["46",0.22178268746542865]]},{"excluded":"36","it":938,"gap":9.698003511360298e-11,"did":0.45956122052291337,"delta":-6.515602303247547e-7,"sum":0.9999999999999996,"min":0,"ess":5.1521426488050235,"maxSMD":0.03199821467423222,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786225434026444],["08",0.027691954625103467],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154543826801],["25",0.008241950736138974],["29",0.2582746559021316],["30",0],["31",0],["32",0],["35",0],["37",0],["39",0],["41",0.0057770221289992615],["42",0.0284533495872745],["44",0.19824429077849204],["45",0],["46",0.2217826874009472]]},{"excluded":"37","it":898,"gap":9.777439968772228e-11,"did":0.4595612205264473,"delta":-7.726477565528356e-7,"sum":1.0000000000000004,"min":0,"ess":5.152142649176603,"maxSMD":0.03199821468680911,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786225434000996],["08",0.027691954665663467],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.0729115454046582],["25",0.00824195074876514],["29",0.2582746558751004],["30",0],["31",0],["32",0],["35",0],["36",0],["39",0],["41",0.0057770221259155225],["42",0.028453349591896968],["44",0.19824429079252243],["45",0],["46",0.2217826873953788]]},{"excluded":"39","it":996,"gap":9.821352064953714e-11,"did":0.4595612208006512,"delta":-4.4402441101709655e-7,"sum":1.0000000000000009,"min":0,"ess":5.152142649571197,"maxSMD":0.03199821470578275,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.1786225435432371],["08",0.027691954159460453],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154569605347],["25",0.00824195082819708],["29",0.2582746560970718],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["41",0.005777022239535646],["42",0.02845334977885944],["44",0.19824429022214118],["45",0],["46",0.2217826874354445]]},{"excluded":"41","it":1335,"gap":9.783414356423492e-11,"did":0.457417709628669,"delta":-0.000001001255936938783,"sum":0.9999999999999999,"min":0,"ess":5.12768052183747,"maxSMD":0.031403050860958695,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17696992464657801],["08",0.028813892808437522],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.06909828580754092],["25",0.012712686625614842],["29",0.2577920194973252],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["42",0.0298881316244045],["44",0.19840802392429338],["45",0],["46",0.2263170350658055]]},{"excluded":"42","it":1183,"gap":9.934537914535468e-11,"did":0.48692724717492686,"delta":-0.00007506540898671865,"sum":1.0000000000000002,"min":0,"ess":5.007367931880237,"maxSMD":0.027038085465095618,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.19947420683342415],["08",0.029746318683500247],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07141062847781363],["25",0.009784143775548442],["29",0.24807027450573718],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.01222160203096378],["44",0.21545654733105915],["45",0],["46",0.21383627836195362]]},{"excluded":"44","it":853,"gap":7.836187254639526e-11,"did":0.5276096306829439,"delta":0.0018180098876056094,"sum":0.9999999999999996,"min":0,"ess":4.488370676791341,"maxSMD":0.07024585257491502,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.2500407521588432],["08",0],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.04327098958777999],["25",0],["29",0.3002480852981116],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0.10919335319664784],["45",0.07066411137843],["46",0.22658270838018696]]},{"excluded":"45","it":883,"gap":9.620669538801252e-11,"did":0.45956122062814986,"delta":-7.020890948616909e-7,"sum":0.9999999999999999,"min":0,"ess":5.152142649424759,"maxSMD":0.03199821469462184,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.17862254348677561],["08",0.027691954656454038],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07291154544138526],["25",0.008241950697233122],["29",0.25827465585144554],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.005777022200991456],["42",0.02845334954351461],["44",0.19824429081508027],["46",0.2217826873071199]]},{"excluded":"46","it":1416,"gap":9.858297511655678e-11,"did":0.7906644928321991,"delta":0.0033445869448789356,"sum":0.9999999999999991,"min":0,"ess":3.955593367289913,"maxSMD":0.10518022114362688,"weights":[["02",0.003096976263905894],["03",0],["05",0],["06",0],["07",0.4090659552688601],["08",0],["09",0.05155775239798063],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.07329439177752485],["25",0],["29",0.14056918093807308],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0.10784072345851338],["42",0],["44",0.21457501989514116],["45",0]]},{"excluded":"10","it":442,"gap":9.387953608941402e-11,"did":0.7862027123259395,"delta":-7.670000878867711e-8,"sum":1,"min":0,"ess":7.290855623925672,"maxSMD":0.009978668350592116,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.13167899981139564],["08",0],["09",0],["15",0.0757299640112357],["16",0],["18",0],["19",0],["20",0],["22",0.03281262438987227],["25",0.06833160198649767],["29",0.12682217408024687],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0.0044287959602808576],["39",0],["41",0.024043641935829734],["42",0.18393087086329094],["44",0.2186616104344632],["45",0.0901648065298771],["46",0.04339490999700999]]},{"excluded":"17","it":380,"gap":7.409040048145243e-11,"did":0.45844416258743326,"delta":0.000012949386414218278,"sum":1.0000000000000002,"min":0,"ess":3.513765622271156,"maxSMD":0.23046904422926814,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.2271732037081336],["08",0],["09",0],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.10804074374839656],["25",0],["29",0.3455126520026099],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0],["39",0],["41",0],["42",0],["44",0],["45",0],["46",0.31927340054086023]]},{"excluded":"43","it":2278,"gap":9.565287450996607e-11,"did":0.2846513889428719,"delta":-0.0005208045893598801,"sum":0.9999999999999998,"min":0,"ess":5.9372872471866325,"maxSMD":0.03169099866986018,"weights":[["02",0],["03",0],["05",0],["06",0],["07",0.12421521595950996],["08",0.03908813612108163],["09",0.034568990517718216],["15",0],["16",0],["18",0],["19",0],["20",0],["22",0.04206802588926007],["25",0.0453766764316657],["29",0.277580984645669],["30",0],["31",0],["32",0],["35",0],["36",0],["37",0.0029374493567887747],["39",0],["41",0.05941765931957367],["42",0],["44",0.15455263478395964],["45",0.015952402570635797],["46",0.2042418244041372]]}]}


## H01 E01 因果推論優先・重み付きイベント推移と傾向逸脱感度
{"recorded_jst":"2026-12-19T23:23:41.344+09:00","user_direction":"Causal inference is primary; pause E02 until E01 identification diagnostics exhausted; preserve approved v1.3 and no causal assertion without assumptions.","input_blob":"4f34a76126d33fa64cb9dce28f7b64b469dde5b1","weight_source":"ec91bdb400d8b0bed64ad16317d8ff465631e400","treated":["10","17","43"],"controls":["02","03","05","06","07","08","09","15","16","18","19","20","22","25","29","30","31","32","35","36","37","39","41","42","44","45","46"],"series":[{"week":"2021-03-15","event_week":-8,"t":3.5714285714285716,"c":3.1967669651808515,"gap":0.37466160624772016,"relative_pre_mean":0.3730775527797581},{"week":"2021-03-22","event_week":-7,"t":2.7619047619047623,"c":2.741319674211324,"gap":0.020585087693438364,"relative_pre_mean":0.019001034225476332},{"week":"2021-03-29","event_week":-6,"t":2.7619047619047623,"c":3.0099044661076073,"gap":-0.247999704202845,"relative_pre_mean":-0.24958375767080704},{"week":"2021-04-05","event_week":-5,"t":3.1904761904761902,"c":3.314147827668382,"gap":-0.12367163719219176,"relative_pre_mean":-0.1252556906601538},{"week":"2021-04-12","event_week":-4,"t":3.619047619047619,"c":3.870823122552504,"gap":-0.25177550350488476,"relative_pre_mean":-0.2533595569728468},{"week":"2021-04-19","event_week":-3,"t":3.0476190476190474,"c":3.1454906416968664,"gap":-0.09787159407781898,"relative_pre_mean":-0.09945564754578101},{"week":"2021-04-26","event_week":-2,"t":6.333333333333333,"c":6.309859177769901,"gap":0.023474155563431687,"relative_pre_mean":0.021890102095469655},{"week":"2021-05-03","event_week":-1,"t":11.19047619047619,"c":10.875206173259343,"gap":0.31527001721684655,"relative_pre_mean":0.3136859637488845},{"week":"2021-05-10","event_week":0,"t":5.476190476190477,"c":5.228908167911633,"gap":0.24728230827884445,"relative_pre_mean":0.24569825481088242},{"week":"2021-05-17","event_week":1,"t":6.142857142857142,"c":5.7407099417140595,"gap":0.4021472011430829,"relative_pre_mean":0.40056314767512086},{"week":"2021-05-24","event_week":2,"t":5.333333333333333,"c":4.619652896846777,"gap":0.7136804364865563,"relative_pre_mean":0.7120963830185942},{"week":"2021-05-31","event_week":3,"t":5.523809523809525,"c":5.04233837361263,"gap":0.4814711501968949,"relative_pre_mean":0.47988709672893287}],"pre_mean":0.0015840534679620322,"placebo":-0.008619569337136812,"slope":-0.000940658569092423,"post":0.4595612205583826,"trend_sensitivity":[{"assumed_weekly_differential_trend":0,"lower":0.4595612205583826,"upper":0.4595612205583826},{"assumed_weekly_differential_trend":0.025,"lower":0.3095612205583826,"upper":0.6095612205583827},{"assumed_weekly_differential_trend":0.05,"lower":0.15956122055838257,"upper":0.7595612205583826},{"assumed_weekly_differential_trend":0.075,"lower":0.009561220558382655,"upper":0.9095612205583825},{"assumed_weekly_differential_trend":0.1,"lower":-0.14043877944161748,"upper":1.0595612205583826},{"assumed_weekly_differential_trend":0.15,"lower":-0.4404387794416173,"upper":1.3595612205583825}],"break_even_weekly_trend":0.07659353675973044,"limitations":"Exploratory weighted event profile using same pre-period fitted weights; in-sample prefit not independent validation; no valid CI; linear differential trend sensitivity is illustrative, not confidence bounds; no source promotion. Next independent pre-period holdout and multi-event designs, small-treated inference feasibility."}


## H01 E01 M08 独立再現コード整備
記録日時JST：2026-12-19T23:28:51.924+09:00
最上位計画 main 695c2b3e2b8c0f7c2da19e59ab210090635727ca に従う。scripts/reproduce_h01_e01_weighted_did.py (227c9b45d526138b113b82337e364183d84ecea7) と .github/workflows/reproduce-h01-e01-did.yml (62767d929ab6c5f8d50b10050b64c941a02e8a9b) を保存・全文照合済み。Python 3.11.11 標準ライブラリのみ、乱数なし、入力Git blob検証、重複・非有限値拒否、31条件を均等初期値から再最適化し既存DD値とイベント推移を絶対誤差1e-6で検証する設計。出力JSON/図用CSVのみ、描画なし。Actions push run検索は0件、独立実行未確認。コードの実行成功・数値一致は未確定。次回Actions実行確認、必要なら修正、独立事前期間検証。因果・原典HOLD維持。外部図表ツールは未選定。


## H01 E01 M08 再現実行修正・外部事前期間診断
記録日時JST：2026-12-19T23:30:11.271+09:00
Actions run 50498991032 job 155817918111 は入力blob検査・CSV読込後、PythonにJSON nullを埋め込んだNameErrorで失敗。Noneへ修正し efd0b99ed874911a7ac31d06551c8d3a46244426 保存・読み戻し一致。再実行成功未確認。
重み最適化に使わなかった直前8週（2021-01-18〜03-08）の固定重み診断（探索的、過去の設計選択から独立とは限らない）。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1、重みblob ec91bdb400d8b0bed64ad16317d8ff465631e400。週別群間差 [0.6589221048096636,0.4529286579359262,0.5256698138875278,0.5116293150014704,0.5969820454778967,0.1770049419260351,0.2622868398389011,0.1432025560306518]、平均0.4160782843635091、傾向差-0.06576056925412213/週、後半4週−前半4週=-0.2424183770902758。各週介入群3県と正重み比較県で緊急/重点上限日数正の件数0（候補データ上のみ）。平行トレンドの期間外安定性に懸念、因果HOLD維持。診断の再現コード追加・複数イベント検証が次工程。図表ツール未選定。


## H01 E01 M08 再現差異と複数イベント厳格スクリーニング
記録日時JST：2026-12-19T23:31:29.444+09:00
Actions 50499111894 job 155818305772: 基準DD照合通過、02除外で0.46017109360874214 vs 0.459561220569519、許容1e-6不合格。全標本固定尺度を使う仮説修正と期間外診断の再現検査をコードに追加（cb0e85b192ad7fa8738eb032ce4e4b7e77a04997）、読み戻し一致、成功未確認。許容誤差変更なし。
候補パネル全週を探索：事前8週緊急・重点上限0、事後4週緊急上下限0かつ重点上下限7日、比較群は全12週両政策上限0、住宅指標有限・非空。該当開始週2件：2021-04-05 宮城04（比較34）、2021-04-12 沖縄47（比較32）。各1介入県。5/10既存イベントはこの厳格条件では該当せず。週途中開始等を除く探索的設計であり、全イベントの否定ではない。次に日次開始と週内曝露を扱う設計、反復・波及検証。スクリーニング再現コード未保存。因果HOLD、図表ツール未選定。


## H01 E01 M08 移行週除外・複数イベント探索
記録日時JST：2026-12-19T23:32:43.874+09:00
入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。前8週両政策上限0、開始週重点上下限一致1日以上、以後4週重点7日、緊急上限0、比較群全13週両政策上限0。開始週を転帰差から除外。探索的未調整DD、11イベント全正、介入県数延べ43（反復あり）、推定値[.7081473214285721,.3068783068783074,.67989417989418,1.1071428571428568,.7270408163265305,.9999999999999993,1.1288265306122442,1.790178571428572,.8075674325674325,.4533549783549778,.5340909090909094]、事前プラセボ[1.2578125,.47089947089947115,.01587301587301604,.22222222222222188,.40816326530612246,-.2448979591836734,.3852040816326534,-.8839285714285726,-.38636363636363713,-.31147186147186134,.5227272727272729]。順序2021-04-05,04-12,05-03,05-10,08-02,08-16,08-23,2022-01-03,01-17,01-24,01-31。再現コード追記73edf04a5c1520ceadb10ecb2d71c08c0c00e831、読み戻し一致。旧run50499262974実行中、追加コード独立再現未確認。出力JSONは現workflow artifact対象未追加。重複地域・時点、交絡、平行トレンド、推論未解決。因果HOLD、E02停止、外部図表未選定。


## H01 E01 M08 独立再現PASS・複数イベント調整実装
記録日時JST：2026-12-19T23:33:51.397+09:00
run50499262974 job155818735999 全ステップ成功。31条件・イベント推移・期間外診断の1e-6照合PASS。複数イベント調整コード eb9b6835fdd05b91b828baec970fae48746a216e 保存読み戻し一致。各イベント事前住宅平均・傾き、直前感染log1p、4週平均log1p、log人口の5共変量、全参加地域標本SD（単一介入県にも適用可能な探索的尺度、既存単一イベントの尺度とは異なる）、非負総和1重み、ridge .1、KKT 1e-10。DD・プラセボ・ESS・最大標準化差・重みを出力。workflow 6eb2160c2909c0402c62e8b8038a7e983297842b、追加JSON artifact設定読み戻し確認 true。調整結果未取得、独立実行未確認。因果HOLD、E02停止、外部図表未選定。


## H01 E01 M08 複数イベント調整結果・探索的診断
記録日時JST：2026-12-19T23:35:27.597+09:00
GitHub Actions run50499503796 job155819471611 成功、ログから全11件取得。全KKT<1e-10、正10/11。探索的事後診断基準 maxSMD<=0.1、ESS>=4、abs(placebo)<=0.1（事前登録なし、因果採用基準ではない）。該当2件（2021-05-03,05-10）。残りも結果を保持し符号による選別禁止。調整結果は初回GitHub実行成功であり別実装との一致照合は未実施。次に期間外検証・反復地域と波及、推論、図表ツール選定。因果HOLD、E02停止。
{"diagnostics":[{"week":"2021-04-05","did":1.1394165391465165,"placebo":0.6604746761780597,"ess":1.8663865795432877,"maxSMD":1.6539138513994855,"pass":false},{"week":"2021-04-12","did":-0.5128305419866143,"placebo":0.3393209195937533,"ess":1.3693427142118801,"maxSMD":1.4549640996886501,"pass":false},{"week":"2021-05-03","did":0.31846627357525426,"placebo":-0.03892822217000025,"ess":4.219947423896621,"maxSMD":0.05730360484733421,"pass":true},{"week":"2021-05-10","did":0.5119997308086102,"placebo":-0.00615346479115042,"ess":5.645152378935633,"maxSMD":0.0386077488335618,"pass":true},{"week":"2021-08-02","did":0.9651228241295886,"placebo":-0.02105336776977651,"ess":2.0798647713673417,"maxSMD":0.6648835352362119,"pass":false},{"week":"2021-08-16","did":0.6409851263729629,"placebo":0.23194446068182362,"ess":2.6578487247702816,"maxSMD":0.2583517483490431,"pass":false},{"week":"2021-08-23","did":0.9679518661754928,"placebo":0.11457794165808899,"ess":3.6343132246247807,"maxSMD":0.9211121449786861,"pass":false},{"week":"2022-01-03","did":1.8747203747683663,"placebo":-0.9011972859529508,"ess":1.3489529565409932,"maxSMD":1.0079950098111243,"pass":false},{"week":"2022-01-17","did":0.8425651545108642,"placebo":-0.1752123641974852,"ess":2.569682731831818,"maxSMD":0.7058798377871021,"pass":false},{"week":"2022-01-24","did":0.4450671761031269,"placebo":0.06178013719755937,"ess":2.8945201315139277,"maxSMD":0.6702185935624508,"pass":false},{"week":"2022-01-31","did":0.39409941187560116,"placebo":0.02262908538322872,"ess":2.451959693119055,"maxSMD":0.7027900759050101,"pass":false}],"results":[{"week":"2021-04-05","did":1.1394165391465165,"placebo":0.6604746761780597,"ess":1.8663865795432877,"maxSMD":1.6539138513994855,"kkt":9.85469483794077e-11,"weights":{"10":0,"15":0,"16":0,"17":0,"18":0,"19":0,"20":0,"22":0.14929644160357752,"25":0,"29":0,"30":0,"31":0,"32":0,"33":0,"34":0,"35":0,"36":0,"37":0,"39":0,"41":0,"42":0,"43":0,"44":0,"45":0,"46":0,"02":0,"03":0,"05":0,"06":0.7007215127510193,"07":0,"08":0,"09":0.1499820456454032}},{"week":"2021-04-12","did":-0.5128305419866143,"placebo":0.3393209195937533,"ess":1.3693427142118801,"maxSMD":1.4549640996886501,"kkt":8.881784197001252e-16,"weights":{"15":0,"16":0,"18":0,"19":0,"20":0,"22":0,"25":0,"29":0.8393209195937534,"30":0,"31":0,"32":0,"35":0,"36":0,"37":0,"39":0,"41":0,"42":0,"44":0,"45":0,"46":0,"02":0,"03":0,"05":0,"06":0.16067908040624618,"07":0,"08":0,"09":0}},{"week":"2021-05-03","did":0.31846627357525426,"placebo":-0.03892822217000025,"ess":4.219947423896621,"maxSMD":0.05730360484733421,"kkt":8.192754114011436e-11,"weights":{"15":0,"16":0,"18":0,"19":0,"20":0,"22":0.024110353007834727,"25":0,"29":0.16528189698587015,"30":0,"31":0,"32":0,"35":0,"36":0,"37":0,"39":0,"41":0,"42":0,"44":0.22303887863339655,"45":0,"46":0.057802823104137396,"02":0.005091814060806881,"03":0,"05":0,"06":0,"07":0.1512577463515253,"08":0.36469431861416673,"09":0.008722169242262375}},{"week":"2021-05-10","did":0.5119997308086102,"placebo":-0.00615346479115042,"ess":5.645152378935633,"maxSMD":0.0386077488335618,"kkt":9.808720502491042e-11,"weights":{"15":0,"16":0,"18":0,"19":0,"20":0,"22":0.06907634290323383,"25":0.014899888570551467,"29":0.24517822839647505,"30":0,"31":0,"32":0,"35":0,"36":0,"37":0,"39":0,"41":0.01791974723941817,"42":0.045601659413404994,"44":0.18589762382370395,"45":0,"46":0.2071683577755319,"02":0,"03":0,"05":0,"06":0,"07":0.17497693426516872,"08":0.03928121761251184,"09":0}},{"week":"2021-08-02","did":0.9651228241295886,"placebo":-0.02105336776977651,"ess":2.0798647713673417,"maxSMD":0.6648835352362119,"kkt":8.771428028353512e-11,"weights":{"15":0.6426400630491307,"18":0,"20":0,"29":0.13417616799140944,"30":0,"31":0.22318376895945938,"32":0,"35":0,"36":0,"44":0,"02":0,"03":0,"05":0,"06":0}},{"week":"2021-08-16","did":0.6409851263729629,"placebo":0.23194446068182362,"ess":2.6578487247702816,"maxSMD":0.2583517483490431,"kkt":7.864919826516825e-11,"weights":{"15":0,"18":0,"20":0.04102768348981032,"29":0.3364360049660299,"30":0,"31":0.01484886623145833,"32":0,"35":0.10825592085279627,"36":0,"44":0.49943152445990546,"02":0,"03":0,"05":0,"06":0}},{"week":"2021-08-23","did":0.9679518661754928,"placebo":0.11457794165808899,"ess":3.6343132246247807,"maxSMD":0.9211121449786861,"kkt":6.499245586155666e-11,"weights":{"15":0,"18":0,"20":0.3728894625520986,"29":0,"30":0.18410117690789535,"31":0,"32":0,"35":0,"36":0.17630120426007276,"44":0.2667081562799329,"02":0,"03":0,"05":0,"06":0}},{"week":"2022-01-03","did":1.8747203747683663,"placebo":-0.9011972859529508,"ess":1.3489529565409932,"maxSMD":1.0079950098111243,"kkt":0,"weights":{"16":0,"18":0,"19":0,"25":0.1526416143868052,"29":0.8473583856131945,"31":0,"36":0,"38":0,"39":0,"03":0,"04":0,"05":0}},{"week":"2022-01-17","did":0.8425651545108642,"placebo":-0.1752123641974852,"ess":2.569682731831818,"maxSMD":0.7058798377871021,"kkt":8.103406834436555e-12,"weights":{"16":0,"18":0,"19":0,"25":0.17606309007531817,"29":0.5087126333750824,"31":0,"36":0,"38":0,"03":0,"04":0.31522427654959945,"05":0}},{"week":"2022-01-24","did":0.4450671761031269,"placebo":0.06178013719755937,"ess":2.8945201315139277,"maxSMD":0.6702185935624508,"kkt":5.114864087829574e-11,"weights":{"16":0,"18":0,"19":0,"25":0.05842346431084231,"29":0.48463500835748585,"31":0,"36":0,"38":0.1910659700278339,"03":0,"04":0.2658755573038379,"05":0}},{"week":"2022-01-31","did":0.39409941187560116,"placebo":0.02262908538322872,"ess":2.451959693119055,"maxSMD":0.7027900759050101,"kkt":1.6568413307993524e-11,"weights":{"16":0,"18":0,"19":0.5668601828270462,"25":0,"29":0.08843306559860495,"31":0,"36":0,"38":0.27052363731537576,"03":0,"04":0,"05":0.07418311425897332}}]}


## H01 E01 M08 優先2イベント期間外診断
記録日時JST：2026-12-19T23:36:18.697+09:00
既存調整重み固定、最適化未使用の直前8週（相対-16〜-9）で住宅群間差、傾き、前後半プラセボ、政策曝露を検査。探索的、因果採用不可。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。再現コード未追加、外部図表未選定。
[{"event":"2021-05-03","series":[{"week":"2021-01-11","gap":-0.25563887155349185,"treatedPolicy":1,"controlPolicyWeight":0.008722169242262375},{"week":"2021-01-18","gap":0.09713944795542861,"treatedPolicy":1,"controlPolicyWeight":0.008722169242262375},{"week":"2021-01-25","gap":0.21154948483334302,"treatedPolicy":1,"controlPolicyWeight":0.008722169242262375},{"week":"2021-02-01","gap":0.3209334931437535,"treatedPolicy":1,"controlPolicyWeight":0.008722169242262375},{"week":"2021-02-08","gap":-0.11441374495495005,"treatedPolicy":1,"controlPolicyWeight":0},{"week":"2021-02-15","gap":0.2541961481696591,"treatedPolicy":1,"controlPolicyWeight":0},{"week":"2021-02-22","gap":-0.04580315341844088,"treatedPolicy":1,"controlPolicyWeight":0},{"week":"2021-03-01","gap":0.4013168400799634,"treatedPolicy":0,"controlPolicyWeight":0}],"slope":0.04257821102946528,"placebo":0.030328133874299557},{"event":"2021-05-10","series":[{"week":"2021-01-18","gap":0.6173312920342937,"treatedPolicy":0,"controlPolicyWeight":0},{"week":"2021-01-25","gap":0.41131581337237666,"treatedPolicy":0,"controlPolicyWeight":0},{"week":"2021-02-01","gap":0.4816424991486743,"treatedPolicy":0,"controlPolicyWeight":0},{"week":"2021-02-08","gap":0.4858633895851545,"treatedPolicy":0,"controlPolicyWeight":0},{"week":"2021-02-15","gap":0.5626408076864218,"treatedPolicy":0,"controlPolicyWeight":0},{"week":"2021-02-22","gap":0.17421749817376675,"treatedPolicy":0,"controlPolicyWeight":0},{"week":"2021-03-01","gap":0.2459683672651658,"treatedPolicy":0,"controlPolicyWeight":0},{"week":"2021-03-08","gap":0.13369572570226396,"treatedPolicy":0,"controlPolicyWeight":0}],"slope":-0.06021052118671094,"placebo":-0.21990764882822023}]


## H01 E01 M12 探索的SCM・期間外再現実装
記録日時JST：2026-12-19T23:37:36.528+09:00
優先2イベント期間外プラセボ照合を既存コードに追加。SCM候補は事前16週政策上限0の介入群・比較群に限定、最初8週住宅水準の二乗誤差平均+ridge .1、非負総和1、後半8週未使用検証、開始週除外後4週評価。探索的仕様、事前登録なし、共変量・placebo推論未実装、因果HOLD。コードcommit 8b7bed39f63ca13b46fb7204186091126526001b、workflow 25ea7baa9b37292d9a9d3f06d26ce46e276ff593。実行結果未確認。図表未生成、外部ツール未選定。


## H01 E01 M12 SCM 独立実装・ドナー除外探索
記録日時JST：2026-12-19T23:38:47.201+09:00
ChatGPT JS独立実装、5/10群、既存SCM仕様、全ドナー1県ずつ除外。GitHub run50499891177初回照会実行中。結果は探索的、除外再現コード未保存、因果HOLD。
{"C":["02","03","05","06","07","08","15","16","18","19","20","22","25","29","30","31","32","35","36","37","39","41","42","44","45","46"],"base":{"train":0.06350140910699237,"holdout":0.21550180673065975,"post":0.7306567263901838,"adjusted":0.8903298157369759,"ess":8.428760078571571,"gap":9.346081894512359e-11},"loo":[{"excluded":"02","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"03","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"05","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"06","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"07","train":0.06245271418805961,"holdout":0.2134512204184665,"post":0.7335100393483458,"adjusted":0.8893416165218468,"ess":8.290988555509323,"gap":8.061494527478175e-11},{"excluded":"08","train":0.1379732468485303,"holdout":0.37439211640209025,"post":0.6015882168972437,"adjusted":0.8927670862588653,"ess":4.874863851246965,"gap":8.074872714924908e-11},{"excluded":"15","train":0.06350140917149355,"holdout":0.21550180684763248,"post":0.7306567257241563,"adjusted":0.8903298153409505,"ess":8.428760084391374,"gap":8.991144981318477e-11},{"excluded":"16","train":0.06136082936803432,"holdout":0.2304952238391146,"post":0.7138578932005484,"adjusted":0.8871626433485268,"ess":7.941541150218384,"gap":8.88014731192932e-11},{"excluded":"18","train":0.06328118831513971,"holdout":0.20190521852592844,"post":0.7236288988050397,"adjusted":0.8667684808894973,"ess":8.3456878461014,"gap":9.934343278561464e-11},{"excluded":"19","train":0.06244066112319137,"holdout":0.22211482367598373,"post":0.7194296540752465,"adjusted":0.8863790442862272,"ess":8.326852984714701,"gap":9.176505041952332e-11},{"excluded":"20","train":0.06410015589674845,"holdout":0.21443462156533666,"post":0.6656950175111047,"adjusted":0.8235753176315773,"ess":8.166170856058997,"gap":9.655486132853497e-11},{"excluded":"22","train":0.06350140911160344,"holdout":0.215501806588804,"post":0.7306567260082033,"adjusted":0.8903298153129403,"ess":8.428760078987615,"gap":9.21781748153272e-11},{"excluded":"25","train":0.06550632465243475,"holdout":0.19595284412079414,"post":0.7166961133427157,"adjusted":0.848894917757843,"ess":7.59106079836608,"gap":9.741963138965026e-11},{"excluded":"29","train":0.0726383252856947,"holdout":0.1288684249316185,"post":0.8427555434084417,"adjusted":0.8943956042785697,"ess":7.460214067076497,"gap":9.497406680547549e-11},{"excluded":"30","train":0.06350140911147707,"holdout":0.21550180639782918,"post":0.730656726640637,"adjusted":0.8903298156662172,"ess":8.42876007897616,"gap":9.024085298459106e-11},{"excluded":"31","train":0.06402058911700301,"holdout":0.21703187808083463,"post":0.7213056341442958,"adjusted":0.8850377995440624,"ess":8.432507219359035,"gap":6.609445282745874e-11},{"excluded":"32","train":0.0646838283880544,"holdout":0.21972616518682586,"post":0.720241493336317,"adjusted":0.8861597525451725,"ess":8.497178553496916,"gap":9.632748765309174e-11},{"excluded":"35","train":0.06335894100711154,"holdout":0.2205826587861915,"post":0.7453723232145448,"adjusted":0.9082640613129057,"ess":8.34428169756879,"gap":9.645314061335064e-11},{"excluded":"36","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"37","train":0.0637722675898395,"holdout":0.20454019188548336,"post":0.7740427390429228,"adjusted":0.9189664119944866,"ess":8.249371859156502,"gap":8.010259122670504e-11},{"excluded":"39","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"41","train":0.0744205353894034,"holdout":0.24640030702259827,"post":0.7456353796308606,"adjusted":0.9188478010353878,"ess":8.001175921122929,"gap":9.65487863269221e-11},{"excluded":"42","train":0.06798928488482232,"holdout":0.2337539933898887,"post":0.7700975622098198,"adjusted":0.9564412526769145,"ess":7.653860124549485,"gap":9.362740097107469e-11},{"excluded":"44","train":0.06350140906761965,"holdout":0.21550180675396813,"post":0.7306567257962178,"adjusted":0.8903298151263881,"ess":8.428760075018998,"gap":9.113159879503563e-11},{"excluded":"45","train":0.06095354654101113,"holdout":0.2117118155590565,"post":0.7485171558370334,"adjusted":0.9048307440232636,"ess":8.105209990475071,"gap":9.549968454924951e-11},{"excluded":"46","train":0.06350140911592486,"holdout":0.2155018066632929,"post":0.7306567265225437,"adjusted":0.8903298157914186,"ess":8.42876007937755,"gap":8.971180742722851e-11}]}


## H01 E01 M12 SCM 基準独立照合PASS
記録日時JST：2026-12-19T23:39:20.207+09:00
run50499891177 job155820671084 全ステップ成功。Python基準SCM train .06350140910724844、holdout .21550180668814584、post .7306567261447761、補正 .8903298154285073、ESS 8.428760078594667。JS基準との最大絶対差（上記5指標）3.084686e-10以下（丸め）、1e-6 PASS。期間外プラセボ2件もassert成功。除外26件はJSのみ、コード保存・独立照合未完。地域プラセボ・波及・共変量未検証、因果HOLD、E02停止、外部図表未選定。


## H01 E01 M12 ドナー除外再現・同規模プラセボ実装
記録日時JST：2026-12-19T23:40:21.122+09:00
既存SCM除外26条件の5指標を1e-6で照合するコード追加。非介入26県から3県を選ぶ全2600組の擬似介入群、残り23県をドナー、同じ期間・目的関数で推定。観測的ドナー限定プラセボであり交換可能性なし、p値・信頼区間ではない。全結果保存、絶対値・正方向超過数を出力。コード 8b3aa91459d0a4f996aef02886966e9bd03ffb31、workflow 75449e6e686496eba96d889ccb46e7e0ef4c7617、コード読み戻し一致。実行未確認。波及・共変量未検証、因果HOLD、E02停止、図表未選定。


## H01 E01 M12 適合度別プラセボ・隣接県除外実装
記録日時JST：2026-12-19T23:42:12.319+09:00
プラセボ学習・検証RMSEとも基準の1,2,3,5倍以内の部分集合を全報告する探索的感度分析を追加。群馬・石川・熊本の陸上隣接県コード07,09,11,15,20,16,18,21,40,44,45,46を候補から除外する地理的感度分析も追加（地理リストは独立原典照合未実施、実際の波及測定ではない）。コード e09a2026280d8dfb54d2051ffa3628c5ced3753a 読み戻し一致、workflow b9d805c0ff19d73b030e89b066f0f58b7b52c0af。旧run50500158094実行中、数値未取得。因果HOLD、E02停止、外部図表未選定。


## H01 E01 M12 全プラセボ・除外再現・地理感度結果
記録日時JST：2026-12-19T23:45:11.359+09:00
run50500158094 job155821503872、run50500328741 job155822029032 とも全ステップ成功、除外26×5=130指標assert PASS、2600組集計2回一致。絶対超過49/2600、正方向42/2600。適合度倍率1,2,3,5の(n,絶対超過,正方向超過)=(235,8,8),(1622,23,20),(2372,42,35),(2574,48,41)。地理除外8県07,15,16,18,20,44,45,46、残18県（前回報告16県を訂正）、train .055966200022169114、holdout .20035344274381403、post .6618073075198887、adjusted .7964630014372582、ESS 6.9513588433391、KKT 9.370983503065311e-11。プラセボ割合はp値でない。地理原典未照合、感染共変量未調整、因果HOLD。E02停止、図表未選定。


## H01 E01 M12 感染・人口共変量感度実装、外部図表候補確認
記録日時JST：2026-12-19T23:46:29.773+09:00
学習8週のみのlog1p週次陽性報告率平均とlog人口を参加地域SDで標準化、住宅誤差平均+lambda×共変量誤差平均+ridge .1、lambda 0,.1,1,10全報告。検証8週は最適化不使用。lambda0基準照合1e-6。探索的、感染実数ではなく報告率。コード 4b8accecf8144a95ec40833863798afb3569dbaa 読み戻し true、workflow 2cd408c327aac0d6f915a84f23a0fbc6977eb1a1、実行未確認。図表候補Posit Cloud無料枠25時間/月、1GB、1CPU、最大1時間/実行、ブラウザRStudio https://posit.cloud/plans/free https://posit.cloud/ ; ggplot2 PDF SVG TIFF PNG 対応、寸法dpi指定 https://ggplot2.tidyverse.org/reference/ggsave.html 。公式資料確認、iPad実地・接続未確認、ユーザー承認待ち、図表生成なし。因果HOLD、E02停止。


## 外部図表環境承認・共変量SCM実行確認
記録日時JST：2026-12-19T23:48:37.636+09:00
ユーザー明示承認によりPosit Cloud＋ggplot2正式採用。main最上位計画commit ae9823b403d240476e0861e8812e44ca6c029ab0 読み戻しPASS。実接続・iPad・出力品質未検証。run50500763470 状態 in_progress。数値未取得。 因果HOLD、E02停止。


## H01 E01 M12 共変量調整SCM結果
記録日時JST：2026-12-19T23:49:22.903+09:00
run50500763470 job155823363447 conclusion success。全4条件を報告。探索的、学習期のみの報告率・人口調整、未測定交絡残存、因果HOLD。E02停止。
[{"lam":0,"train":0.06350140908275959,"holdout":0.21550180664538016,"adjusted":0.890329815469679,"post":0.7306567262519459,"balance":[-0.2023237911331519,-0.15505570190779033],"ess":8.428760076385101,"kkt":8.403160459136139e-11,"weights":{"15":0,"16":0.04846562771242626,"18":0.02599123670589824,"19":0.008930401302301123,"20":0.06188472649798565,"22":0,"25":0.10906405806720619,"29":0.13486542403862242,"30":0,"31":0.021082946279761972,"32":0.019493978444644813,"35":0.029400976752143974,"36":0,"37":0.04686301383928187,"39":0,"41":0.11659278867879055,"42":0.10803950634680926,"44":0,"45":0.021601063346173118,"46":0,"02":0,"03":0,"05":0,"06":0,"07":0.02060978694180514,"08":0.2271144650461496}},{"lam":0.1,"train":0.06530318575324147,"holdout":0.2014032377159854,"adjusted":0.8785091372274342,"post":0.7274011063439736,"balance":[-0.05337702082418836,-0.04655504486942789],"ess":8.192300913669838,"kkt":7.041496552506743e-11,"weights":{"15":0.024981149417260665,"16":0.04073153306879904,"18":0.007666950409484692,"19":0,"20":0.06738889340317211,"22":0,"25":0.12020596413817002,"29":0.13738303322190173,"30":0,"31":0,"32":0.00977332853033964,"35":0.05861964650090331,"36":0,"37":0.02088169598678845,"39":0,"41":0.12163835266372813,"42":0.10965129971000345,"44":0.013388013325109539,"45":0.006936593719679686,"46":0,"02":0,"03":0,"05":0,"06":0,"07":0.03859329734204039,"08":0.22216024856261918}},{"lam":1,"train":0.06667801075107967,"holdout":0.19520071827100166,"adjusted":0.8787173338897123,"post":0.7331517796239932,"balance":[-0.007498338317356056,-0.007030341660669658],"ess":7.969904491048891,"kkt":9.789556318362536e-11,"weights":{"15":0.0362804167337004,"16":0.03390894800198867,"18":0,"19":0,"20":0.06694245077075088,"22":0,"25":0.12558197559344217,"29":0.13923554161502702,"30":0,"31":0,"32":0.0026778268618334244,"35":0.06994986007171358,"36":0,"37":0.006931359753128104,"39":0,"41":0.12489962175592872,"42":0.10969599987366728,"44":0.017994846599688554,"45":0.0015134103386345557,"46":0,"02":0,"03":0,"05":0,"06":0,"07":0.044133088130816144,"08":0.22025465389968035}},{"lam":10,"train":0.06692412843621333,"holdout":0.1949661862353767,"adjusted":0.8799050691411501,"post":0.734318166914387,"balance":[-0.0007866528565610728,-0.0007443321984111085],"ess":7.929350864315871,"kkt":9.838644135506946e-11,"weights":{"15":0.037868559771440054,"16":0.03241949430185192,"18":0,"19":0,"20":0.06687963481146944,"22":0,"25":0.12641315780732093,"29":0.1396413181347007,"30":0,"31":0,"32":0.0012367273758025342,"35":0.07175656680766562,"36":0,"37":0.004446892958022545,"39":0,"41":0.12533664369185515,"42":0.10957441540346585,"44":0.01868901444487919,"45":0.0006756360251657274,"46":0,"02":0,"03":0,"05":0,"06":0,"07":0.04503519874607722,"08":0.22002673972028397}}]


## H01 E01 M10 比較対照付き中断時系列探索実装
記録日時JST：2026-12-19T23:50:00.200+09:00
既存学習期固定SCM重み4条件×事前8/16週、事後4週、開始週除外、群間差を切片・時間・介入・介入後傾きでOLS。水準・傾き変化・事後平均対比・残差RMSE・隣接週残差積を出力。事後4週のみで推論不十分、CIなし、16週は重み学習期間含む、同時介入未調整、探索的。コード c91c643e9068918796bba281644eeb8b7a00fae2 読み戻し true。実行未確認、artifact設定未追加。因果HOLD。


## 論文可読性規程・M10実行確認
記録日時JST：2026-12-19T23:53:25.807+09:00
高校生向け可読性を最上位計画に明記、main commit 9fdb2c4a21d61ba43366c6e506cb7c70505299f2、読み戻しPASS。M10結果 [{"lam":0,"pre":8,"post":4,"level":1.1937752423883952,"slope_change":-0.03436514345865559,"mean_post_contrast":1.1078623837417563,"pre_slope":-0.031076081181725272,"rmse":0.11388095616032891,"lag1_crossproduct":-0.010280557960435541,"n":12},{"lam":0,"pre":16,"post":4,"level":1.1443691764501078,"slope_change":-0.04466364823966149,"mean_post_contrast":1.032710055850954,"pre_slope":-0.02077757640071939,"rmse":0.09979820476316131,"lag1_crossproduct":0.00942037526119055,"n":20},{"lam":0.1,"pre":8,"post":4,"level":1.1339117311956635,"slope_change":-0.04045472655463199,"mean_post_contrast":1.0327749148090835,"pre_slope":-0.022037968225949812,"rmse":0.11280917815903153,"lag1_crossproduct":-0.013266996496246476,"n":12},{"lam":0.1,"pre":16,"post":4,"level":1.1130990205595572,"slope_change":-0.043984291106187956,"mean_post_contrast":1.0031382927940873,"pre_slope":-0.018508403674393846,"rmse":0.09750531425826232,"lag1_crossproduct":-0.0016528342735621007,"n":20},{"lam":1,"pre":8,"post":4,"level":1.1145964989004074,"slope_change":-0.046032883447283186,"mean_post_contrast":0.9995142902821994,"pre_slope":-0.017256708056069516,"rmse":0.11395987666334324,"lag1_crossproduct":-0.01363228053612313,"n":12},{"lam":1,"pre":16,"post":4,"level":1.1088524287917274,"slope_change":-0.0460177205734456,"mean_post_contrast":0.9938081273581134,"pre_slope":-0.017271870929906973,"rmse":0.09800651013781428,"lag1_crossproduct":-0.0046946162805528244,"n":20},{"lam":10,"pre":8,"post":4,"level":1.1133760878210242,"slope_change":-0.046330539559711593,"mean_post_contrast":0.9975497389217451,"pre_slope":-0.01680638139722785,"rmse":0.11408549704793979,"lag1_crossproduct":-0.014152011814971693,"n":12},{"lam":10,"pre":16,"post":4,"level":1.1092452398204387,"slope_change":-0.04593859338833275,"mean_post_contrast":0.9943987563496068,"pre_slope":-0.017198327568606873,"rmse":0.09809471832300218,"lag1_crossproduct":-0.005489745057963466,"n":20}]。探索的、事後4週、正式因果推論保留。E02停止。


## H01 E01 M11 比較設計適格性実装
記録日時JST：2026-12-19T23:56:06.656+09:00
方法論v1.3 M11比較設計補助に従い3介入県26比較県、事前人口・直前4週陽性報告率・事前8週住宅平均を標準化、ridge logistic（切片除外penalty1）、logit共同支持、最近傍復元あり、caliper .1,.2,.5 SD全報告。全3県・異なる3比較県・全標準化差絶対値<=.1を探索的設計基準とし、満たしても因果採用不可（少数介入、未測定交絡）。コード 9d8c67d94bb756d7da130f81f03de738a0f30746 読み戻し true、workflow c055e69e9d74d51e60f40cf4884f24a9d024ffb8。ITS成果物設定追加。数値未確認。E02停止。


## H01 E01 M11 数値結果・因果手法総合暫定評価
記録日時JST：2026-12-20T00:00:31.789+09:00
{"scores":{"10":-1.3900207798957547,"15":-1.9431498437279962,"16":-2.861165384280561,"17":-2.042308465971635,"18":-3.0933021160204213,"19":-3.1363856951997895,"20":-1.8400073573846656,"22":-1.7408513921484217,"25":-1.532918075095258,"29":-0.7918477088586526,"30":-2.036287813457945,"31":-4.231300412361088,"32":-4.391199937199986,"35":-2.350057361626701,"36":-2.0702613904624783,"37":-2.422354773975471,"39":-3.7395733738665964,"41":-2.3491753795176256,"42":-2.09505791827516,"43":-1.73000629012777,"44":-2.072247773568274,"45":-2.629626925985218,"46":-2.519465327131377,"02":-2.4064406009213424,"03":-3.031950417897293,"05":-3.3055431959701225,"06":-2.733081073000041,"07":-1.7292537880916898,"08":-1.2466500929597715},"support":[-4.391199937199986,-0.7918477088586526],"results":[{"caliper":0.1,"pairs":[["17","30"],["43","07"]],"balance":[0.18035759128875922,-0.14488220974541102,-0.22565983305527298],"matched":2,"unique_controls":2,"did":1.7500000000000004,"design_pass":false},{"caliper":0.2,"pairs":[["10","25"],["17","30"],["43","07"]],"balance":[0.3530880385510999,-0.20804240871617347,-0.26326980523115157],"matched":3,"unique_controls":3,"did":1.2976190476190477,"design_pass":false},{"caliper":0.5,"pairs":[["10","25"],["17","30"],["43","07"]],"balance":[0.3530880385510999,-0.20804240871617347,-0.26326980523115157],"matched":3,"unique_controls":3,"did":1.2976190476190477,"design_pass":false}]}
M11設計基準通過 0/3。M08期間外傾向不一致、M09時間変動交絡残存、M10事後4週・推論未確立、M12感度方向安定だが交換可能性未確立。全5手法の計算と因果採用を区別。主本文は地域・週固定効果による関連とSCM事例を平易に説明、因果効果断定不可。M11不適格なら補足のみ。公式原典照合・BH・管理正本整合・独立照合残存。E02停止。


## H01 E01 M10 独立数値照合
記録日時JST：2026-12-20T00:06:32.418+09:00
同一入力Blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1、保存済みSCM重みを固定、JSで介入前後別々の中心化単回帰を計算しPython 4係数同時OLSと照合。8条件×3指標、許容1e-6、最大差 3.1086244689504383e-15。重み自体の独立照合ではない。因果HOLD、E02停止。
[{"lam":0,"pre":8,"level":1.193775242388392,"slope":-0.0343651434586554,"contrast":1.1078623837417536,"maxdiff":3.1086244689504383e-15},{"lam":0,"pre":16,"level":1.144369176450107,"slope":-0.044663648239660826,"contrast":1.0327100558509548,"maxdiff":8.881784197001252e-16},{"lam":0.1,"pre":8,"level":1.1339117311956608,"slope":-0.040454726554631615,"contrast":1.0327749148090817,"maxdiff":2.6645352591003757e-15},{"lam":0.1,"pre":16,"level":1.1130990205595568,"slope":-0.0439842911061873,"contrast":1.0031382927940886,"maxdiff":1.3322676295501878e-15},{"lam":1,"pre":8,"level":1.1145964989004058,"slope":-0.046032883447283006,"contrast":0.9995142902821983,"maxdiff":1.5543122344752192e-15},{"lam":1,"pre":16,"level":1.1088524287917285,"slope":-0.04601772057344522,"contrast":0.9938081273581154,"maxdiff":1.9984014443252818e-15},{"lam":10,"pre":8,"level":1.113376087821023,"slope":-0.046330539559710976,"contrast":0.9975497389217456,"maxdiff":1.1102230246251565e-15},{"lam":10,"pre":16,"level":1.1092452398204375,"slope":-0.04593859338833191,"contrast":0.9943987563496077,"maxdiff":1.1102230246251565e-15}]


## H01 E01 M12 共変量SCM独立数値照合
記録日時JST：2026-12-20T00:07:41.852+09:00
入力Blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。JS独立実装、Pythonと同一目的関数・座標降下、4条件×5指標＋26重み、許容1e-6。最大差 5.434293903761045e-9。[{"lam":0,"train":0.0635014091207762,"holdout":0.21550180663510918,"post":0.7306567262668879,"adjusted":0.8903298155333259,"ess":8.428760079815229,"gap":9.555375934944266e-11,"maxdiff":3.4301272933134896e-9},{"lam":0.1,"train":0.06530318572307715,"holdout":0.2014032376741789,"post":0.7274011064834525,"adjusted":0.8785091372782723,"ess":8.192300910864255,"gap":9.977510484482366e-11,"maxdiff":2.8055833212192738e-9},{"lam":1,"train":0.06667801081347922,"holdout":0.19520071832870428,"post":0.7331517785398995,"adjusted":0.8787173329590665,"ess":7.969904496483185,"gap":9.457189892314588e-11,"maxdiff":5.434293903761045e-9},{"lam":10,"train":0.06692412843199089,"holdout":0.19496618622215298,"post":0.7343181669281644,"adjusted":0.8799050691334543,"ess":7.929350863958189,"gap":9.855644078626824e-11,"maxdiff":3.5768188411111623e-10}]
M11独立照合は残存。因果HOLD、E02停止。


## H01 E01 M11 不採用確定・仮説適合性優先規程
記録日時JST：2026-12-20T00:10:01.172+09:00
ユーザー指示：不適格手法は論文本文・補足資料とも不掲載。M11 E01 0/3設計適格につき不採用確定、追加独立照合を残存作業から除外。内部監査記録は保持。適格手法の不都合な結果の恣意的除外は禁止。最上位計画 5579ecb0a25af4d72c42031fa2def431164de5c3 読み戻し true。次は採用候補の妥当性・原典・正式採否判定。E02停止。


## H01 E01 採用候補の設計適格性判定
記録日時JST：2026-12-20T00:11:36.250+09:00
正式方法論v1.3・RESEARCH_INDEX・仮説正本・最新ユーザー規程参照。M08は期間外事前傾向不一致により正式因果推定不採用、M10は事後4週かつ季節性・自己相関・同時介入の検証不足により正式推定不採用。M11既決不採用、M02基準期間不足不採用。M09は地域週固定効果による調整後関連の主候補、時間変動交絡残存につき因果効果としない。M12は事前適合・期間外検証・ドナー感度のある事例比較候補、因果採用は保留（交換可能性・原典・波及未確定）。M01記述候補。M03–07は適格性と主問いへの追加価値を確認するまで掲載未決、M06正式定義は偏相関（過去回答の単回帰表記を訂正）。不適格手法の数値は内部のみ保持。BHはH01適格主検定群確定後、E01だけで完結させない。原典未確認のまま正式採用しない。E02停止。新規台帳なし。


## E01 原典監査履歴の矛盾訂正
記録日時JST：2026-12-20T00:11:59.080+09:00
既存監査 DOT-AUD-20261219-337 を取得（blob 03b57a153b7f3dda06479181222fae4a3a381d0c）。12/19 01:30追補の公式Google ZIP日本3年分とミラー全バイト一致・県週35532セル一致の記録を優先し、その後の「公式Google未照合」記述はこの範囲で訂正。今回公式ZIPを再取得したわけではない。政策指定網羅性・非指定0の確認、代理指標の意味、採用許可は別の未解決事項。E01正式採用保留。


## E01 政策原典網羅性・2022年内閣府図表照合
記録日時JST：2026-12-20T00:13:09.237+09:00
内閣府 地域の経済2022 付図2-1④ https://www5.cao.go.jp/j-j/cr/cr22/pdf/chr22_4-1.pdf#page=5 の検索抽出表を独立比較候補として47県の期間を転記。画像未確認、法定公示そのものではない。2022-01-03～03-28の611県週、重点措置0期待332、緊急0期待全件、上下限照合差0。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。期間辞書 {"10":["01-21","03-21"],"11":["01-21","03-21"],"12":["01-21","03-21"],"13":["01-21","03-21"],"14":["01-21","03-21"],"15":["01-21","03-06"],"17":["01-27","03-21"],"20":["01-27","03-06"],"21":["01-21","03-21"],"22":["01-27","03-21"],"23":["01-21","03-21"],"24":["01-21","03-06"],"26":["01-27","03-21"],"27":["01-27","03-21"],"28":["01-27","03-21"],"30":["02-05","03-06"],"32":["01-27","02-20"],"33":["01-27","03-06"],"34":["01-09","03-06"],"35":["01-09","02-20"],"37":["01-21","03-21"],"39":["02-12","03-06"],"40":["01-27","03-06"],"41":["01-27","03-06"],"42":["01-21","03-06"],"43":["01-21","03-21"],"44":["01-27","02-20"],"45":["01-21","03-06"],"46":["01-27","03-06"],"47":["01-09","02-20"],"01":["01-27","03-21"],"02":["01-27","03-21"],"06":["01-27","02-20"],"07":["01-27","03-06"],"08":["01-27","03-21"],"09":["01-27","03-21"]}。差異 []。2020・2021および2022残期間未監査、正式採用HOLD。2021年比較候補同PDF pp2–4、2020法務省白書 https://hakusyo1.moj.go.jp/jp/69/nfm/n69_2_7_2_0_3.html 。


## E01 最上位照合基準確認・2021年初期政策照合
記録日時JST：2026-12-20T00:15:31.266+09:00
最上位計画blob 8fb535b7ba06b37249c64487bf8b68ee151ab16e のPASS/HOLD/BLOCK、取得・原典品質・採用・許可の独立、不要な監査反復禁止を適用。内閣府 https://www5.cao.go.jp/j-j/cr/cr22/pdf/chr22_4-1.pdf#page=2 のPDF抽出表①に基づき2021-01-04～03-28の564県週を独立再計算、差0。辞書 {"11":[["01-08","03-21"]],"12":[["01-08","03-21"]],"13":[["01-08","03-21"]],"14":[["01-08","03-21"]],"21":[["01-14","02-28"]],"23":[["01-14","02-28"]],"26":[["01-14","02-28"]],"27":[["01-14","02-28"]],"28":[["01-14","02-28"]],"40":[["01-14","02-28"]],"09":[["01-14","02-07"]]}、差 []。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。画像・法定公示未確認、図表②③は色による政策分類確認が必要で未実施。正式採用HOLD。既存監査の再利用優先。


## E01 2021年中期政策図表画像照合
記録日時JST：2026-12-20T00:17:48.199+09:00
最上位計画第10章・11.3節に従い内閣府PDF https://www5.cao.go.jp/j-j/cr/cr22/pdf/chr22_4-1.pdf の印刷104・105頁画像とテキストを確認、赤=宣言、黄=重点、自治体独自除外。全47県×24週、2021-04-05～09-26、入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1、比較 1175県週、差 7。辞書 {"e":{"10":[["08-20","09-30"]],"11":[["08-02","09-30"]],"12":[["08-02","09-30"]],"13":[["04-25","06-20"],["07-12","09-30"]],"14":[["08-02","09-30"]],"21":[["08-27","09-30"]],"22":[["08-20","09-30"]],"23":[["05-12","06-20"],["08-27","09-30"]],"24":[["08-27","09-30"]],"25":[["08-27","09-30"]],"26":[["04-25","06-20"],["08-20","09-30"]],"27":[["04-25","06-20"],["08-02","09-30"]],"28":[["04-25","06-20"],["08-20","09-30"]],"33":[["05-16","06-20"],["08-27","09-12"]],"34":[["05-16","06-20"],["08-27","09-30"]],"40":[["05-12","06-20"],["08-20","09-30"]],"47":[["05-23","09-30"]],"01":[["05-16","06-20"],["08-27","09-30"]],"04":[["08-27","09-12"]],"08":[["08-20","09-30"]],"09":[["08-20","09-30"]]},"q":{"10":[["05-16","06-13"],["08-08","08-19"]],"11":[["04-20","08-01"]],"12":[["04-20","08-01"]],"13":[["04-12","04-24"],["06-21","07-11"]],"14":[["04-20","08-01"]],"16":[["08-20","09-12"]],"17":[["05-16","06-13"],["08-02","09-30"]],"19":[["08-20","09-12"]],"21":[["08-20","08-26"]],"22":[["08-08","08-19"]],"23":[["04-20","05-11"],["06-21","07-11"],["08-08","08-26"]],"24":[["05-09","05-15"],["05-16","06-20"],["08-20","08-26"]],"25":[["08-08","08-26"]],"26":[["04-12","04-24"],["06-21","07-11"],["08-02","08-19"]],"27":[["04-05","04-24"],["06-21","08-01"]],"28":[["04-05","04-24"],["06-21","07-11"],["08-02","08-19"]],"33":[["08-20","08-26"],["09-13","09-30"]],"34":[["08-20","08-26"]],"37":[["08-20","09-30"]],"38":[["04-25","05-22"],["08-20","09-12"]],"39":[["08-27","09-12"]],"40":[["06-21","07-11"],["08-02","08-19"]],"41":[["08-27","09-12"]],"42":[["08-27","09-12"]],"43":[["05-16","06-13"],["08-08","09-30"]],"45":[["08-27","09-30"]],"46":[["08-20","09-30"]],"47":[["04-12","05-22"]],"01":[["05-09","05-15"],["06-21","07-11"],["08-02","08-26"]],"04":[["04-05","05-11"],["08-20","08-26"],["09-13","09-30"]],"07":[["08-08","09-30"]],"08":[["08-08","08-19"]],"09":[["08-08","08-19"]]}}、差 [["2021-05-03","21",0,0,"0","0","1","1"],["2021-05-10","21",0,0,"0","0","7","7"],["2021-05-17","21",0,0,"0","0","7","7"],["2021-05-24","21",0,0,"0","0","7","7"],["2021-05-31","21",0,0,"0","0","7","7"],["2021-06-07","21",0,0,"0","0","7","7"],["2021-06-14","21",0,0,"0","0","7","7"]]。公表資料自体は報道発表等による二次整理、法定公示の網羅性未確定。最上位計画本文に標本照合数値基準は発見できず、既存QA規程探索継続。正式採用HOLD、Notion未更新。


## E01 岐阜県7県週差異解消
記録日時JST：2026-12-20T00:18:49.008+09:00
内閣官房公示案 https://www.cas.go.jp/jp/seisaku/ful/taisakusuisin/taisyo/dai8/gijishidai.pdf#page=3 および公示経緯 https://www.cas.go.jp/jp/seisaku/ful/taisakusuisin/taisyo/dai15/gijishidai.pdf#page=21 を確認。岐阜5/9–6/20。前回比較辞書の転記漏れを訂正、既存CSV変更なし。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1、再計算 [["2021-05-03",1,1,1,true],["2021-05-10",7,7,7,true],["2021-05-17",7,7,7,true],["2021-05-24",7,7,7,true],["2021-05-31",7,7,7,true],["2021-06-07",7,7,7,true],["2021-06-14",7,7,7,true]]。累計比較2350県週一致（既存比較辞書の他箇所の独立原典確認は別）。公示案と公布原本は区別。前回記録の24週は25週に訂正。正式採用HOLD、Notion未更新。


## E01 2020年解除日境界の独立監査
記録日時JST：2026-12-20T00:19:54.101+09:00
内閣官房政府報告 https://www.cas.go.jp/jp/seisakukaigi/novel_coronavirus/th_siryou/houkoku_r020604.pdf#page=3 と基本的対処方針 https://www.cas.go.jp/jp/seisaku/ful/bunkakai/corona1.pdf#page=81 の区域変更5/14、5/21、全解除5/25を確認。47県×3週、解除日を含む/含まない両規則を比較し、日内発効時刻未確定のためどちらかを恣意的に採用しない。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。結果 [{"inclusive":false,"n":141,"bad":[["2020-05-11","02",3,"3","4","0","0"],["2020-05-11","03",3,"3","4","0","0"],["2020-05-11","04",3,"3","4","0","0"],["2020-05-11","05",3,"3","4","0","0"],["2020-05-11","06",3,"3","4","0","0"],["2020-05-11","07",3,"3","4","0","0"],["2020-05-11","08",3,"3","4","0","0"],["2020-05-11","09",3,"3","4","0","0"],["2020-05-11","10",3,"3","4","0","0"],["2020-05-11","15",3,"3","4","0","0"],["2020-05-11","16",3,"3","4","0","0"],["2020-05-11","17",3,"3","4","0","0"],["2020-05-11","18",3,"3","4","0","0"],["2020-05-11","19",3,"3","4","0","0"],["2020-05-11","20",3,"3","4","0","0"],["2020-05-11","21",3,"3","4","0","0"],["2020-05-11","22",3,"3","4","0","0"],["2020-05-11","23",3,"3","4","0","0"],["2020-05-11","24",3,"3","4","0","0"],["2020-05-11","25",3,"3","4","0","0"],["2020-05-11","29",3,"3","4","0","0"],["2020-05-11","30",3,"3","4","0","0"],["2020-05-11","31",3,"3","4","0","0"],["2020-05-11","32",3,"3","4","0","0"],["2020-05-11","33",3,"3","4","0","0"],["2020-05-11","34",3,"3","4","0","0"],["2020-05-11","35",3,"3","4","0","0"],["2020-05-11","36",3,"3","4","0","0"],["2020-05-11","37",3,"3","4","0","0"],["2020-05-11","38",3,"3","4","0","0"],["2020-05-11","39",3,"3","4","0","0"],["2020-05-11","40",3,"3","4","0","0"],["2020-05-11","41",3,"3","4","0","0"],["2020-05-11","42",3,"3","4","0","0"],["2020-05-11","43",3,"3","4","0","0"],["2020-05-11","44",3,"3","4","0","0"],["2020-05-11","45",3,"3","4","0","0"],["2020-05-11","46",3,"3","4","0","0"],["2020-05-11","47",3,"3","4","0","0"],["2020-05-18","26",3,"3","4","0","0"],["2020-05-18","27",3,"3","4","0","0"],["2020-05-18","28",3,"3","4","0","0"],["2020-05-25","01",0,"0","1","0","0"],["2020-05-25","11",0,"0","1","0","0"],["2020-05-25","12",0,"0","1","0","0"],["2020-05-25","13",0,"0","1","0","0"],["2020-05-25","14",0,"0","1","0","0"]]},{"inclusive":true,"n":141,"bad":[["2020-05-11","02",4,"3","4","0","0"],["2020-05-11","03",4,"3","4","0","0"],["2020-05-11","04",4,"3","4","0","0"],["2020-05-11","05",4,"3","4","0","0"],["2020-05-11","06",4,"3","4","0","0"],["2020-05-11","07",4,"3","4","0","0"],["2020-05-11","08",4,"3","4","0","0"],["2020-05-11","09",4,"3","4","0","0"],["2020-05-11","10",4,"3","4","0","0"],["2020-05-11","15",4,"3","4","0","0"],["2020-05-11","16",4,"3","4","0","0"],["2020-05-11","17",4,"3","4","0","0"],["2020-05-11","18",4,"3","4","0","0"],["2020-05-11","19",4,"3","4","0","0"],["2020-05-11","20",4,"3","4","0","0"],["2020-05-11","21",4,"3","4","0","0"],["2020-05-11","22",4,"3","4","0","0"],["2020-05-11","23",4,"3","4","0","0"],["2020-05-11","24",4,"3","4","0","0"],["2020-05-11","25",4,"3","4","0","0"],["2020-05-11","29",4,"3","4","0","0"],["2020-05-11","30",4,"3","4","0","0"],["2020-05-11","31",4,"3","4","0","0"],["2020-05-11","32",4,"3","4","0","0"],["2020-05-11","33",4,"3","4","0","0"],["2020-05-11","34",4,"3","4","0","0"],["2020-05-11","35",4,"3","4","0","0"],["2020-05-11","36",4,"3","4","0","0"],["2020-05-11","37",4,"3","4","0","0"],["2020-05-11","38",4,"3","4","0","0"],["2020-05-11","39",4,"3","4","0","0"],["2020-05-11","40",4,"3","4","0","0"],["2020-05-11","41",4,"3","4","0","0"],["2020-05-11","42",4,"3","4","0","0"],["2020-05-11","43",4,"3","4","0","0"],["2020-05-11","44",4,"3","4","0","0"],["2020-05-11","45",4,"3","4","0","0"],["2020-05-11","46",4,"3","4","0","0"],["2020-05-11","47",4,"3","4","0","0"],["2020-05-18","26",4,"3","4","0","0"],["2020-05-18","27",4,"3","4","0","0"],["2020-05-18","28",4,"3","4","0","0"],["2020-05-25","01",1,"0","1","0","0"],["2020-05-25","11",1,"0","1","0","0"],["2020-05-25","12",1,"0","1","0","0"],["2020-05-25","13",1,"0","1","0","0"],["2020-05-25","14",1,"0","1","0","0"]]}]。後続非指定期間の網羅性は未確定。正式採用HOLD、Notion未更新。


## E01 2020年上下限同時照合
記録日時JST：2026-12-20T00:20:12.469+09:00
直前の政府報告に基づき解除日除外を下限、包含を上限として同時照合。141県週、境界幅1日 47、差 0、[]。既存上下限は日内曝露不確実性を保持。累積比較2491県週、上下限一致2491（単一確定値と混同しない）。正式採用HOLD、Notion未更新。


## E01 全国非指定期間一括照合
記録日時JST：2026-12-20T00:21:04.419+09:00
政府の全期間概要 https://www.cas.go.jp/jp/seisaku/ful/taisakusuisin/dai1_2023/gijisidai_6.pdf#page=1 の政策帯と既存解除履歴に基づく完全週のゼロ検査。概要図は法定公示全件の代替ではない。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。結果 [{"s":"2020-06-01","t":"2020-12-28","n":1457,"bad":[]},{"s":"2021-10-04","t":"2021-12-27","n":611,"bad":[]},{"s":"2022-04-04","t":"2022-09-19","n":1175,"bad":[]}]。未照合週 ["2021-03-29","2021-09-27"]、94県週。ゼロは国の二制度のみ、自治体独自対策なしを意味しない。正式採用HOLD、Notion未更新。


## E01 政策全県週追加照合完了
記録日時JST：2026-12-20T00:21:43.087+09:00
政府資料 https://www.cas.go.jp/jp/seisaku/ful/taisakusuisin/taisyo/dai3/gijishidai.pdf#page=6 および https://www.cas.go.jp/jp/seisaku/ful/taisakusuisin/bunkakai/dai18/gijisidai_3.pdf#page=20 に基づき3/29週全県0、9/27週宣言19県・重点8県各4日、他0。94県週、差0。辞書 {"e":["01","08","09","10","11","12","13","14","21","22","23","24","25","26","27","28","34","40","47"],"q":["04","07","17","33","37","43","45","46"]}。入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。累積5828/5828追加比較一致、ただし資料の証拠強度は異なり全公示原本確認とは区別。第10章残条件・正式採用は別、Notion未更新。過去の比較辞書の独立性についても留保。


## E01 第10章取得完遂ゲート暫定評価
記録日時JST：2026-12-20T00:23:07.562+09:00
最上位計画blob 8fb535b7ba06b37249c64487bf8b68ee151ab16e。E01分析入力全体の証跡に対する暫定判定（PASSは記載範囲のみ、データセット個別の正式採用ではない）。[[1,"PARTIAL","Google公式3原本確認済、政策公表資料確認、感染・人口原本の実体監査証跡未集約"],[2,"PASS","Google・政策出典URL記録済、感染人口の既存出典は別途確認"],[3,"PARTIAL","Google版・監査日時あり、政策資料版・取得日時の統一確認不足"],[4,"PASS","分析対象124週、制度変更前"],[5,"PASS","47県、Google利用者の集計で全住民ではない"],[6,"PASS","住宅滞在基準比、政策日数上下限"],[7,"PASS","候補CSV構築済"],[8,"PARTIAL","政策5828比較一致・Google原本一致、比較辞書独立性及び感染人口原典未集約"],[9,"PASS","55県週除外、住宅欠測なし、境界保持"],[10,"PASS","感染報告制度変更前限定、住宅指標定義区別"],[11,"PARTIAL","Google利用者選択・時間変動交絡、政策強度の地域差"],[12,"HOLD","Google及び各入力の利用再配布条件の確認記録不足"],[13,"PARTIAL","M09再現済、追加政策比較コードは未保存"],[14,"PASS","既存入力と成果登録"],[15,"PASS","保存読戻し記録"],[16,"HOLD","Notion未反映"]]。集計：{"PARTIAL":5,"PASS":9,"HOLD":2}。M09調整後関連主候補、M12事例比較候補、因果断定不可。M02/08/10/11不採用維持。次は既存原典・利用条件証跡の確認、政策比較コード保存、Notion同期。E02停止、正式採用HOLD、重複台帳なし。


## E01 人口既存監査再利用・週次陽性再計算
記録日時JST：2026-12-20T00:25:38.077+09:00
人口原典既存監査 29de6cce44eff9fceb63b5b4594d05e9b33bc5f6（DOT-AUD-20261216-228）を再利用。日次陽性保存原本 0c5cc6b9c407230a5a2530bb784ddaaeda8e3de6、人口 59fc6ec3f3ae639167f8e8b523b701aad54f80c1、パネル 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。県コードと暦日で7日合計を年次人口で除し10万倍、許容1e-6。5828件、差0、最大一致差4.998730540606289e-9、差例[]。新規外部原本取得なし、先行週調整列は次工程、原典公開版の再取得とは区別。正式採用HOLD、Notion未更新。


## E01 先行感染調整列の独立再計算
記録日時JST：2026-12-20T00:26:55.458+09:00
入力blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1。前段階で保存日次原本との一致を確認した当週率を県・暦週キーで1週及び4週遡及し、4週は算術平均、許容1e-6。パネル外先行週は比較不能として別集計、空欄を0にしない。結果 [{"col":9,"k":1,"n":5781,"missing":47,"bad":0,"examples":[],"max":0},{"col":10,"k":4,"n":5640,"missing":188,"bad":0,"examples":[],"max":0}]。年境界の人口は各先行週の年次分母。正式採用HOLD、Notion未更新。新規台帳なし。


## E01 パネル開始境界の先行感染照合
記録日時JST：2026-12-20T00:27:21.437+09:00
保存日次原本 0c5cc6b9c407230a5a2530bb784ddaaeda8e3de6 と人口 59fc6ec3f3ae639167f8e8b523b701aad54f80c1 からパネル外先行週を再計算、既存空欄は維持。結果 [{"col":9,"k":1,"n":47,"empty":47,"match":0,"bad":0,"examples":[]},{"col":10,"k":4,"n":188,"empty":188,"match":0,"bad":0,"examples":[]}]。空欄は数値一致に算入しない。正式採用HOLD、Notion未更新。


## E01 第10章第12条件・利用規約確認
記録日時JST：2026-12-20T00:54:36.631+09:00
公式規約確認：厚労省 https://www.mhlw.go.jp/chosakuken/ 、統計局 https://www.stat.go.jp/info/riyou.html 、内閣官房 https://www.cas.go.jp/jp/tyosakuken/link.html はPDL1.0、e-Stat https://www.e-stat.go.jp/terms-of-use は出典・加工明示等の条件付き利用可。個別例外・第三者権利は別確認。Google https://www.google.com/covid19/mobility/index.html は研究目的公開、https://www.google.com/covid19/mobility/data_documentation.html?hl=en-GB は結果公表時の引用指定、地域間比較注意。Google規約 https://policies.google.com/terms は取得結果が米国版であり日本適用版未確認、原本・派生全行再配布の明示許諾未確認。研究結果公表とデータ再配布を分離。新規公開・外部転送なし、既存公開範囲未確認。第12条件HOLDからPARTIALへ暫定変更、研究利用条件確認済、再配布未確定。正式採用HOLD、Notion未更新、重複台帳なし。


## E01 政策比較再現コード保存
記録日時JST：2026-12-20T00:58:08.494+09:00
Python 3.11.11標準ライブラリ、入力Blob固定、既存比較辞書の再実行。scripts/reproduce_h01_e01_policy_comparison.py commit 40bb5d98657311addd4bf8af495a202e0eb5da87、workflow bab3c1fe8894f1525d57d1d03cd7b0d0ca258e4c、双方読み戻し一致。run 50507957771 status=in_progress conclusion=null。原典補強 https://www.chisou.go.jp/tiiki/rinjikoufukin/pdf/korona_soukatu_hokoku.pdf#page=5 および https://www5.cao.go.jp/j-j/cr/cr22/pdf/chr22_4-1.pdf#page=5 。比較辞書の独立性と全法定公示確認は別。正式採用HOLD、Notion未更新。


## E01 政策再現環境修正
記録日時JST：2026-12-20T00:59:37.356+09:00
初回run 50507957771 job 155845633070 failure: Ubuntu 26.04向けPython 3.11.11未提供、数値コード未実行。既存成功workflowに合わせUbuntu 24.04固定、Python・入力・コード不変。修正commit 3725affaeb54e3bfb837896345023fd0c2b628c2 読戻し一致。再実行 [{"id":50508112301,"status":"in_progress","conclusion":null}]。第13条件独立実行確認待ち、正式採用HOLD、Notion未更新。


## E01 政策比較独立実行PASS・比較可能性評価
記録日時JST：2026-12-20T01:00:48.378+09:00
run 50508112301 job 155846127785 SUCCESS、実行JST 2026-12-20T01:00:22.1664442+09:00、commit 3725affaeb54e3bfb837896345023fd0c2b628c2、Ubuntu24.04/Python3.11.11、入力Blob検証PASS、5828県週×4列=23312値、差0。既存比較辞書の再現であり原典独立性は証明しない。第13条件の政策照合部分PASS、全入力処理コードの網羅性は別。第11条件：住宅は各地域曜日別基準比で絶対滞在時間や個人行動ではない。県固定効果は不変地域差、週固定効果は全国共通時点差を調整するが地域固有の時変交絡は残る。政策日数は指定の有無で遵守や強度を測らない。陽性報告は制度変更前に限定しても検査・報告差が残り、年次人口は代理分母。M09は調整後関連に限定して比較可能、M12は限定事例の探索的比較、因果HOLD。第11条件は限定用途の適格性を確認したが無条件PASSではない。正式採用HOLD、Notion未更新、重複台帳なし。


## E01 第10章第1・3・8条件：既存原典監査JSON直接照合（正式採用HOLD）
記録日時JST：2026-12-20T01:04:00+09:00（整理記録。個別監査自体は各JSON記録時刻に実施）
実施範囲：新規原典の再取得・数値再計算はせず、既存監査JSONを直接取得して監査対象・証拠の強度・限界を照合。第10章ゲートの一部証跡を補完するもので、正式採用/因果推論/新規分析の許可は変更しない。

- 政策：data/audits/DOT-AUD-20261220-383_H01_E01_POLICY_V7_REPLAY.json（Blob 1d5522c79ff31ab3841ab9452a8eca68018b007f）。既存V7公式指定記録から独立再構成した5,828県週・4整数列、23,312数値一致。2020年解除日境界47県週は下限・上限の1日幅を維持。これは法定公示原本の全件独立再取得・確認ではない。最新Actions run 50508112301 SUCCESS は別途既存比較辞書の実行再現。
- Google人流：data/audits/DOT-AUD-20261219-337_H01_GOOGLE_MOBILITY_OFFICIAL_REPLAY.json（Blob 03b57a153b7fdda06479181222fae4a3a381d0c、監査JST 2026-12-19T01:30:58.578+09:00）。Google公式ZIPの日本2020–22年3原本（15,408 + 17,520 + 13,824 = 46,752行）を保存原本とバイト照合、完全一致。日本県週5,922行×6分類=35,532セル一致、うち76は7日未満で空欄として一致。配布ZIP全体のSHAは同監査337では対象外。data/audits/DOT-AUD-20261219-380_H01_GOOGLE_OFFICIAL_RESIDENTIAL.json（Blob f87f42a1027a7d8b6384a17c7147d9fd9eabeffe、JST 2026-12-19T23:01:39.174+09:00）は公式住宅地日次45,778県日・E01対象週5,828件の独立一致を確認。住宅指標は滞在時間基準比であって予防行動直接測定ではない。
- 新規陽性報告：data/audits/DOT-AUD-20261216-227_E00_1_PREFECTURE_CASE_OFFICIAL_BYTES.json（Blob 5c86c376f4f7fb13cac73c0687effd03c40b1e5d、監査JST 2026-12-16T12:30:54+09:00）。厚労省公式日次CSVの原本取得HTTP200、保存Blob 0c5cc6b9c407230a5a2530bb784ddaaeda8e3de6、SHA256 6493df56c3b46ee15bae36e69de1c176562e8535efd95b0aa15452d61e6ad9d7、47県×1,209日、県合計と全国値1,209/1,209一致。data/audits/DOT-AUD-20261220-384_H01_E01_POSITIVE_RATE_PROVENANCE.json（Blob b1867905679e7e5d3ea1e9080c69c5b4f4ad514a、監査JST 2026-12-20T01:00:34+09:00）はE01の5,828県週、23,077数値一致、235件は予期した先行週構造欠損。2021-09-13からのHER-SYS/自治体暫定値の運用差を原典注記として記録するが、各履歴版への正確な反映範囲は未確認。2022-09-26より前に限定しても「均質な感染発生日系列」は証明されない。
- 人口：data/audits/DOT-AUD-20261216-228_PREFECTURE_POPULATION_DENOMINATOR_ORIGINALS.json（Blob 29de6cce44eff9fceb63b5b4594d05e9b33bc5f6、監査JST 2026-12-16T13:01:51+09:00）。2020国勢調査最終人口と2021–22人口推計参考表5について47県×3年=141分母を原典セルと全数照合、141/141一致。派生分母CSV Blob 59fc6ec3f3ae639167f8e8b523b701aad54f80c1。2020と2021–22の統計系列・各年10月1日基準・週人口の近似性を保持。
- 第10章第1条件 PARTIAL維持：主要4系統の保存原本・証拠は確認できたが、国の政策指定について全法定公示原本の独立網羅確認は未完了。
- 第3条件 PARTIAL維持：原典名・主要版及び監査JST時刻とBlobを特定。ただし原典配布版の取得日時（特に政策公示全件）と版履歴を一律に証明できないためPASSへ昇格しない。
- 第8条件 PARTIAL維持：Google/陽性/人口/派生入力の数値照合証拠は確認。政策はV7原本監査に基づく独立再構成と比較辞書再実行があるが、法定公示全件の独立原典確認は未完了。
- 第11条件は住宅標本・報告方式・地域時変交絡により条件付き、第12条件はGoogle再配布条件不確定、第13条件は政策再実行のみ確認、第16条件はNotion同期未確認。最終の第10章判定は既存の9 PASS / 6 PARTIAL / 1 HOLDを維持し、個別入力の取得確認と最終論文採用を混同しない。
- 論文対象の不適格M02/M08/M10/M11は不採用維持。M01/M09候補、M12限定探索候補の採用確認は別。因果断定不可、E01正式採用HOLD、E02停止。新規台帳・重複監査ファイルは作らない。

次工程：政策原典の全法定公示網羅性、原典版・取得日時の未確定箇所を既存P01原典監査から限定確認。その後、利用・再配布条件、再現コードの網羅性、Notion進捗同期へ進む。


## H01-E01 政策V7原典・開始/終了177境界・ゼロ曝露・取得日時の限定監査
記録日時（日本時間）：2026-12-20T01:06:17+09:00
対象：最上位計画第10章の条件1・3・8。研究統合管理入口と既存引継ぎ正本を確認後、既存P01開始・終了監査JSON及び政策V7全177行を直接取得・照合。新規の政策原典資料取得、統計推定、重複台帳作成は実施しない。

1. 入力正本：`data/processed/P01_POLICY_EVENT_EVIDENCE_INTEGRATED_V7_20261208.csv`、Git Blob `2af3c9b2250d423529b4892d55686466c88dcd8a`。CSV全177行、都道府県指定177/177。内訳：2020年緊急事態47、2021年緊急事態41、2021年重点措置53、2022年重点措置36。reference_acquisition_date_jst は全177行 `2026-12-08` と記録（個別原典PDFの取得時刻・公示掲載日時・当時の原本版履歴を保証するものではない）。
2. 開始境界：`DOT-AUD-20261212-47`（2026-12-12T00:30:45.388+09:00、47/47、Blob e1fe8abd756109d7bd75bcb6dd8ca6e0a6539cde）、`DOT-AUD-20261212-48`（01:02:08.112、41/41、Blob a0341cc2e558d96bd271c70dbd2f494d930fb1be）、`DOT-AUD-20261212-49`（01:30:30.915、36/36、Blob b2e2e242450fb8c3524860d423e2a5bfec4a4bf9）、`DOT-AUD-20261212-50`（02:01:04.867、53/53、Blob 297365ae8b971ea9b1a804461d8568017e0496ef）。合計47+41+36+53=177件であり、V7収録済み区間の開始決定・指定初日について既存監査が一致を報告。ただし「政府が行った全指定を独立に列挙し漏れ0と証明」とは異なる。
3. 終了・措置切替境界：`DOT-AUD-20261212-46`（2026-12-12T00:02:10.863+09:00、Blob 880e4dfeeaa859d1cf4cb89f1626c61e546a496f）はV7収録済み177区間の終了・遷移境界を先行監査との累積照合で177/177と報告。2020年47件は「解除決定日」を境界とするため、終日指定と断定せず下限・上限を区別。重点措置の終了は別の緊急事態措置や自治体独自措置が存在しないことを意味しない。
4. 原典証拠の水準をV7全行の属性から独立集計（177行）：strict_notice_verification = `not_revalidated` 88、`R129_official_pdf_text_match` 65、`R128_official_pdf_text_match` 24。announcement_verification_status は `not_applicable_to_declaration` 88、`independent_notice_text_match` 20、`candidate_pending_independent_verification` 24、`government_text_date_region_start_match` 11、`existing_record_not_independently_verified` 34。これらの項目は別の審査軸であり、単純に全177区間の原本独立確認完了とは扱わない。
5. 国制度指定日数の分析への移送：`DOT-AUD-20261220-383` で5,828県週×4列=23,312数値一致、非指定として両政策0の県週は4,948と記録。これは既存V7と政府指定期間の監査に対する内部的ゼロであり、漏れがない全公示原本の独立陰性証明ではない。自治体独自措置・行政要請・規制強度・遵守率は測定しない。2020年の境界47県週は上下限の不確実性を保持する。
6. 第10章条件1・3・8の評価はPARTIALを維持。V7に収録された全区間の境界監査と元データの取得日列は確認できたが、国家法定公示の全体母集団の独立収集・公示原本版と取得時刻の個別証跡・国の無指定日を網羅的に証明する資料は未完備。従って第10章全体も引き続き9 PASS / 6 PARTIAL / 1 HOLD。数値一致を独立法令網羅性や因果識別のPASSに昇格しない。
7. 最新の人流原本照合はDOT-AUD-20261219-337/380で確認済み。過去チェックポイントの「Google公式配布未確認」は当該日本2020–22年3原本・住宅指標については旧記述であり、現在は正式採用保留とは独立して原本同一性確認済み。
8. 研究上の判断：H01-E01正式研究採用HOLD、因果推論断定不可、E02は停止。M02/M08/M10/M11不適格により論文不掲載。M01・M09および限定的M12の採否は未確定。新規分析許可は変更しない。

次工程：未独立確認の原典・国の無指定期間の網羅性を絞って評価し、取得状況と法定公示の保存実体を確認する。無意味な177件の再監査は行わない。Google再配布条件、処理コード網羅性、Notion進捗反映も未完事項として保持する。


## H01-E01 国の二制度「非指定0」5期間の全県週分類・独立性不足の限定確定
記録日時JST：2026-12-20T01:09:04.158+09:00
今回の作業：最上位計画第10章（特に非指定日は確認済み政策記録に基づく場合のみ0）、RESEARCH_INDEX、引継ぎ正本、既存政策原典・非指定期間候補・H01-E01候補パネルを再取得した。**新規推定ではなく既存政策欄の原典適格性監査用の全数分類**。新規台帳・新規データ変数・不適格手法の再実行はなし。

入力と証拠（Git Blob固定）：
- H01-E01政策パネル：`data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv` / `4f34a76126d33fa64cb9dce28f7b64b469dde5b1`。124暦週×47都道府県＝5,828県週。政策4列（緊急事態の下限/上限、重点措置の下限/上限）から全件を0/非0分類。
- 既存全国非指定期間の**候補証拠**：`data/analysis_unified/rh10/policy_share_v1/NATIONAL_NON_DESIGNATION_EVIDENCE_CANDIDATE.csv` / `cd9afc7354674783cfa5a3865d26dd51b71fe0c3`。ND1–ND5の5期間、全行`NOT_AUTHORIZED`。この候補を法定公示原本の完全収集・正式採用とみなさない。
- 既存ステージング：`data/policy/staging/national_non_designation_windows.csv` / `e2f290e986403c9345a9808bc7d0f9d881e55e6d`。ND5終了が2024-12-31まで延伸している点は、より限定的な候補の2023-05-07と不一致（E01分析末日2022-09-25を超える部分であり、今回の計算には影響しない）。ステージングは正式根拠として使わない。
- `data/policy/verified/sources.csv` / `968f0a83058df1c0147a0a95cbb45550d0d25d9e` の過去記録ではCAICM_INDEX等一部URLはHTTP404。今回ライブURLを再照会したわけではなく、現在も404とは断定しない。PDFリンクの存在・文字列一致と原本の版、取得日時、全公示網羅性を区別。

県週の完全独立分類結果：
- 5,828のうち二制度4列すべて0は**4,948県週**、少なくとも1列非0は**880県週**。第383監査の既存数値と一致。
- 4,948の0のうち、月曜から日曜まで7日すべてが既存全国非指定候補期間内であるものは**3,384県週＝72週×47県**。内訳：ND2 2020-06-01～2020-12-28を開始週とする31週×47＝1,457、ND3 2021-03-22・03-29の2週×47＝94、ND4 2021-10-04～2021-12-27の13週×47＝611、ND5 2022-03-28～2022-09-19の26週×47＝1,222。ND1はE01期間外。
- 残り**1,564県週**は同じ週の他都道府県に国の指定が存在する**52週（47×52=2,444県週、うち880非0）**の個別非指定であり、全国一律「非指定期間」の証拠を流用して0の原典裏付けを済ませることはできない。内訳：2020年81、2021年1,198、2022年285。まず2021年の当該1,198県週に関連する政府の指定**区域の網羅列挙**を優先すべきで、全177区間の開始・終了を最初から再照合する必要はない。
- 124週の分類は全国候補非指定の完全週72、全国候補区間外に指定県のある混合週52、候補非指定完全週の政策非0は0、混合週の「両政策0」は1,564。候補期間外で全県一律0となる週は0。これらは既存パネルの**分類整合性**を示すだけで、候補期間自体の独立一次原典確認は別。

証拠の扱い：
1. 2020年6月以降、2021年春、2021年秋以降、2022年3月以降の非指定期間は既存政府概要等の記録を持つ**候補的根拠**。3,384は「候補期間と一致」であり、**3,384の独立法的ゼロ証明ではない**。
2. 1,564は、政府公示の「指定された全都道府県の一覧」に各地域が含まれていないことを公示の版・施行期間ごとに確認する必要がある。単にV7の区間に存在しないことをもって原典上の非指定を証明しない。
3. 過去の全国非指定の資料が終了日を2024-12-31まで含む場合も、研究対象2020-05-11～2022-09-25を超えた部分の使用・昇格はしない。国の二制度の非指定=地方独自規制・自粛要請・感染対策の不存在ではない。
4. 原資料取得・照合・研究採用・分析許可を分ける最上位計画第10章に従い、条件1/3/8はPARTIAL維持。第10章全体9 PASS / 6 PARTIAL / 1 HOLDを維持し、H01-E01正式採用HOLD、因果断定なし、E02停止、Notion未同期。
5. 2020年解除境界47県週の1日幅は元の上下限を維持。既存の条件付きM01/M09・限定M12のみ引き続き検討対象、不適格なM02/M08/M10/M11を論文に使用しない。

次の資料取得対象：2021年の県別非指定1,198件の根拠となる政府公示・国の指定地域完全表（取得版・JST時刻・適用日を保持）。ただしまず既存P01監査の区域表を再利用し、その区間を直接覆えない日時に限り追加の公式原典を調査する。Google原本既照合等を反復しない。


## H01-E01 2021年非指定県週1198件・既存公示本文の網羅性監査
記録日時（JST）：2026-12-20T01:11:07.094+09:00
基準：RESEARCH_INDEX.md → mainの最上位計画第10章・11.3 → 既存引継ぎ正本と進捗JSON。対象は2021年に他県に国の二制度指定がある混合37週の「両制度とも0」の都道府県週1,198件。新規統計推定や不適格手法の掲載は行わず、既存公式公示証跡の網羅性のみ調査。

入力：
- E01パネル `data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv`（Blob 4f34a76126d33fa64cb9dce28f7b64b469dde5b1）。県コード47・週2021年の国二制度4列から対象を再抽出。
- 政策V7 `data/processed/P01_POLICY_EVENT_EVIDENCE_INTEGRATED_V7_20261208.csv`（Blob 2af3c9b2250d423529b4892d55686466c88dcd8a）。2021年緊急41 + 重点53 = 94の収録区間の開始・終了監査は先行177/177監査で照合済みだが、区域非指定の陰性検証とは区別する。
- 過去に政府公示本文を抽出・保存した監査JSON `data/audits/P01_NOTICE_TEXT_R129_20261208.json`（Blob 49bafe2c459990b6e1f75513097e50a1641cb9c8、取得記録JST 2026-12-08T11:03:22.802+09:00）。2021年公示本文は7件（2021-04-09,04-16,05-07,05-14,06-17,07-30,08-25）。各本文には「（２）まん延防止等重点措置を実施すべき区域」の都道府県列挙があり、47県名称と照合すると各公示の列挙数は順に6,10,10,10,10,5,12、いずれも重複県名なし。ただし7件が2021年全公示を網羅するわけではない。本文抽出は過去監査再利用であり、今回PDF本体の新規取得・ハッシュ照合はしていない。
- `data/policy/staging/priority_2021_official_notice_index.csv`（Blob ae6640857ccdcd7705d17725f76b04ce157498d4）は2021年公示候補日17件（4/1～9/28）。そのうち上記7件に対応しない10件は 2021-04-01、04-23、05-21、05-28、06-10、07-08、08-05、08-17、09-09、09-28。これは「R129保存本文にない」という意味であり、**他の既存監査・公式資料に一切存在しないという意味ではない**。索引自体も `indexed_pdf_not_individually_verified`、現行の網羅原本証明とは異なる。
- 一方、2021-09-13緊急事態指定継続の19都道府県は `data/audits/DOT-AUD-20261212-83_P01_SEPT13_EMERGENCY_CONT_RESULT.json`（取得済み既存監査JSON）に原本PDF `data/raw/mhlw/p01/000833575.pdf` Blob `44b82220b62f6258fd7d41bd714ba71725f38e71`、`000833577.pdf` Blob `f28e70ca47ce343e5cb4ca7eb648bf1bd9e840cc`、先行重点 `000833576.pdf` Blob `0fe1e230ecf3b16049219bd05d002e19fa60f160` の保存・読戻し記録があり、19/19一致と記録。指定区域の証拠として再利用可能な候補だが、公示全期間の陰性証明には別途対応が必要。

対象1,198県週の分解：2021年1～3月は11混合週427県週、4～6月は13混合週436県週、7～9月は13混合週335県週。合計37週1,198件。7件の公示本文が直接指定県を列挙している事実は確認できるが、各週を覆う**最後に効力を持つ公示版、緊急事態指定との排他・移行、指定がない地域の明示的陰性**まで連続して照合した件数はこの監査では0件。**公示本文に県名がないだけで1,198件を正式PASSには昇格させない。**

補助的な機械的参照密度検査として、週の開始日から過去14日以内に上記7件の「重点措置」公示本文がある混合週の非指定県週353件、ないもの845件を数えた。ただし**353件は適用公示の完全性も他制度の非指定も証明されず、信頼できる非指定原典PASS件数は0**。14日の閾値は単なる探索優先順位付けであり、公示の法的有効期限・政策区間の代替ではない。

進行上の判断：既存の公式抜粋7件・原本保存3PDF、政府の開始/終了177件の監査を再利用する。2021年の欠落10候補日・2021年1～3月の緊急事態指定資料の**網羅版**を優先し、国の二制度の都道府県・日別の全指定地域一覧を独立に確認する。政府資料の全公示から完全な地域×施行日パネルを別実装で照合できるまで候補CSVの0は正式採用不可。既存政府政策辞書から独立であることを確認する。

判定：第10章第1・3・8条件PARTIAL、総計9 PASS / 6 PARTIAL / 1 HOLDを維持。H01-E01正式採用HOLD、E02移行停止、因果断定不可、Notion同期未実施。新規台帳は作らない。


## H01-E01 2021年重点措置17公示候補・既存証跡の全日付突合
記録日時（JST）：2026-12-20T01:13:12.353+09:00
対象：先行2021年混合指定37週の非指定1,198県週に対する「政策原本に載らない＝非指定0」の独立性確保。RESEARCH_INDEX及び最上位計画第10章・第11.3項に従い、既存P01政府公示本文と監査を日付単位で再照合。新規の分析推定、同じ境界177件の再検査、重複台帳は行わない。

原典候補総数17日付：`data/policy/staging/priority_2021_official_notice_index.csv` Blob `ae6640857ccdcd7705d17725f76b04ce157498d4`。保存本文は`data/audits/P01_NOTICE_TEXT_R129_20261208.json` Blob `49bafe2c459990b6e1f75513097e50a1641cb9c8` から2021年7公示日（4/9,4/16,5/7,5/14,6/17,7/30,8/25）を確認。R128官公庁PDFの**部分本文**照合は`data/audits/P01_NOTICE_R128_20261208.json` Blob `bf3a976c7ec54bd0fb9b9fe3b0ebde328b62d510`から5公示日（4/1=3県、4/23=1県、8/5=8県、8/17=10県、9/9=2県）に延べ24行の個別区間と一致。残5公示日（5/21,5/28,6/10,7/8,9/28）はR129完全本文もR128の地域別部分本文もこの2監査に収録なし。よって**17日付＝保存本文7＋部分照合5＋当該2監査に区域本文なし5**。これは既存監査全体の資料不存在とは断定しない。

さらに`data/audits/DOT-AUD-20261212-50_P01_2021_PRIORITY_START_RESULT.json` Blob `297365ae8b971ea9b1a804461d8568017e0496ef` には政府の基本的対処方針の序文に基づく指定開始53/53一致記録があり、公示日と県指定開始日の照合は済み。ただし**開始区間を列挙する文書は、効力を持つ全指定区域の週ごとの完全集合とは限らない**。R128の24行も全県・全期間の公示本文代替には使わない。

結論：非指定候補1,198県週の独立した「全期間・二制度の公式指定地域一覧からの陰性立証」件数はまだ0。追加取得の優先対象を2021-05-21,05-28,06-10,07-08,09-28の5公示日（この2監査で区域本文なし）と、2021-01～03月緊急事態指定区域、残る5つの部分照合日の**全区域本文**へ絞った。特に2021年末秋の非指定0は9/28解除決定と10/1最初の非指定日を混同しない。URL・原資料の取得版・JST時刻・原本バイト保存・公式資料からの独立区域復元を満たしてから昇格する。既存公式原本PDF3件（2021-09-13 MHLW）も再利用する。

研究状態：第10章条件1/3/8はPARTIAL、総計9 PASS / 6 PARTIAL / 1 HOLD、H01-E01正式研究採用HOLD、E02停止、因果断定不可、Notion未同期。不適格な方法を論文に掲載しない。


## H01-E01 未保存5公示日の公示資料発見とV7指定県5時点の独立照合
記録日時JST：2026-12-20T01:15:11.267+09:00
対象：第10章第1/3/8、2021年優先5公示日（2021-05-21,05-28,06-10,07-08,09-28）。前記「R128/R129の二監査に区域本文がない5日付」をインターネットの政府公示掲載版・政府文書の団体配布コピーと照合。**新規独立一次資料へのWEBアクセスは実施、PDFファイル本体の取得・GitHub Blob保存・SHA256全件検査は本段階では未実施。公式PDF画面スクリーンショット取得も取得元の制限により不成立**。従って原本実体取得PASSと判定しない。

新規特定資料・政府公示の発出日、政策上の指定区域（国の重点措置、県単位のみ）：
1. 2021-05-21：令和3年5月21日付政府公示の転載を含む農林水産省関係配布資料 `https://jlia.lin.gr.jp/data/2021/somu/covid-19/maff_kikakuka/210521_03.pdf#page=3`。5/23以降の重点指定区域は群馬・埼玉・千葉・神奈川・石川・岐阜・三重・熊本8県。愛媛と沖縄を重点指定から除外、沖縄は緊急事態へ移行。2021-05-23の既存政策V7重点対象8県と完全一致。
2. 2021-05-28：5/28付政府公示の転載を含む農林水産省関係配布資料 `https://jlia.lin.gr.jp/data/2021/somu/covid-19/maff_kikakuka/210528_03.pdf#page=3`。群馬・埼玉・千葉・神奈川・石川・岐阜・三重・熊本8県。2021-06-01のV7の重点対象8県と完全一致。法令上の変更発効時刻・文書配布版と官報版の差は未検証。
3. 2021-06-10：厚労省掲載の政府公示 `https://www.mhlw.go.jp/content/10900000/000793731.pdf#page=1`。6/14適用、埼玉・千葉・神奈川・岐阜・三重5県。2021-06-14 V7重点対象5県と完全一致。群馬・石川・熊本は6/13満了。
4. 2021-07-08：厚労省掲載の政府公示 `https://www.mhlw.go.jp/content/10900000/000806496.pdf#page=1`。7/12適用、埼玉・千葉・神奈川・大阪4府県。2021-07-12 V7重点対象4府県と完全一致。東京などの緊急事態指定とは別の政策分類。
5. 2021-09-28：内閣感染症危機管理統括庁に掲載された重点措置終了の政府公示 `https://www.caicm.go.jp/emergency/pdf/kouji_20210928.pdf#page=1`。公示は9/30をもって重点措置終了と明記しており、**9/28公示日と9/30最終実施日と10/1無指定初日を区別**。2021-10-01 V7重点対象0県と一致。

照合方法：政府文書に列挙された都道府県全体（国の重点措置）を日付ごとの指定集合とし、既存 `data/processed/P01_POLICY_EVENT_EVIDENCE_INTEGRATED_V7_20261208.csv` Blob `2af3c9b2250d423529b4892d55686466c88dcd8a` のseries=priority_2021、start_date <= 照合日 <= end_date の都道府県集合を独立に抽出。5時点、指定県数[8,8,5,4,0]、集合全5一致、追加県0・欠落県0。既存P01開始区間の監査と単位が異なる「全指定集合のスナップショット照合」であるが、**2021年全期間連続の指定表の独立再構築ではない**。法定公示PDF原本の取得・バイト照合・処理コードのGitHub保存・日時の原資料別記録は未完了。

研究上の判定：先に指摘された「2監査に区域本文がない5日付」は外部で具体的政府公示資料の所在を全件特定、5日付対応の代表照合5/5一致。**日付の原本探索は解消したが、原本保存と全週・全県の正式な非指定0の確認は未完了**。これを2021年混合37週の1,198県週全ての陰性原典PASSと取り違えない。第10章ゲート9 PASS / 6 PARTIAL / 1 HOLD維持、H01-E01正式研究採用HOLD、E02停止、因果断定不可、Notion同期未完了。

次工程：これらの原本PDFを既存P01 raw保管規約に沿って取得・ハッシュ保存・読戻し照合し、2021年1～3月の緊急事態指定一覧を含めた**公示の各有効期間の全県×日次**独立復元へ進む。政府資料の第三者配布版と官公庁公式掲載版の関係も保持。新規管理台帳の作成は禁止。


## H01-E01 2021年1～3月の国の宣言指定517県週の独立履歴再構成・原本アーカイブ取得障害
記録日時JST：2026-12-20T01:18:56.298+09:00
基準：RESEARCH_INDEX.md、最上位計画第10章および§11.3、既存管理・引継ぎ正本。対象はH01-E01の正式分析候補パネル（124暦週、47県）内の2021-01-04～2021-03-15を開始週とする11週、47県×11週=517県週。新規の因果推定・不適格な統計手法適用なし。

【政府の独立履歴原典】
- 内閣府『令和3年版高齢社会白書 第2章 健康・福祉』`https://www8.cao.go.jp/kourei/whitepaper/w-2021/html/zenbun/s2_2_2.html` の緊急事態宣言の全指定・変更・解除の列挙（2021年1月7日宣言、1月13日7府県追加、2月2日10都府県への変更、2月26日4都県への縮減、3月5日4都県延長、3月18日決定・21日終了）。
- 総務省消防庁掲載の1月13日付政府区域変更原文 `https://www.fdma.go.jp/laws/tutatsu/items/0114jimurennraku1.pdf#page=14` で、追加の7府県が **2021-01-14から適用** であることを確認。政府の決定日1/13と実施日1/14を混同しない。
- 上記政府の独立履歴により日別指定県を再構成：2021-01-08～01-13は埼玉・千葉・東京・神奈川4、01-14～02-07は上記4＋栃木・岐阜・愛知・京都・大阪・兵庫・福岡=11、02-08～02-28は栃木を除く10、03-01～03-21は上記4、03-22以降は宣言の指定0。まん延防止等重点措置の国指定は同年4月5日開始で、1～3月の対象週には含まれない（政府政策年表の初発記録を再利用）。

【分析入力の独立全数照合】
- 入力 `data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv`、Git Blob `4f34a76126d33fa64cb9dce28f7b64b469dde5b1`。週開始日・県コードと上記政府履歴から月曜～日曜の宣言指定日数0～7を独立加算し、`emergency_days_lower`,`emergency_days_upper`,`priority_days_lower`,`priority_days_upper` の4列と突合（法令上の境界が明確な期間のみ）。対象11週×47=**517県週、517/517完全一致、不一致0**。指定日数0の**427県週**、少なくとも1日の宣言指定がある**90県週**。これは先行未確認2021年混合週の**1～3月427県週を国の公式履歴で検証した**ことを示す。ただし政府年次白書に記載の制度区分に対する整合性であり、原公示全件のバイト保存と網羅性の完成・研究採用とは別。
- 日付別の確認例：1/08 4県、1/14 11県、2/08 10県、3/01 4県、3/21 4県、3/22 0県。政府変更決定日をもって施行と扱わず、週境界の指定日数を独立算出した。

【原本PDFの取得実行と障害】
既に出典が確定している2021-06-10厚労省PDF `https://www.mhlw.go.jp/content/10900000/000793731.pdf`（HTTP200、115,639 bytes、SHA-256 `1c0532dced8a4de08b265045f5ae49d69caa37e3dc4169fb47c0baa0eb74ab7e`）と2021-07-08厚労省PDF `https://www.mhlw.go.jp/content/10900000/000806496.pdf`（HTTP200、296,995 bytes、SHA-256 `6af63b0e5044d3471fb7c89a6f94fa92c8a88688c75fa874640c996cb6a35958`）をJPSRE v20の `download_official_url` で直接取得実行。両件ともネットワーク受信自体は成功したが**研究原本ストレージへの保存段階で `ARCHIVE_EGRESS_DENIED`**、`REPAIR_REQUIRED`。各`repair_official_acquisition`の復旧再試行も同一エラー、従って **`originalSaved=null`、保存原本の読戻し検証なし、GitHubへのPDF新規保存なし**。リカバリーIDは順に `54f65e0c132c9c2669cbcd4a47740580333f2d847c63aafa25e9aa9988b244b6`、`a0c810909f6c7ffc6bda385eebe1c6b999965aaf41d95c8d060e14fb8e04f347`。このSHA-256はダウンロードバイトについてツールが計算した値だがアーカイブの保存照合PASSではない。
CAICMの2021-09-28公示 `https://www.caicm.go.jp/emergency/pdf/kouji_20210928.pdf` は同ツールが `OFFICIAL_HOST_NOT_APPROVED` として取得前拒否（ネットワーク未試行）。GitHub raw原本は既存の3件（2021-09-13厚労省PDF）を保持。PDFを取得済・保存済と偽装しない。

【判定と次工程】
2021年混合指定37週の非指定候補1,198県週のうち **427県週は国の公式指定・解除履歴から独立再構成して整合を確認**、残り **771県週（4～9月）について同水準の連続証拠の検証が必要**。ただし第10章第1,3,8条件の原本保存等の完遂ゲートは引き続きPARTIAL（9 PASS / 6 PARTIAL / 1 HOLD）とし、H01-E01正式採用HOLD、E02停止、因果断定不可、Notion未同期。次は4～9月の重点＋緊急の併存政策の区域変更を政府公示の効力日で連続再構成する。PDFの原本保存障害は別経路・許可可能なホストに絞って解消し、既存台帳以外に新規管理台帳を作らない。


## H01-E01 2021年37混合指定週1739県週・政府独立歴一括照合完了／全仮説の作業効率修正
記録日時（JST）：2026-12-20T01:23:50.568+09:00
ユーザーの明示的な課題：1仮説1関係に過度の時間・反復を使っている。今後は同じゲート・データの小分け再確認を禁止し、**独立原典をまとめて取得・期間表を一度に構成・全県週を一括比較・例外のみ個別照合**とする。既存最上位計画・方法論v1.3・明示分析許可条件は変更せず、条件付きデータの正式採用を勝手に昇格しない。分析許可が整った別関係への展開は仮説の所定順序で一括処理。GitHub引継ぎと既存進捗JSONにのみ記録、台帳増設なし。

原典を独立に読む基準：
(1) 内閣府「地域の経済2022」付図2-1『緊急事態宣言及びまん延防止等重点措置発令の推移（2021年以降）』p.103～105（PDF印字頁103–105、うち4～9月は104・105）。URL `https://www5.cao.go.jp/j-j/cr/cr22/pdf/chr22_4-1.pdf#page=3`。国の二制度を47都道府県で期間表示（地方独自措置は除く）。この図の行別期間をV7からコピーせず、図記載の各県×制度の開始終了として独立転記し、4～9月の週日数を再計算した。
(2) 図の**岐阜県2021-05-09～2021-06-20の国重点措置が欠けている**（p.104に「なし」相当）。追加原典の厚労省『緊急事態措置実施区域とまん延防止等重点措置区域について』`https://www.mhlw.go.jp/content/11601000/000810687.pdf#page=2` には岐阜県の市町村および5/9～6/20が明示、厚労省`https://www.mhlw.go.jp/content/10900000/000796748.pdf#page=7` に2021-05-28岐阜・三重等6/20延長を明示。岐阜県公式`https://www.pref.gifu.lg.jp/site/covid19/155605.html`も同様に延長を裏付け。初版5/9指定は`https://www.pref.gifu.lg.jp/site/covid19/150950.html`。**内閣府のグラフで「なし」とあることを政策0とは扱わず、政府公示・地元一次資料で欠落を修正する**。当該差異7県週は岐阜県の2021-05-03～06-14開始週であり、公示の5/9～6/20で週日数[1,7,7,7,7,7,7]すべて一致。
(3) 1～3月は既存 `h01_e01_2021_janmar_independent_history_and_pdf_archive_20261220`、内閣府政府宣言履歴と消防庁政府原文で再構成済。4～9月の独立図と合わせる（2021年の**指定県が存在する37週**のみを対象とし、2021年の全52週のゼロをここで再主張しない）。

数値と範囲：入力 `data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv`、Git Blob `4f34a76126d33fa64cb9dce28f7b64b469dde5b1`。4～9月の2021-04-05～2021-09-27の26週×47=**1,222県週**、公式図そのままで**1,215一致／7差異**（岐阜県重点措置欠落）。厚労省・岐阜県公式で岐阜の7県週を補正後、**1,222/1,222一致**、政策4列の非指定0=**771県週**、少なくとも1制度を一日以上指定=451県週。月別数：4月188、5月235、6月188、7月188、8月235、9月188。元の1～3月 **517/517一致（ゼロ427、指定あり90）**と合わせ、**2021年の混合指定37週×47県=1,739県週、独立行政資料による政策4列の週日数一致1,739／1,739、非指定ゼロ1,198／1,198、指定あり541／541、未解決差異0**。この結果は内閣府の政府集計と厚労省等の原文の照合であり、**政府が発した全法定公示・各版の原本PDFバイト保存や無指定日を含む2021年通年全日数の原本版管理完成を意味しない**。

前段階は政策V7を材料に同パネルを照合した1,222一致であり、同一次資料に依拠した循環的検査だった。今回は**内閣府が既存V7と独立に公表した県別発令図**に限定し、図とV7の独立した差異7件を検出・別行政原典で解決した点が新規価値である。数値照合の算術と法定公示の発行単位の独立原本確認は区別する。

効率化の**今後の実務ルール**：
- E01の「公示日1件ずつ探索 → 次段階で類似探索」を終了。必要な政策数値の政府図照合はこの段階で一括完結とし、残存の原本PDFバイト保全・Google再配布規則・方法論上の問題を**個別の未解決ゲートとして一度だけ記録**する。既存20回以上の同様の地域確認を再実施しない。
- 独立原典と現パネルが全数一致した変数は、正式採用の法的・再現上の保留がある場合に限り**データ整合監査完了 / 正式採用保留**と二軸で記録。正式な研究への採否・因果の結論・分析許可は元のユーザー指示に従い別判定。
- 各仮説の**既存正式8関係の進捗を一括把握→必要な変数のみ抽出→統計手法の識別条件を先に適用→不適格な手法は論文に載せない**。H01の全関係優先方針、E02停止及びH02停止はユーザーの明示的な許可がない限り維持する。重要な監査結果の高頻度小分け増設は禁止。

研究判断：第10章9 PASS / 6 PARTIAL / 1 HOLD、H01-E01正式採用HOLD、E02 PAUSED、H02 PAUSED、因果断定不可、Notion同期未了。政策「国の二制度」非指定が自治体独自の自粛要請等の不存在を示すことはない。PDF保存時の `ARCHIVE_EGRESS_DENIED` は別件で残る。次は同じ政策開始終了監査を繰り返さず、未解決の研究採用ゲートと他のH01の関係の実装状況を並行して整理する。


## H01 E02–E08 一括実装可能性とE02直接測定46調査回の全数監査
記録日時（JST）：2026-12-20T01:26:29.278+09:00。最上位計画第3.13節・11章、正式方法論v1.3、既存H01承認とE01正式採用HOLDに従う。2026-12-20実施の**新規全数検査**はE02のYouGov集約CSV 588行・77列であり、E03～E08の数値は既存stage383（元データ126週）を再利用し、再計算の重複はしない。E01の2021年政策1739県週の原典数値QAを再実施しない。

**H01-E02：12質問×49波、時間差照合候補の完全数え直し**
入力 `data/analysis_ready/H01_YOUGOV_WAVE_NATIONAL_MOBILITY_EPI_CANDIDATE_20261219.csv` Blob `e9c697a166f65c58bc3f9315626e513936cd906e`。588データ行/77列、CSV列数異常0、調査波49（2020-04-02～2022-03-23）、行動質問12、重複のない波×質問の完全な格子。重み付き自己申告「いつも／よく実施」率（個別の実際の感染防止効果ではない）と、最終回答日の翌日から7日ごと4区間の感染者報告が揃う候補を用いる。
- 集計基準：`valid_n>=30` かつ `time_lag_policy_pre7_behavior_valid_flag=1` かつ `time_lag_behavior_future_cases_all4_valid_flag=1`。**551／588行、異なる46調査波（波4～49、2020年13/2021年27/2022年6波）**。政策と感染報告ソース欠測のため波1～3を除き、波49の手洗い質問だけ実測回答なし（有効0/欠測502）。11質問×46波=506行、手洗い45波、合計551。質問別に手洗い以外の各11変数が46波、手洗い45波。12行/波の同じ全国感染報告を繰り返す構造なので**n=551独立サンプルとして統計的推論することは禁止**。最大46時間単位で、波の間隔不規則・時系列自己相関と12質問間の相関を区別する。2020年4月の2波など元の調査回答は捨てず非適格として保持、波3は事前政策値の不足。
- 変数の原典ラベル：YouGov codebook `https://github.com/YouGov-Data/covid-19-tracker/blob/master/codebook.xlsx`（既存stage340で12/12照合済）。マスク `i12_health_1`、手洗い `_2`、手指消毒 `_3`、咳エチケット `_4`、有症状者回避 `_5`、一般外出回避 `_6`、医療機関回避 `_7`、公共交通回避 `_8`、小・中・大規模集会回避 `_12/_13/_14`、混雑回避 `_15`。医療機関回避は倫理的悪影響もあり**保護行動を一括同じ符号のスコアにしてはいけない**。
- E02で当初主指標に提案したGoogle `residential_week_mean` は家に滞在する時間変化の代理指標であり、マスクや手洗いの直接指標ではない。YouGovは自己申告ではあるが直接質問のため、**元のE02の目的に最も近い12行動別の46波データを優先的な候補**とし、Google 47都道府県×週の系列は*別の生態学的関連の補助候補*として分離する。正式分析許可・出典の正式適格性・有効な推論仕様の解消前にどちらも正式な因果推定としない。
- E02の候補統計：M01（分布と観測数）は独立質問・波単位の記述、M03/M04は自己相関を扱い得る場合の探索的関連、M05は回答期間・報告期間とラグを事前指定して別途適格性判定。M07/M09などはこの全国46波の設計と交絡変数・時点/地域の変動が満たされる場合のみ改めて検討。**M08/M10/M11/M12等を仮説に不適格なまま論文に掲載しない。**

**H01他6関係の一括ゲート（既存stage383/384/394参照、以下は新規解析結果ではない）**
|関係|現実にそろう候補と既存件数|最優先の問題・正式採用|
|---|---|---|
|E03 感染報告→重症化|感染報告→翌週「重症患者在院数平均」124週中報告方式変更前に123週|重症*発生*ではなく在院数。3県2か月別合成重症・死亡は別対象。患者の重症化率を算出せず、在院負担の関連に限定。|
|E04 接種→感染報告|週次接種回数→+2週報告は方式変更前74週の候補；直接の年齢×接種歴感染報告率は非連続7公表週287行/うち212率照合済（既存stage387-389）|接種*回数*は免疫保有割合ではない。直接の接種歴は分類変更・分母・未知分類を分離し記述から。|
|E05 接種→重症|接種回数→+3週重症在院平均は方式変更前73週の候補；大阪等地域別追跡表あり|重症入院の発生・個人接種歴と紐付かないためワクチン効果の因果値にしない。|
|E06 重症→医療逼迫|全国重症在院平均×52消防本部搬送困難は同週125件、報告方式変更前123件；G-MIS20週別観測|全国対一部消防本部という母集団相違。直接の同一県反復観測不足。|
|E07 重症→死亡|全国重症在院平均→+1週死亡報告増分は方式変更前123週の候補|重症**患者の**後日の死亡確率を表さず、集計時系列の生態学的関連。|
|E08 医療逼迫→死亡|52消防本部搬送困難→+1週全国死亡報告は方式変更前123週、G-MIS20観測|同一母集団でない。特定患者の搬送困難による死亡とは結論不可。|
上記の各nは元の`management/ETHICS_PROGRESS_CHECKPOINT_20261217.json`内stage383および同データ`data/analysis_ready/H01_WEEKLY_ADJUSTMENT_CANDIDATE_20261218.csv` Blob `9e115ed994e6c3a7872857cab389f1faa193861b` に由来する**時点ペアの構造的な存在数**で、正式採用・統計手法適格性・独立した観測数ではない。

**効率化の実施ルール**：2021年政策指定原典とE01の同一監査反復停止。8関係を各行に「直接測定/代理指標/時間差・対象集団/統計適格性/原本保全・採用」の5判断のみで一括管理。統計結果が出ていないのに「分析完了」と言わない。取得済のデータが定義上違うなら追加収集は狙いを絞り、同じデータで低価値な解析や8手法総当たりをしない。H01のみ既存ユーザー承認済だが、直前E01正式採用HOLD・E02 PAUSED・H02 PAUSEDを勝手に上書きしない。今回の作業はE02を含め**適格性監査のみで、新しい推定や不適格手法の正式論文掲載なし**。次に実施すべきは、ユーザー承認済H01の範囲内でE02の時間差46波の主変数選択と自己相関/報告数定義を解消して、正式採用可能な測定関係を判断すること。Notion同期は依然未完了。


## H01-E01 正式採用判定・旧来出典HOLDの最新証跡への更新
記録日時JST：2026-12-20T01:31:54.351+09:00。ユーザーの「E01は完了なのか」への厳格な判定：**数値計算・独立実装再現は完了、正式論文採用は引き続きHOLD**。最上位計画第10章16条件と正式方法論v1.3の2軸に照らす。E02/H02へ勝手に移行せず、これまでのE01数値原典を再探索せずに**旧HOLD記述を最新の実証で上書きせず追記訂正**する。
 
【解消済・再検査不要】
1. Google住宅滞在時間の公式値との同一性：`data/audits/DOT-AUD-20261219-380_H01_GOOGLE_OFFICIAL_RESIDENTIAL.json`。Google公式ZIP（`https://www.gstatic.com/covid19/mobility/Region_Mobility_Report_CSVs.zip`）全日本都道府県/日・住宅滞在列 **45,778/45,778 一致、E01で使用する40,796県日および5,828県週の週平均は全件一致**。過去の`h01_e01_final_disposition.source_audit.external`に残る『Google公式の同一性未確認』は**古い判定として失効**。元ファイル全体のバイト同一性や他の5活動系列の一致は未主張。
2. 政府政策V7からパネルへの4指定日数転記：`data/audits/DOT-AUD-20261220-383_H01_E01_POLICY_V7_REPLAY.json` 5,828県週×4列=23,312セル一致。これは入力V7との変換一致であり独立指定なしの証拠ではない。2021年指定県が存在する37週×47県=1,739県週（うち両制度0の1,198県週）は2021年内閣府別原典図（岐阜は厚労省原典で補正）と独立一致：`h01_e01_2021_all_mixed_policy_official_bulk_replay_20261220`。同じ2021指定県名の追加点検不要。
3. 厚労省感染報告原本と人口分母由来の県週人口10万人当たり報告数：`data/audits/DOT-AUD-20261220-384_H01_E01_POSITIVE_RATE_PROVENANCE.json` 23,077数値セル一致、初期ラグ235構造欠測、差異0。研究実装再現：DOT378（6係数）＋DOT379（16係数）計22係数。DOT381の加重差の差の記述比較もGitHub CIで再現済。ただし再現可能と因果識別が成立することは別。

【E01分析の現時点の表現】
政策（国の緊急事態宣言、まん延防止等重点措置）→Google指標の「居住地で過ごす時間の、基準期同一曜日に対する％変化」の**地域×週の調整後関連**。全国の47県×124週=5,828県週、モデル投入5,773県週、47県、123週。M09の緊急宣言係数約+1.948（95%CI 1.624～2.273）、重点措置約+0.726（95%CI 0.575～0.877）。既存係数の引用であり新たな回帰は実施していない。推定対象の単位はGoogle基準に対する住宅滞在変化の**パーセントポイント**であり「住民の何％が家にいた」ではない。政策の因果効果や実際のマスク・手洗い・接触削減を説明しない。

【残る正式採用を妨げる判定】
- **目的と測定値のズレ**：E01「政策→予防行動」の予防行動を、住宅滞在時間（外出関連行動の代理）に限定して副指標とするか、YouGovの自己申告行動を主たる直接指標として評価するかは**まだ最終確定していない**。Googleをマスク等の直接測定と断言して採用することはできない。YouGovは49波12質問の直接質問だが別の調査・地域・時系列単位である。条件を満たさないデータを混ぜない。
- **政策0の国の指定状況の確証**：2021混合指定週の1,198ゼロについて独立の政府県一覧整合を確認した一方、残る2020・2022年の混合指定週366県週、および全国同時指定なし72週の3,384県週は既存候補ソース・非指定候補のまま。『V7に記録がない＝公的に適用がない』と自動判定しない。2020年5月11日開始週の47県の解除境界は上下1日差が残り、既存M09は下限値を使用。既存の上下幅・感度は調べ直す必要があるが、小分けの原典探索は不要。
- **感染報告方式の途中変更**：2021-09-13からのHER-SYS計上方式について`DOT-AUD-20261220-384`に公文書が収録済み。『2022-09-26以前』というファイル名・ラベルは均一な報告方式の保証ではないため、基準の分岐・感度が必要。個人の感染発症ではなく報告陽性数である。
- **品質・利用権・研究推論**：公式政策法定公示の個別原本バイト保全・利用／再配布条件・Notion JST同期等は未完了。H01内のBH-FDR確定も他関係の主分析結果未確定により保留。地域クラスタ標準誤差は全国共通の時間ショック・空間依存・政策交絡を自動排除しない。M08（因果的DID）は現設計で比較群・平行トレンド成立を確定できず、M02/M10/M11/M12もそれぞれ必須条件が揃わず**論文の正式手法として載せない**。M01/M03/M04/M05/M06/M07/M09もデータ採用と依存性の診断を満たした範囲のみの記述／関連／調整後関連に限定する。

【決定】`management/ETHICS_PROGRESS_CHECKPOINT_20261217.json`の`h01_e01_formal_adoption_decision_reconciled_20261220`に全項目とJST日時を記録。**E01=計算完了、原典の重要数値一致、正式採用HOLD、因果推論の成立は主張しない**。最上位計画第10章ゲート9 PASS/6 PARTIAL/1 HOLD、`data/analysis_ready/...CANDIDATE_20261219.csv` の5,828行`analysis_permission=NOT_AUTHORIZED`、E02/H02停止は維持。文献審査や原典PDF保存を分割連発せず、次はこの**未解決6条件をまとめて判断**し、E01を採用できる狭い説明範囲を確定する。全件を再分析するだけの低価値作業を繰り返さない。Notion未同期は明示する。


## H01-E01 政策解除境界と2021年報告方式切替えの独立二方向感度分析
記録日時（JST）：2026-12-20T01:43:09.143+09:00。分析対象はGoogle住宅滞在時間の基準期比（％変化）の都道府県・週パネル5,828行（固定版Git Blob `4f34a76126d33fa64cb9dce28f7b64b469dde5b1`）。M09（県・週固定効果、県クラスタCR1標準誤差、前週人口10万人当たり陽性報告数共変量）を既存Python再現コードとは**別のJavaScript数値実装**で再計算し、2020年の法定解除日上限/下限および2021年9月の報告方式変更前後を一括検証した。**新たな手法や因果モデルを追加していない。**
 
数値（係数は緊急事態宣言／重点措置の順、単位はいずれも指定日数7日分につきGoogle住宅滞在指標のパーセントポイント変化との調整後関連）：
|条件|n県週|週数|緊急事態宣言係数 (SE)|重点措置係数 (SE)|
|---|---:|---:|---:|---:|
|当初モデル・解除日幅47行を除外|5,773|123|1.948449 (0.161365)|0.726203 (0.075048)|
|解除日を下限としてすべて投入|5,781|123|1.934972 (0.156533)|0.715673 (0.073750)|
|解除日を上限としてすべて投入|5,781|123|1.951717 (0.158522)|0.719984 (0.074190)|
|2021-09-13より前（～9月6日開始週）|3,235|69|1.401100 (0.181932)|0.682947 (0.111398)|
|2021-09-13より後（9月20日開始週～）|2,491|53|2.074092 (0.167974)|0.437717 (0.136762)|

2020年解除日上下幅が存在する**47県週**のうち、元のモデルに新たに入るのは**8県週**だけ（残り39県週は前週感染報告率が欠測のため未投入）。下限／上限でも係数の大きさと正の符号はおおむね維持。国の2020年解除法的境界の判定自体は未確定であり感度分析は法的な指定日数の確証ではない。
2021年9月13日開始週**47県週は両区分から除外**。計5,726県週=3,235+2,491。政策指定の前後比較ではなく、変化する感染報告定義の代理共変量を跨がないための**データ定義区分の感度分析**。前後の推定係数は異なり、時期とともに変化するワクチン接種、変異株、政策と季節性・感染状況など多くの要因も変わるため、その差をHER-SYS移行の**因果効果とみなしてはいけない**。クラスタSEのみで共通全国ショック・空間依存への完全な対処を保証しない。両区間で正の符号を維持したからといって因果推論完了とはいえない。

**再現性の実体を前進**：既存の `scripts/reproduce_h01_e01.py`（新Blob `ed107e7824484b02c2d9876e916baa9a60b3f997`、Commit `aedc66ba24601cd0699edce9e42ee142694f663a`）に、独立計算で確定した報告制度前後のサンプル件数・係数・県クラスタSEを固定した二分割全件再現テストを**追記**。既存の厳格モデル・解除境界上下・イベント再現検査は削除していない。GitHub Actions `.github/workflows/h01-e01-reproduction.yml` は当該コード変更で自動起動する。CI結果を確認してからCI成功を主張する。

研究判定：**E01数値分析＝完了（既存）、上限下限感度＝独立再現PASS、報告定義区分の推定＝独立実装計算済み、正式論文採用＝HOLD**。Google住宅滞在は自宅滞在時間の基準比であり、マスク・手洗い・自己申告予防行動ではない。政策0の2020/2022年度の政府公示完結・原本バイト保全、原典利用条件、年度/地域比較可能性、Notion日本時間同期は未完。M02/M08/M10/M11/M12など適格な比較設計を欠く手法は論文に載せない。E02/H02は停止のまま。新規管理台帳は作成しない。



## H01-E01 混合指定52週の政策0候補1,564県週を政府資料で一括照合・CI復旧
記録日時JST：2026-12-20T01:46:55.562+09:00。直前のH01-E01感度分析・古い原典HOLDを再監査することなく、**国の緊急事態宣言・重点措置いずれかに指定された県が存在する52週**の「その県は両制度とも指定されない」との**非指定候補1,564県週を既存政府資料と独立に一括再照合**。これは地方独自の外出要請や感染対策の不存在を意味しない。

- **2020年5月11～25日開始の3週・非指定81県週：81/81一致**。既存政府解除履歴 `data/audits/DOT-AUD-20261211-43_P01_2020_TRANSITIONS_RESULT.json` の解除決定日（5/14の39県、5/21の3府県、5/25の残り5都道県）と各県の週開始日を比較。5/18開始週は39県、5/25開始週は42県が解除決定日より**後**に始まるため、その週は国の緊急事態宣言指定0と確定できる。週の途中の解除日は日数上限下限の不確実性を維持する。既存の首相官邸公式資料 `https://www.kantei.go.jp/jp/singi/novel_coronavirus/th_siryou/kihon_h_0525.pdf#page=3` および内閣府の白書 `https://www8.cao.go.jp/shougai/whitepaper/r02hakusho/zenbun/hosyo_03.html`。
- **2021年1～9月・非指定1,198県週：1,198/1,198一致**。前段階 `h01_e01_2021_all_mixed_policy_official_bulk_replay_20261220` の内閣府全都道府県政策史（岐阜県の欠落は厚労省原文で補正）を再利用。**追加の再調査なし**。
- **2022年1月3日～3月21日開始の12週・非指定285県週：285/285一致**。内閣府『地域の経済2022』付図2-1（2022年47県のまん延防止等重点措置指定期間一覧、印字p.106）`https://www5.cao.go.jp/j-j/cr/cr22/pdf/chr22_4-1.pdf#page=5`を**V7と別に47県分転記**し、週内7日間の指定日数を直接算出。36県に指定あり、11県に指定なし。47×12=564県週の4制度日数セル（緊急宣言上下0・重点上下）を照合し、**564/564一致、指定あり279・指定なし285、不一致0**。月ごと：1月235県週（ゼロ144）、2月188（ゼロ54）、3月141（ゼロ87）。Web PDF本文テキストで表を取得したがページスクリーンショット機能はエラーであり、**PDFページ画像による二重照合は未実施**。政府付図は公示原本すべてのバイト取得ではない。
- **合計：52週×47県=2,444県週**。少なくとも一方の国制度指定=880県週、両方指定なし=**1,564県週（81+1,198+285）**。非指定候補と政府の列挙区域資料に差異0。以前の引継ぎ中の「2020・2022混合指定週366県週の未検証」は**旧情報として失効**する。**全国のどの県も指定なし72週×47県=3,384県週**は別証明であり、完全な全国の宣言履歴からの欠落証拠が必要。2020年5月11日開始週の47県の解除日に1日の幅があることは残るが、モデルの下限・上限感度では主要係数ほぼ不変。
- **分析コードのGitHub CI復旧**：`scripts/reproduce_h01_e01.py`での新たな2021-09-13前後の再現部分が、元スクリプトのイベント処理ループで変数`a`が上書きされたことにより一度失敗（Run 50512578274、`TypeError: string indices must be integers`）。追加コードを`rows`から`valid(r)`で選び直すよう修正（Commit `2bde80dc50d916fd795a1ce67fad608bf7658629`、Blob `7eb3d00e0c80ec356f382ee5592b999dc235bd1e`）、次の**Actions Run 50512764690はsuccess**。旧モデル・解除日上下・2021年報告方式別の再現を一つの既存Pythonファイルに維持。独立JavaScript回帰とPythonの固定係数照合が成立。CI成功は統計的識別の成立ではない。
- **判定**：E01は数値解析・重要原典一致・混合指定52週の政府指定有無・コード再現は前進。まだ**E01正式論文採用HOLD**（全国一律に非指定だった72週の完全履歴証明、政策原典版・利用権等の第10章残余、Google自宅滞在は直接予防行動ではない、2021-09の報告方法変更区分・地域共通ショックへの対応）。E02・H02は停止。新規台帳なし、記録は既存`management/ETHICS_PROGRESS_CHECKPOINT_20261217.json`内`h01_e01_all_mixed_week_negative_reconciliation_and_ci_20261220`。次は同じ52週を監査せず、**残る72週（3,384県週）の全国レベル非指定を一括確認**すれば政策0の欠損ゲートを集中処理できる。
