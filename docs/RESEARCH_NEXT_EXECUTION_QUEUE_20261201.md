# 研究・データ取得作業キュー（A01資料監査の一区切り後）

記録日時（日本時間）：2026-12-01T12:08:07+09:00

## 最上位拘束条件
- 最上位：`docs/RESEARCH_DATA_ACQUISITION_EXPANDED_PLAN_20261129.md`。既存MASTER計画より優先。
- 研究目的：パンデミック時の医療倫理問題を抽出し、疫学・政策との関係を検討し、倫理評価を伴う改善指標を示す。
- 原則公開資料・GitHub正本。**行政機関への直接照会を行わない**。
- **ユーザーの明示指示があるまで統計分析を再開しない**。取得、一次資料検証、原典対応、データ辞書整備に限定。
- A01の2024年度週報については`docs/A01_PUBLIC_SOURCES_ONLY_CLOSEOUT_20261201.md`を遵守し、別記様式/週次出動原表の欠落は既知の研究制約とする。

## 優先順位（計画の「取得順」に従う）
| 順 | ID | 直近で完遂すべき非分析作業 | 参照元・未解決条件 |
|---:|---|---|---|
| 1 | P01 | OxCGRTの4指数・個別政策の公式原ファイルと方法・対象単位をGitHub内で棚卸しし、未取得は原本を取得する | Oxford OxCGRT；国・地域別の適用範囲が異なる |
| 2 | P02 | 公的・公開人流、交通、在宅勤務、遵守調査の既存原本／公開URLの調査と保存 | Google Mobility、国交省、一次調査 |
| 3 | P03 | 指定一次研究の効果量・CI・期間・対照群・バイアス記述を抽出し、観測統計と区別 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9167861/ |
| 4 | C02/C04/C05 | 月次・四半期の雇用、企業倒産/休廃業、家計・消費の公的原表を特定し、既存原本と重複しない取得 | 労働力調査、東京商工リサーチ等、家計調査 |
| 5 | H01/H02/C01/H03 | 死亡・精神保健・不登校/教育・視力について最細公表粒度と2017–19基準の可用性を検証し原典登録 | 人口動態、NDB研究、文科省学校保健統計 |
| 6 | E00/A02/A03/A04/A05 | 既存の検証済み原本を再利用し、不足表や既存未解決コード・時点の監査 | 重症E00、病院報告A02、NDB/がんA03、ICU/G-MIS A04、人口等A05 |
| 7 | B01–B03/C03他 | 倫理的問題を抽出する一次文献・現場調査、配分指針と実施証拠の区別、支援制度原典 | 最上位研究のStage1目的との対応を維持 |

## 次ターンの実作業
**P01の既存ファイル監査と一次データ取得から開始。** 最初にGithub内P01の全原本・既存取得記録・指標定義を探索し、重複取得せず不足原本だけを追加する。原データは取得日JST・出典URL・SHA256・使用条件を記録し、既存統計系列の分析や政策効果の推定は行わない。

## 研究進捗の管理方法
- 完了した監査と分析採用を必ず区別（`source_verified`, `definition_verified`, `conditional`, `hold`, `excluded` など）。
- 公開資料で確かめられない事象を「不存在」と断定しない。問い合わせを手段に加えない。
- 指標の取得不足は他指標の作業を止める理由としない。
- 毎回、GitHub `main`の成果物を読み戻して件数・ステータスを確認する。
- 新成果には**記録日時（日本時間）**と原資料URLを添える。

## 関連する研究資料
- `docs/RESEARCH_PLAN_AUTHORITY.md`
- `docs/RESEARCH_DATA_ACQUISITION_EXPANDED_PLAN_20261129.md`
- `docs/RESEARCH_DATA_ACQUISITION_MASTER_PLAN_20261129.md`（上位計画に矛盾しない範囲）
- `docs/DATA_ACQUISITION_COMPLETION_GATE_20261129.md`
- `docs/A01_PUBLIC_SOURCES_ONLY_CLOSEOUT_20261201.md`


