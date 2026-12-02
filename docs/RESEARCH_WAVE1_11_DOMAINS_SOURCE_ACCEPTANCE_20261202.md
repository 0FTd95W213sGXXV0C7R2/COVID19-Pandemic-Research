# 第1優先：11研究領域の原資料受入条件と公開根拠

初回更新：2026-12-02T14:53:35+09:00、H03期間更新：2026-12-02T15:01:40+09:00（日本時間）

基準：[27領域研究計画](../README.md)・[27領域全体進捗](RESEARCH_27_AREAS_RECONSTRUCTED_STATUS_20261202.md)。今回の判定は原資料の存在と分析前の受入条件であり、全系列の取得完了や統計解析の正式採用ではない。

## 今回新たに確認した重要な公的定義

1. **H03：2020～2023年度は年度間比較HOLD**。[文部科学省・令和2年度学校保健統計の公表資料（2021年7月28日）](https://www.mext.go.jp/content/20210728-mxt_chousa01-000013187_1.pdf)によると、通常4月1日～6月30日に行う健診は感染症の影響で2020年4月1日～2021年3月31日に延長された。文科省は従来年度の数値と単純比較できないと明記。既存1248原セルを再計算・補正せず時間比較ゲートに反映。[2026年学校保健統計調査手引](https://www.mext.go.jp/content/20260312-mxt_chousa01-000048046_1.pdf)の記載は、さらに2020～2023年度の[年度別文部科学省確定値資料と2024年度の通常期間復帰](H03_MEXT_SURVEY_PERIOD_COMPARABILITY_2017_2024_20261202.md)で確証。
2. **C02：原数値と季節調整値の区別**。[統計局・労働力調査Q&A](https://www.stat.go.jp/data/roudou/qa-1.html)の公式定義を確認。現在のQ&Aは2017～24年の調査改訂をすべて遡って説明した証拠ではない。休業者と失業者も別概念。
3. **P01：指数ごとに政策測定範囲が異なる**。[OxCGRT公式コードブック](https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md)にGovernment Response、Containment and Health、Stringency、Economic Supportの指数が掲載。全国指数を自治体の法的拘束力や政策遵守率に置き換えない。

## 11領域の条件付き出典台帳

|領域|分野|受入ステータス|保留・限定条件|
|---|---|---|---|
|P01|政策強度|`INDEX_COMPOSITION_VERIFIED_APPLICATION_HOLD`|OxCGRT4指数の構成9/16/14/2項目を公式コードブックで確認。2023年59日全指数欠測、NAT_TOTALの自治体適用・遵守は未確証|
|P02|行動変容・政策遵守|`ORIGINAL_20_COLUMNS_MATCH_MAPPING_HOLD`|Figshare v1原列20/20の名前一致、原著でstayhome概念確認。政策イベント／変換など17列の意味はHOLD|
|P03|政策効果|`PUBLISHED_EFFECTS_ONLY`|原著4研究の推定値は掲載証拠。Nakamoto 12組・東京都除外、推定尺度の留保|
|E00|感染状況・疫学|`SOURCE_SERIES_PRESENT_GATE_HOLD`|報告日/発生日、重症・病床使用率、旧Rt/EpiForecasts再構成Rt、波W09の終了が非同値|
|C02|雇用・労働|`SOURCE_CELL_PASS_METHOD_HOLD`|885+657行の原表照合記録、丸括弧・山括弧の表示形式や過去標本設計の留保|
|C04|企業活動・倒産・産業別影響|`SOURCE_CELL_PASS_YEAR_2019_HOLD`|負債1,000万円以上に揃えた月次96か月、2019年BMAA8384と白書8383の差1件|
|C05|家計・貧困・マクロ経済|`SOURCE_BYTES_PASS_UNITS_HOLD`|家計の原CSVハッシュ照合済みだが185+703+690行は金額以外の世帯属性も含む|
|H01|死亡・疾病負担|`ORIGINAL_MONTHS_PASS_MODEL_HOLD`|2017～2024全国全死因死亡96か月、年計8/8確認済み。超過死亡ではない|
|H02|精神保健・心理的影響|`INCOMPATIBLE_TEMPORAL_GRAINS`|月次自殺統計と患者調査2017/2020/2023三波・36原セルは測定対象が異なる|
|C01|教育・学力|`PUBLISHED_AGGREGATES_ONLY`|A/S/Pの個人日数・30日境界の実人数は公表集計から特定不能。問い合わせ草案は未送信|
|H03|児童・生徒の身体的健康|`HARD_COMPARABILITY_HOLD_FY2020_2023`|2020～23年度の健診期日（4月1日～翌年3月31日）と2024年度の通常期（4～6月）復帰を年度別文科省確報で確認。2017～19年度・2024年度は各年公式確報で4～6月、2020～23年度は翌年3月末までと確認。原セル1248点は保持|

## 次の非解析工程

- H03：[年度別健診調査期間と7つの比較ゲート](H03_MEXT_SURVEY_PERIOD_COMPARABILITY_2017_2024_20261202.md)を確定。2017～19も年度別の出典を確認済み。次は標本構成の測定不変性と2020～23の実測日分布不明を区別して保存する（最終確認2026-12-02T15:04:36+09:00 JST）。
- P01/P02：[OxCGRT4指数の構成とFigshare20原列の一次資料対照](docs/P01_P02_ORIGINAL_COLUMN_SOURCE_DEFINITION_GATE_20261202.md)を完了（2026-12-02T15:18:20+09:00 JST）。政策コードと外出減指標、実際の遵守は別概念として保持。指数59日欠測・P02意味17列HOLD。次は個別政策の地域法令とP02回帰ダミー変数生成定義を特定。
- C02/C05：時系列の原数値/季節調整値、家計単位と世帯属性/支出額の定義を先に監査する。
- C04：2019年の1件差を公開版の違いとして調査するが、どちらかへ合わせる改変はしない。
- E00、P03、H01/H02、C01：公開一次資料のみで成立する記述部分と確認不能な因果・個人識別部分を分離する。

[機械可読JSON](../data/metadata/research_management/wave1_11_domains_source_acceptance_20261202.json)に既存GitHub原資料の参照URLと受入条件を領域別に登録。行政照会・欠測補完・異種データJOIN・統計解析を行わない。

### P01・P02追加照合（日本時間 2026-12-02T15:18:20+09:00）

[監査結果本文](docs/P01_P02_ORIGINAL_COLUMN_SOURCE_DEFINITION_GATE_20261202.md)・[機械可読QA台帳](../data/metadata/research_management/p01_p02_source_column_definition_gate_20261202.json)。**出典原列の定義と構造のみ照合、原データ補正0件、分析0件**。初期の11領域スコープと他領域HOLDは変更なし。

### P01・P02：2020年政府公示と論文内ダミー変数族の追加監査（2026-12-02T15:24:01+09:00 JST）

- [政府発出原文と47県対象区域の6時点監査](docs/P01_P02_2020_OFFICIAL_DECLARATION_SCOPE_AND_PAPER_DUMMY_GATE_20261202.md)を完了。対象数 **7→47→47→8→5→0**（5/4は対象区域を変えない期間延長）、原公示・内閣府白書と照合。2021年以降の全政策適用系列とは混同しない。
- 原著[Watanabe・Yabu 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)により、県別の適用期間、全国共通の発表翌日ステップダミー（開始2・解除3）、休校施行・休校発表が別概念であることを確認。**Excel原列10本への個別対応はHOLD**。
- [追加機械可読台帳](../data/metadata/research_management/p01_p02_2020_official_declaration_dummy_gate_20261202.json)。既存17列の意味論HOLDは継続。原データ不変更、統計解析0件。

### P02：10政策原列のセル一致監査・県別再照合（2026-12-02T15:31:47+09:00 JST）

- [原Excelを全8,225行走査した原著・公示日テンプレート監査](docs/P02_ORIGINAL_POLICY_EVENT_EXACT_TEMPLATE_QA_20261202.md)／[詳細JSON](../data/metadata/p02/p02_original_policy_event_exact_template_audit_20261202.json)。**8/10列が政府資料／原著の県別・全国イベント暦テンプレートに8,225/8,225セル一致**。
- 完全一致した8列：`emerg_start`、`close_start`、`close_starta`、`emerg_start1`、`emerg_start2`、`emerg_end1`、`emerg_end2`、`emerg_end3`。
- `emerg_end`は**京都府の2020-05-15～21の7セル**で政府の宣言対象解除日と不一致（元Excelが早期解除として符号化）。原本改変なし。著者の操作的定義なのか誤差なのか未特定。
- `close_end`の休校終了時点は原著の県別出典との直接照合が未了。2020年4/6、5/7、5/11、5/14、5/18、5/21、5/23、5/25、6/1等に県ごとの値が切り替わるが、休校解除の公式・個別日付とは未照合。
- 著者が原列へ付与した直接のコードブック／再現プログラム未確認のため、**17列の既存意味論保留・P02の正式分析採用HOLDを維持**。観測データ書換0、解析0、因果推定0。

### P02：47都道府県の原Excel学校終了転換日と京都府の公示・原著本文の矛盾（2026-12-02T15:43:20+09:00 JST）

- [47都道府県原列0→1切替日と京都府7セルの監査表](docs/P02_CLOSE_END_47_PREFECTURE_KYOTO_SOURCE_AUDIT_20261202.md)／[機械可読JSON](../data/metadata/p02/p02_close_end_47prefecture_kyoto_20261202.json)を原ExcelSHA-256チェック付きGitHub Actionsで生成。[検証成功](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46826632213)。元原表の全47県×175日＝8,225行の原列だけ読み、47/47県で単調0→1が1回、計1,685セルが1、切替日9種類。
- 原列close_endで最初の1への切替日は2020-04-06～2020-06-01。原著[Watanabe・Yabu (2021)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0252468)Fig.5に記載された最初・最後の日付と一致。ただし47県それぞれの図中変化日、MEXT各学校・設置者の実際の再開日との照合・作者コードブックによる定義確定は未了。短期間の再休校を著者は継続的閉鎖と扱う。
- 京都府emerg_endの5/15～21の7セルは、[京都府の2020-05-21知事会見](https://www.pref.kyoto.jp/koho/kaiken/200521.html)と原著§4.3.2自身が示す同日解除公表に矛盾。他県比較：大阪・兵庫の原列は5/22、東京は5/26に変化。京都のみ原表の実日付が先行。誤記とは断定せず、原本改変0、既存17列意味論HOLD・P01/P02のJOIN禁止・統計解析未実施を維持。

### P02：著者公開元Figshareのv1とv2を公式ファイル全バイトと全セルで検証（JST 2026-12-02T15:52:53+09:00）

- [原著Watanabe・Yabu（2021）](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0252468)Data Availabilityが明記するのは**Figshare v1**、従来GitHubでSHA-256監査していた原Excelが全バイト一致するのは**公式Figshare v2**。ファイルID v1=28140714（730,634バイト）、v2=28166295（731,879バイト）。元ファイルを無断でv1に置換しない。
- 提供元[公式API v1](https://api.figshare.com/v2/articles/14658618/versions/1)/[v2](https://api.figshare.com/v2/articles/14658618/versions/2)のMD5に、GitHub Actionsでダウンロードした各ファイルが完全一致。両版8,225行×20列、`volantary→stayhome`、`infec→infections`、`infec_total→infectons_total`の3列名のみ改名され、**対応する全20列×8,225行の値が完全一致**。
- 京都府の`emerg_end`が2020年5月15日に1になるのは**両版共通**。2020年5月15～21日の7セルが、京都府の5月21日解除発表および原著本文と矛盾する問題は、版変更に起因しない。
- [新規監査報告](P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md)／[詳細JSON](../data/metadata/p02/p02_figshare_version1_vs_version2_cell_provenance_20261202.json)／[v1/v2照合実行成功](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46827900502)。既存`p02_figshare_v1_schema_integrity_20261201.json`というファイル名は過去に付与された名称であり、検査対象の保管原Excelの実体はv2。歴史的ファイルを削除・改名せず、**この新しい出典版台帳を優先する**。
- 原著Fig.5の都道府県別47日付を全て図像検証したわけではない。既存17列意味論HOLD、P01/P02結合禁止、統計解析未許可、原本変更0を継続。

### P02追補：2020年6月1日公立学校全面再開率と原著`close_end`の定義乖離（記録JST 2026-12-02T16:05:29+09:00）

[文科省公式・6月1日12時学校再開状況（6月4日修正版）](https://www.mext.go.jp/content/20200603-mxt_kouhou01-000004520_4.pdf)の県別公立学校8学校種×47県=376セル（原文`－`83セルを欠測として保持）を独立検証。全国国公私立の再開98%は**通常全面再開・短縮授業・分散登校の合計**、公立学校の通常時間割全面再開は55%。著者Figshareの`close_end`初回1が6月1日である県は22県だが、同日の公立小学校通常全面再開率は北海道73%、東京都1%、京都府32%、大阪府0%と異なる。`close_end=1`を県内全学校通常再開とは解釈禁止。公的調査の0%表示は丸め値であり厳密0校を意味するとは限らない。47県×8学校種の[原表JSON](../data/metadata/p02/p02_47_prefecture_mext_20200601_full_reopening_source_definitions_20261202.json)と[監査報告](docs/P02_47_PREFECTURE_MEXT_20200601_SCHOOL_REOPEN_DEFINITION_20261202.md)を保存。原本変更0、統計解析0、17列意味論HOLD維持。
