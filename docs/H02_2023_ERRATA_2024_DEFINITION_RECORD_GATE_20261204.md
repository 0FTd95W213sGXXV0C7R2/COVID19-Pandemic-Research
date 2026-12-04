> **追記・更新（2026/12/4 23:10:28 JST）**：本書の「正誤Excel原本の取得未了」という記述は当時の状態であり、現在の状態を表しません。GitHub Actionsで公式XLSX原本（272,368 B、SHA-256 478b031733a3562a74a1285cccf2508f3a0894e6dce034ad60219ff271884b0c）を取得し、全83シート保全・索引82表全件照合・H02正誤7行検証・2023年度総括編第18表最新CSVとのバイト一致を完了しました。詳細・最新判断は [H02_2023_ERRATA_ORIGINAL_COMPLETE_AUDIT_20261204.md](H02_2023_ERRATA_ORIGINAL_COMPLETE_AUDIT_20261204.md) を参照してください。2024年度の定義比較ゲートはHOLDのままです。

# H02 — 2023訂正原本／2024定義変更／RECORD基準の精査

記録日時（日本時間）：2026/12/4 22:48:19 JST

## 調査対象と手順
- JPSRE v19 / v20: e-Stat `getDataCatalog` の 2023年度・2024年度総括編、2026-02-17正誤情報の公式IDと最終更新日を比較。
- JPSRE v21 PDF Experiment: 固定PDFの転送準備を実行し、H02該当性と保存状況を区別。
- Sider Scholar: RECORD Statement（DOI 10.1371/journal.pmed.1001885）のOpenAlex・PubMed書誌を取得。本文は [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4595218/) と[出版社](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.1001885)で確認。
- 厚労省一次資料: [2023年度調査票 R05](https://www.mhlw.go.jp/toukei/chousahyo/dl/chiikihoken_roujinhokenjigyou/R05.pdf)、[2024年度調査票 R06](https://www.mhlw.go.jp/toukei/chousahyo/dl/chiikihoken_roujinhokenjigyou/R06.pdf)、[2024年度概況 PDF p.6](https://www.mhlw.go.jp/toukei/saikin/hw/c-hoken/24/dl/R06gaikyo.pdf#page=7)。
- 保存済みCSV ZIPと全国値監査JSONをプログラムで再検証。新しい照合は**訂正セルを含む原本・資料の整合性確認**。全国値の独立照合済み数（308）を増やしていない。

## 2023年度正誤情報（v19/v20一致）
- 正誤カタログID `000001477417`、公式XLS `https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040413257&fileKind=0`、公開日・最終更新日 2026-02-17。
- 総括編カタログ `000001456431`：対象4表のうち、第18表（相談等の種類別、`statInfId=000040261708`、resource `000010803838`）のみ、リソース最終更新日 **2026-02-17**。第19–21表は **2025-03-25** のまま。
- 保存済み第18表のCSV `2023_000040261708.csv`、SHA256 `e05e037abc3a4ba86d453d434422dc66e0d3c7adda28ef7973426d8b28b149ea` を再検証。
- (再掲)発達障害 全国：原CSV **8行7列 49,234**、京都府：**34行7列 1,474**。前回取得した正誤情報XLSのテキスト抽出による訂正前 53,072→訂正後49,234（全国）、5,312→1,474（京都府）と一致。訂正差額は双方 -3,838。
- **重要な境界**：正誤XLS原本のバイナリ保存と全シート監査はまだ実施できていない。2024年度概況の表11には2023年度の49,234があり、別形式の公表資料でも訂正後値を確認したが、これを正誤XLS全内容の監査完了と扱わない。

### e-Stat取得の監査証跡
| 呼出し | 取得日時 JST | 応答SHA256 |
|---|---|---|
| v19 正誤カタログ | 2026-12-04 22:45:17.612 | `e19865412ff34fb2065c40e6aa50ec4e4e8956ad6f7679fb16bd1e3394ec7a64` |
| v20 正誤カタログ | 2026-12-04 22:45:20.050 | `4bacb9572e369c0e12bc913c7ce9a4b82048ec2bc76efe5ae42d4f9900b25f78` |
| v19 2023年度カタログ | 2026-12-04 22:46:08.820 | `e235340c60007e457680e8e7fe6c13ba574641d017127273347afaff87e5b95e` |
| v20 2023年度カタログ | 2026-12-04 22:46:11.716 | `140cd1c71be0521aac4dd9738d07907811b7d47cfb43ccb488157fa824e250f9` |
| v20 2024年度カタログ | 2026-12-04 22:46:14.221 | `b86897944af633ee18f608be5c097bfc0adbbee80bee732dff4a25ccefea4506` |

## 2023→2024年度：4表すべての名称・記録概念が変更

保存CSVの表題を自動置換で照合。以下の**4表すべて**で「被指導」から「被支援」へ変更（合計90列）：
| 区分 | 2023→2024の表題変化 | 列数（両年共通） |
|---|---|---:|
| 0 相談等の種類別 | 被指導→被支援 | 33 |
| 1 相談内容別 | 被指導→被支援 | 18 |
| 2 訪問指導／訪問支援 | 被指導→被支援、訪問指導→訪問支援、指導内容別→支援内容別 | 13 |
| 3 電話相談等 | 被指導→被支援 | 26 |

[2023年度調査票](https://www.mhlw.go.jp/toukei/chousahyo/dl/chiikihoken_roujinhokenjigyou/R05.pdf)と[2024年度調査票](https://www.mhlw.go.jp/toukei/chousahyo/dl/chiikihoken_roujinhokenjigyou/R06.pdf)の表番号05100に、訪問指導→訪問支援の表記変更あり（種別1 p.9、種別2 p.27、種別3はPDF内後半）。[2024年度概況](https://www.mhlw.go.jp/toukei/saikin/hw/c-hoken/24/dl/R06gaikyo.pdf#page=7)の表10脚注は、2024-04-01施行の法改正に伴い、2024年度報告から「訪問支援」、2023年度まで「訪問指導」として把握したと説明。

**結論：全カテゴリの2023→2024定義の同等性は不明。** 20セルの訪問関連上位見出し差分だけでなく、4表全部（2024年度90セル）の計測概念ラベルが改められている。統計上の測定対象・回答定義が不変という根拠にはならない。作成要領・改正通知別紙が必要で、従来どおり比較ゲートHOLD。

## Sider Scholar：RECORDを研究品質監査に適用

- **出典**: Benchimol EI et al. (2015). *The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) Statement*. *PLoS Medicine* 12(10):e1001885. DOI `10.1371/journal.pmed.1001885`。[全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC4595218/)。
- Sider Scholar記録ID `6e4cfbd2-9ec7-443b-99dd-1879a9a352d6`。OpenAlex記録 `W2163278718`。追加でPubMedから正式書誌・抄録を確認。
- RECORD 12.2は欠測・重複・クリーニング方法の報告、RECORD 13.1は除外・選択のフロー、RECORD 19.1は元来研究目的で収集されていないデータの限界説明に対応。**これは報告透明性の指針であり、H02の同等性や数値の正確性を自動認定する手段ではない。**
- H02で実装すべき具体項目：欠測記号は原表記保持、異なる分類へ持越し禁止、全国値/地域値の照合母集団を分ける、正誤ファイルの改訂日時と原本SHAを提示、HOLD除外基準を明記。

## v21 PDF Experimentの限界
- `prepare_pdf_transfer({})` の固定PDF `statInfId=000040156095`、SHA256 `b43b9664442e6435c2244088b62b84a6c7f3036dd63aae94c2230ded992738bb`、306,986 bytes、2026-12-04 22:45:25.336 JST。
- これは転送準備証跡。**H02対象資料であることや原本のDrive保存を確認できていない**。任意PDF取得機能として扱わない。

## 全国値674件の進捗とDrive旧誤報の訂正

- 全国値の別資料照合 308件（2020/21のAPI172＋2017–19/2022–24の概況PDF136）、未照合366件。未照合年度別: 2017=55, 2018=55, 2019=58, 2022=66, 2023=66, 2024=66。2020/21=0。
- 以前「Google Drive版の統合台帳とローカル版のSHA不一致」と記載したが、**現存ローカルファイルとDrive既存メタデータのサイズ・SHA-256は完全一致**。現在の174,408 bytesとする以前のローカル数値は現行ファイルに一致しないため、Drive転送破損を示す証拠はない。現在一致: 177,447 bytes, SHA256 `cc7fc0aa50654d121db708fb73f75314e4a104edcdd2938a67b3f4fe79e3a09b`。旧不一致の発生時点・理由は不明。
- **全674件は統計的比較可能性についてHOLD、分析再開なし**。

新規詳細JSON監査ファイル `H02_2023_ERRATA_2024_DEFINITION_GATE_20261204.json` SHA-256 `ea353ba31395167e4b1421c69aecf67cd40450a359d1c0ed5d6dae5f1b6b74ae`、記録日時2026-12-04 22:47:55 JST。