---

## P01着手後の実績追記（日本時間：2026-12-01T12:10:40+09:00）

- GitHub内既存政策データの棚卸し：`docs/P01_EXISTING_SOURCE_INVENTORY_AND_NEXT_AUDIT_20261201.md`。
- GitHub Actionsで保存済みOxCGRT全国4指数とcompact national原表を再照合：2020–2022年の1096日 × 4指数 = **4384セルすべて一致**。日付重複0、56列の原データ構造を確認。
- 4指数日次CSVは1155日（2020-01-01～2023-02-28）で各指数の2023年欠測59日を保持し、補間なし。
- 原本2ファイルのSHA256とライセンス記録確認。新規データのダウンロード・数値解析・採用ステータス変更なし。
- 結果：`docs/P01_OXCGRT_EXISTING_ARCHIVE_RECHECK_20261201.md`、`data/metadata/p01/p01_oxcgrt_existing_archive_recheck_20261201.json`。
- 成功したGitHub Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46566505643 。

**次に実行する作業は、P01の未完了な政策項目の意味論的監査・国内政策の法的適用範囲の原典調査、次いでP02の既存人流・遵守データの棚卸し。** P01の既存指数を再取得しない。行政照会なし・統計分析停止を維持。


---

## 2026-12-01 P01項目の意味論・P02既存データ棚卸し（日本時間：2026-12-01T12:16:25+09:00）
- **P01**：OxCGRT公式コードブック（2023-06技術付録）に照らし、既存NAT_TOTAL 1096日×56列の値域・欠測を検証。16序数項目と10ワクチンV項目の**計26項目すべて整合**、12フラグに0/1以外の値なし。
- C1–C7/H1/H6/H8の地域フラグとE1（対象雇用部門）、H7（費用負担）の各フラグを区別。政策コードは法的強制力・実施状況・因果効果ではない。
- P01ワークフロー： https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46567060465 （成功）。初期の検証コード構文不備による失敗は修正して実行済み。原CSVと採用台帳は変更なし。
- P01監査報告：`docs/P01_OXCGRT_CODEBOOK_SEMANTIC_BOUNDARY_20261201.md`、JSON：`data/metadata/p01/p01_oxcgrt_codebook_semantic_boundary_20261201.json`。
- **P02**：GitHub全パス棚卸しで人流原データ本体は確認できず。Watanabe–Yabu Figshare v1の取得記録・ハッシュ・Drive保管は既存、遠隔コピーのバイナリ独立検証は未了。Google MobilityはGoogle ToSのため生データ再配布保留。
- P02資料一覧：`data/metadata/p02/p02_source_and_rights_inventory_20261201.csv`（6候補）、`docs/P02_MOBILITY_SOURCES_AND_REUSE_GATE_20261201.md`。
- **次工程**：P02原本の実物・利用条件を公開資料の範囲で確認し、P03の一次研究の推定値/観測値・対象期間/比較群を分離して記録。行政照会なし・統計分析停止。


---

## P02原本取得とP03一次論文照合（日本時間：2026-12-01T12:22:22+09:00）

### P02：Figshare v1原本の保全とスキーマ検査
- 著者論文が引用する **Figshare v1** を、既存取得スクリプトにより元のバージョン指定のまま再取得。GitHub内 `data/behavior/raw/covid19_japan.xlsx` に保存済み。
- 原本：731879 bytes、SHA256 `d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61`。照合一致。
- `covid19_japan` シート：20列、47都道府県×175日（2020-01-06〜2020-06-28）、**8225データ行**。都道府県・日付ペアの重複0、欠けた日・都道府県0、ID対応異常0。
- 取得Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46567528808（成功）、構造監査Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46567869706（成功）。
- 記録：`docs/P02_FIGSHARE_V1_ORIGINAL_RETRIEVAL_20261201.md`、`docs/P02_FIGSHARE_V1_SOURCE_SCHEMA_CHECK_20261201.md`、`data/metadata/p02/p02_figshare_v1_schema_integrity_20261201.json`。
- 過去のGitHub未保存状態を記したP02台帳・説明は、原本保全済み状態に更新。保管済み外部Driveの独立ハッシュ検証とは区別。
- Google Mobility原データのGitHub再配布は利用条件の最終判断まで行わない。政策ダミーの意味論的対応と `stayhome` の単位定義は追加確認が必要。

### P03：公表された4研究の方法・対象・効果量を根拠別に登録
- 4論文の一次資料：Watanabe・Yabu（2021、基地局・外出抑制）、Okamoto（2022、Google Mobility・中断時系列）、2022年の県別DID、Watanabe・Yabu（2021、年齢別DoCoMoデータ）。
- 2件の公開推定値を単位とともに記録：Watanabe・Yabuの緊急事態宣言による外出割合変化 **-8.5%（相対値、CI未照合）**、Okamotoの小売・娯楽移動 **-7.94百分率ポイント（95%CI -8.77〜-7.12）**。
- その他の研究について公表研究本文の定義・比較群・原データと推定結果を区別。効果量不明のセルを推測で埋めない。
- 取得記録：`data/metadata/p03/p03_japan_policy_effect_primary_papers_20261201.csv`（4件）、`docs/P03_PRIMARY_STUDY_EVIDENCE_REGISTER_20261201.md`。
- すべて論文掲載の推定値を転記・整理したものであり、本研究による効果推定・相関計算・統計解析ではない。

### 次のタスク
1. **P02**：Figshare原本の `stayhome`、20列の定義・処理・政策ダミーの意味を論文の方法節・READMEと照合する。
2. **P03**：DID論文の各比較値・統計量・CI・検証条件の原表照合と、文献間の重複データ利用の評価を続ける。
3. **C02/C04/C05**：公的な雇用・企業・家計データの保存原本を先に棚卸しし、上位計画の不足部分へ進む。
4. 行政機関への照会・統計分析は実施しない。取得した著者原本と既存の分析採用ゲートを改変しない。


---

## P02・P03原著の定義ゲートとC02/C04/C05再整理（日本時間：2026-12-01T12:26:37+09:00）

- **P02**：Figshare原本20列について、DoCoMo外出減少率`stayhome`の2020-01-06～01-31基準、政策実施ダミーと公表アナウンスダミーの違い、感染者数の平滑化と`arcsinh`の未確定性、`rain`原列と論文の0/1 Rain dummyとの区別を記録。列別台帳 `data/metadata/p02/p02_figshare_v1_field_definition_register_20261201.csv`。
- **P03**：Nakamotoほか2022のDIDは東京が実際のTable2比較組から除外される。神奈川・千葉・埼玉×大阪・愛知・兵庫・福岡＝**12組**の掲載推定百分率と95%CI・p値を別表に転記。資料 `data/metadata/p03/p03_nakamoto_2022_did_table2_20261201.csv` 。PDF画面スクリーンショットは403で未確認、比率の意味論も保留。
- **C02/C05**：既存の労働力調査、家計調査、CPI原本を再利用し、版・定義・人口分母の採用可否を優先確認。7系列の棚卸し `data/metadata/consolidation/c02_c04_c05_source_status_20261201.csv`。
- **C04**：中小企業庁の倒産状況（TSR原集計）、東京都の年別月次Excel、内閣府の倒産と休廃業の定義比較、統計局FAQ、TSR原著を確認。候補台帳 `data/metadata/c04/c04_public_source_candidates_20261201.csv` 。直接の原ファイル取得は未実施。
- 次工程：**C04全国月次倒産原表の具体的なファイルURL・版・利用権利を確認し、原本取得**。P03のPDF画像独立照合とP02ダミーコードは未確定のまま記録し、無条件採用を行わない。行政照会なし、独自統計分析停止。


---

## C04全国倒産・休廃業：官公庁原表確認、年次・月次集計保全（日本時間：2026-12-01T12:37:06+09:00）

- **公式出典を直接確認**：中小企業庁「倒産の状況」と、2025年版中小企業白書第1-1-60/61/62図の原Excel4件。公開ページ・HTMLリンクを取得し、各原Excelのサイズ、SHA256、ZIP CRCとシート構造を照合。
- **年次2017～2024**：東京商工リサーチ倒産8セル・帝国データバンク休廃業解散8セル、計16件を元Excelの座標・SHA256付きで保存。`data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.csv`。
- **月次2022～2024**：中小企業庁の月次原本の再取得で一時HTTP403。代替として2025白書第1-1-61図の従業員規模別6区分×36か月の原セルを読み、区分合計を毎月の倒産件数として**復元**。2022、2023、2024の各年12か月合計は別の年次原表と全件一致。不一致0。`data/metadata/c04/c04_2022_2024_monthly_bankruptcy_original_cells_20261201.csv`。
- 公式原Excelを公開リポジトリにそのまま転載することは民間第三者データの利用条件未確定により**保留**。出典URL・SHA256・セル座標・作成コードを保管。数値の出典監査は済みだが研究の正式採用や統計分析ではない。
- 原本4ファイル照合GitHub Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46569088880 、年次転記：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46569322129 、月次復元成功：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46569650238 。HTTP403の最初の月次試行失敗：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46569478582 は履歴に保持。
- **未解決の取得**：2017～2021年の全国月次倒産・2017～2024年の休廃業解散の月次原表、民間集計の第三者再配布権限、業種別時系列の仕様。2017～2021の月次を0/欠測値に置き換えない。
- 次工程はこれらの未取得資料の公開原本探索、または上位計画のH01/H02/C01/H03へ移行。行政機関への照会を行わず、本研究独自の統計分析は引き続き停止。


---

## C04 2017–2024全国月次倒産96か月を原表から補完（日本時間：2026-12-01T12:44:05+09:00）

- **原出典**：一般財団法人企業共済協会『月次集計時系列・負債規模別倒産件数』（1979～2025を掲載） https://ri.bmaa.jp/home/tosan/datasheets 。原データ `QM_111_負債規模別倒産件数.xlsx` の配布ファイルから2017-01～2024-12の96か月、原Excel SHA256・行座標・7負債区分を取得・照合。
- 同協会の月次小計には**負債1,000万円未満の倒産**も含まれ、TSRの全国倒産件数（1,000万円以上）と一致しない。そこで公表6区分（1,000万円以上）の値をそのまま合計した原表対応96行を別系列として保存。
- **2022～2024の36/36か月**は、中小企業庁白書の従業員規模別6区分から復元した月次原資料と全件一致。**2017～2024の暦年8年のうち7年**は白書の年次値と一致。**2019年だけBMAA 8,384 vs 白書 8,383の1件差**。異なる発表版・定義の差の根拠が判明するまで修正しない。
- GitHubの監査原本：`data/metadata/c04/c04_bmaa_2017_2024_96month_debt_threshold_source_cells_20261201.csv`、`data/metadata/c04/c04_bmaa_2017_2024_96month_debt_threshold_audit_20261201.json`、`docs/C04_BMAA_96MONTH_THRESHOLD_RECONCILIATION_20261201.md`。
- 96か月の転記ワークフロー：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46570429288 （成功）。外部公表原本のハッシュ等の事前点検：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46570224783 （成功）。
- **C04年次休廃業・解散**の2017～2024分は既存資料で確認済みだが、月次系列は未発見。月次倒産とは別系列として保留する。元Excel著作物の全面再配布も第三者の利用条件確定まで行わない。
- **次優先領域はH01（全死因死亡・超過死亡）**とH02（精神保健）。H01について厚生労働省人口動態統計確定数の月別死亡表と国立健康危機管理研究機構の超過死亡ページを一次資料として登録。国が公表する推定値と実測の死亡者数を別指標として扱い、過剰死亡の本研究独自推定は行わない。


---

## H01全死因死亡原CSV取得・月次96件の原表照合、H02着手（日本時間：2026-12-01T12:52:06+09:00）
- H01のe-Stat死亡上巻5-4表の**2025年報告版**公式CSV（6,090バイト、CP932、SHA256 `282c778f438725ade2170ff290584b5f53365ee3ad02d5bc0fbfabfc26c44d40`）をAPIキー不要の配布経路で取得、GitHubへ原バイトを保存。
- 2017～2024暦年の**全国全死因死亡数・死亡月別96行**を同じ公式原表から転記。8年の各月12セル合計と当該年の年計が**8/8年一致**、重複・欠落0。人口千対死亡率は別の指標として除外。原資料の公表改訂履歴（2017再集計脚注、2026年11月の5-3表訂正）を区別。
- 出典： https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040502537&fileKind=1 。検証：`docs/H01_CONFIRMED_ALLCAUSE_2017_2024_96MONTH_SOURCE_AUDIT_20261201.md`、`data/metadata/h01/h01_estat_confirmed_allcause_2017_2024_monthly_20261201.csv`、`data/metadata/h01/h01_estat_confirmed_allcause_2017_2024_monthly_20261201.json`。Actions取得：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46571146685 、96セル監査：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46571401407 （双方成功）。
- **H02**：厚労省自殺統計・人口動態統計の計上日時、対象国籍・居住地の違いと、**2022年1月原票改定・2023年4月暫定値化**を一次出典で確認。6指標候補の台帳を作成：`data/metadata/h02/h02_primary_sources_and_definition_gates_20261201.csv`、`docs/H02_MENTAL_HEALTH_SUICIDE_SOURCE_REGISTRY_20261201.md`。
- **次工程**：H02の警察庁・厚生労働省の年別確定自殺月次数（2017～2024）の原ファイルの取得。H01のCOVID原因死亡やJIHS超過死亡の公表推定値は別系列として後続取得。本研究独自の超過死亡推定・政策相関・回帰は実施しない。行政機関への照会なし。


---

## H02警察庁自殺統計96か月の公式原表監査・訂正告知4件監査（日本時間：2026-12-01T13:03:53+09:00）

- 公式一次PDF3件をSHA256検証・保存。2017/18年のMHLW図表元データと、2019～2024年を含むNPA2024年年報の月別総数から**全国2017-01～2024-12の96か月**を原表位置付き転記。
- 年次確定数の照合は **8/8年一致**。2017年の公表版相互比較 **12/12月一致**、2024年男性・女性の総数一致 **12/12月**。欠測・重複0。ファイル：`data/metadata/h02/h02_npa_confirmed_monthly_suicides_2017_2024_20261201.csv`。
- 政府公開の過年度訂正通知4件（2023/03/14、2024/02/22、2024/12/13、2024/12/27）の公式PDFとSHAをGitHub保存し、各通知の対象が全国月次総数ではないことを確認。他の訂正や系列上の制約が完全に解消されたとは主張しない。
- 取得・監査GitHub Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46572393181 、https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46572574034 、https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46572887171 （すべて成功）。
- H02の次工程：**K6心理的苦痛（国民生活基礎調査の大規模調査）と精神疾患患者調査の2017/2020/2023を原典から表ID指定して取得**。自殺確定数と精神症状尺度・医療機関の患者推計を独立の指標として保全。
- 上位計画に従いH03（視力・学校保健）とC01（教育・不登校）の原表取得も並行。行政照会・新しい統計分析なし。


---

## H02（K6・患者調査）完了工程、H03学校保健の原本取得・C01着手（JST 2026-12-01T13:23:02+09:00）
- H02 K6：公式e-Statの2019（点数ごと）・2022（四階級）2原CSVを原バイトで保管しSHA256検証。2019年の0～24点を2022の4公表階級と対応させる8セルのソース変換台帳を保存。**原表整合性検査であり観測年をまたぐ統計分析なし**。
- H02 患者調査：2023年版の全国長期表・精神科病院限定表の2原CSVを保管。長期表から2017・2020・2023年の精神及び行動の障害と3再掲分類の**36原表セル**を取得、総数と入外内訳12組一致（丸め許容）。
- H03：学校保健統計2025年度Excel原本を267,574 bytes、SHA256 `d9c4f95134f7db4e290653956feedefb085c561a2b32909aa256adc58e961684`でGitHub原バイト保存。**12シート×2017～2024の年軸96件を省略和暦を復元して確認**。裸眼視力・矯正者・非矯正者の出典数値と分母定義の精査は次段階。
- C01不登校：文科省の2017～2024年度を含む年次公表の公式一覧と調査定義・改訂ページを出典登録。**原本未取得**。
- 詳細：`docs/H02_NON_SUICIDE_SOURCE_PRIORITIES_20261201.md`、`docs/H03_C01_PUBLIC_SOURCE_BOUNDS_20261201.md`、`data/metadata/h03/h03_c01_official_source_candidate_registry_20261201.csv`。
- 次優先工程：C01の2017～2024年度不登校原本の取得・統計表ID・件数/定義ゲートとH03裸眼視力の年度別・学校種別セルを抽出。行政への照会なし・統計分析を行わない。


---

## H03全国学校保健・視力区分原表1,248セルの監査（日本時間：2026-12-01T13:27:20+09:00）
- 2025年度版学校保健統計のExcel原本（SHA256 `d9c4f95134f7db4e290653956feedefb085c561a2b32909aa256adc58e961684`）から、2017～2024年度×12学校種・性別シート×裸眼視力13区分＝**1,248セル**を元の百分率・セル座標付きで取得・保存。
- 12シートの年度軸（平成29・30、令和元～6）の96行位置を検証。裸眼視力1.0未満の原表総数と3階級内訳の**96組を丸め許容範囲内ですべて照合**。元の欠測・マーカーは0件。
- CSV `data/metadata/h03/h03_mext_2017_2024_vision_original_cells_20261201.csv`、監査 `data/metadata/h03/h03_mext_2017_2024_vision_original_cells_20261201.json`、報告 `docs/H03_MEXT_VISION_2017_2024_1248_CELL_AUDIT_20261201.md`。
- Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46575762136（成功）。
- 品質保留：**2020年度健診条件・統計表の分母・矯正者の分類**。裸眼視力低下を近視医学診断または休校政策の影響と断定しない。
- **C01次工程**：文科省の2017～2024年度不登校年報の原ファイルを年度ごとに取得、定義・表章学校種・30日以上の扱いと公表訂正履歴を別々に監査。行政機関への照会・統計分析なし。


---

## C01：文科省2017～2024年度の不登校原本8件・訂正原本9件取得、2024年度原セル照合（JST 2026-12-01T13:39:56+09:00）

- 公式年度別原PDF8件をSHA256・頁数付きで取得・保存、GitHub Actions https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46576255026 成功。
- 同調査の公式正誤表9件を出典・改訂日・SHA256で保全、GitHub Actions https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46576629897 成功。特に2018/2019年度の訂正は不登校・長期欠席のキーワードを含むため、2017～2023原本数値の無条件統合は禁止。
- e-Stat2024年度3原Excel`000040366333`、`000040366338`、`000040366344`を保全。`000040366338`はグラフ専用で通常セルには数値がなく、原数値転記元として不適。
- **2024年度の小学校137,704、中学校216,266、全国計353,970人**を原表の欠席期間区分別セルから照合し、47都道府県の中学校長期欠席理由別値を保存。全国の理由別・学校設置者別合計は全件一致。報告 `docs/C01_FY2024_SCHOOL_PREFECTURE_OFFICIAL_COUNT_RECONCILIATION_20261201.md`、検証 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46577206352 成功。
- **次**：2017～2023年度の更新済み年度表と2017～2024正誤表の該当数値を表単位で確認、2024年度高校の欠席・不登校公式Excel原表を追加取得、30日以上の扱い/2020年度の分類変更・分母を定義クロスウォークにまとめる。
- 研究における政策効果の統計分析はユーザーの再開指示まで停止。行政機関へ照会しない。

---

## C01：2022年度の学校基本調査と不登校調査の設置者別分母を直接照合（JST 2026-12-01T18:45:08+09:00）
- 2022年度学校基本調査のe-Stat原Excel **8表**（義務教育学校国立7・私立9、小学校48、中学校75、義務教育学校102、高校135、中等教育学校前期181・後期185）の出典IDと原本SHA256を保全した。
- 元の不登校調査在籍人数に対し、小学校・中学校それぞれ全国計／国立／公立／私立の**8/8設置者×学校種の構成要素をすべて独立原Excelセルで検証済み**。高校は別途4/4設置者照合済み。
- 義務教育学校の国立2,261／1,521（前期／後期）、公立42,963／20,826、私立159／69を、表7・9の47都道府県原表と表102原表で確認。47都道府県×国立・私立＝94原表行を保存。
- 404検証・不一致0。結果：`data/metadata/c01/c01_fy2022_compulsory_national_private_7_9_direct_prefecture_source_reconciliation_20261201.json`、原セル：`data/metadata/c01/c01_fy2022_compulsory_national_private_47pref_grade_original_cells_20261201.csv`。Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46619269790
- 次工程：同じ範囲照合を2017～2021・2023～2024年度へ拡張。2020～2022年度の「長期欠席30日」の集計定義が前後と異なる点を明記し、**独自統計・時系列比較・政策因果分析を継続HOLD**。行政照会は実施しない。

---

## 2026-12-01T19:01:27+09:00 JST：C01 2023・2024年度の学校段階別・設置者別の原本照合が完了

- **2023・2024年度**について、学校基本調査の小学校表48・中学校表75・義務教育学校表102・中等教育学校前期表181（8原Excel）をe-Stat公式一覧とExcel内部表題で照合して原本保全。国立・私立の義務教育学校・学年別原表7・9（4原Excel）も追加した。**原本計12ファイルの出典URLとSHA256**をGitHubに登録。
- 小中学校×国立・公立・私立・全国計×2年度の**16/16区分**の在籍分母を、学校種単独、義務教育学校前期・後期、中等教育学校前期の原セルから直接再構成。義務教育学校の国立・私立について原Excel「全国」シートを設置者別と誤用せず、47都道府県別シートの5行目の学年計を使用。188原表行、追加QA **423件・不一致0**。
- 2023・2024年度の設置者別照合成果：`data/metadata/c01/c01_fy2023_2024_elementary_junior_ownership_school_stage_source_reconciliation_20261201.json`、188行原セル：`data/metadata/c01/c01_fy2023_2024_compulsory_national_private_47pref_grade_original_cells_20261201.csv`。
- 2017～2024年度全体の在籍候補は**8年度×小中×4設置者=64区分**。2022～2024年度の24区分は学校段階・設置者の一次原セル照合済み、**2017～2021年度の40区分は直接段階原表未照合**と明示。独立の品質ゲート **127検証PASS・不一致0**。`data/metadata/c01/c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json`。
- GitHub Actions 成功：[8原本の保全](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46621502259)、[16区分の基礎原セル](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46621646137)、[国立私立の追加原本](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46621896666)、[全8年度の採用ゲート](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46622261413)。
- **次のC01実作業**：2017～2021年度の学校基本調査における小学校・中学校・義務教育学校（1～6年／7～9年）・中等教育学校前期の国公私立別一次原Excelを年度ごとに取得し、40区分の原セル照合を進める。各原Excelの正式な表IDとA1表題の検証を行い、都道府県分割の国立・私立値と全設置者合計を混同しない。
- 2020～2022年度の長期欠席30日判定基準の変更は継続**HOLD**。取得済みデータを年度横断の率・因果・政策効果分析には用いない。行政機関への直接照会は実施しない。
