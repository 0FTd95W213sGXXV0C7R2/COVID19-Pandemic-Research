# H02：2023年度公式正誤原本XLSXの取得・全83シート保全・精神保健福祉3表訂正監査

記録日時（日本時間）：2026/12/4 23:10:18 JST

## 監査状態

**以前の「正誤Excel原本の取得・全シート保存未了」を更新する。2026-12-04のGitHub Actions実行により公式原本XLSXの取得、SHA-256同定、全83シートのデータ保全が完了。** H02に該当する3シート・計7訂正行を抽出・検証。公開済み総括編第18表CSVの全国・京都府訂正後値は、改めて公式e-Statから取得したCSV原本のハッシュと値まで一致。2024年度の統計定義の同等性は未判定。

- 公表元: [2023年度地域保健・健康増進事業報告 正誤情報（2026-02-17）](https://www.e-stat.go.jp/stat-search/files?stat_infid=000040413257)
- e-Stat statInfId: `000040413257`、カタログID `000001477417`
- 取得先: `https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040413257&fileKind=0`
- JPSRE v19/v20カタログFORMAT表示: `XLS`。**原本の実体はXLSX**（Content-Dispositionも `.xlsx`、ZIPシグネチャ `PK\x03\x04`）。使用ソフト側ではシグネチャで検証すること。
- 公表原本: 272,368 bytes、SHA-256 `478b031733a3562a74a1285cccf2508f3a0894e6dce034ad60219ff271884b0c`
- GitHub Actions: [完了実行 #47350730121](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/47350730121)、状態 `completed/success`。
- 再実行可能な取得プログラム: [scripts/h02_2023_official_errata_acquire.py](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/scripts/h02_2023_official_errata_acquire.py)
- [GitHub Actionsワークフロー](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/.github/workflows/h02-2023-official-errata.yml)
- Artifact ID `15849377867`: 正誤XLSX、更新後第18表CSV、取得provenance.json、全シートの行・列配列 `workbook_all_sheets.json.gz` を格納。

## 原本全83シートの保全

公式原本XLSX `xl/workbook.xml` 内のシート名を、GitHub実行の全シートJSONと独立して比較し、**83/83シート名一致**。うち1シートが「訂正結果表一覧」、その他の82シートが訂正対象統計表。索引のシートコード82件と本文シート82件は重複・不足ともに0。

**範囲に関する重要な区別**: 全83シートの各セルはパーサで抽出して保管したが、全82統計表の訂正後値を各年次公開CSVと一件ずつ照合したわけではない。以下H02の3シートと総括編第18表の対応が今回の実数値検証対象。

## H02の訂正：全3シート／7行

公式XLSXの `sou0180` `shi0460` `shi0470` にある「（再掲）相談／（再掲）発達障害」訂正：

| シート・表 | 地域 | 訂正前 | 訂正後 | 差 |
|---|---|---:|---:|---:|
| sou0180／総括編第18表 | 全国 | 53,072 | 49,234 | -3,838 |
| sou0180／総括編第18表 | 京都府 | 5,312 | 1,474 | -3,838 |
| shi0460／市区町村編第46表 | 全国 | 45,614 | 41,776 | -3,838 |
| shi0460／市区町村編第46表 | 京都府 | 5,252 | 1,414 | -3,838 |
| shi0470／市区町村編第47表 | 全国 | 45,614 | 41,776 | -3,838 |
| shi0470／市区町村編第47表 | 京都府 | 5,252 | 1,414 | -3,838 |
| shi0470／市区町村編第47表 | 八幡市 | 4,773 | 935 | -3,838 |

7行は地域別・表別の重複集計を含む。7個の独立した原因・集計修正が存在すると解釈しない。

**正誤情報の訂正後値の公式CSVとの一致**: e-Stat `statInfId=000040261708` をGitHub Actionsから再取得。17,459 bytes、SHA-256 `e05e037abc3a4ba86d453d434422dc66e0d3c7adda28ef7973426d8b28b149ea`。保存済み `H02_originals_2017_2024_20261204.zip` 内の `2023_000040261708.csv` と**バイト完全一致**。公式CSV全国8行7列=49,234、京都府34行7列=1,474。正誤XLSXと一致。

市区町村編第46・47表については公式正誤原本の値を確認したが、その各表の最新版CSVのバイト・全訂正セル照合は今回の対象外。二重計上を避けて別の検証ゲートに置く。

## 2020・2021年度PDFによる二重の出版形式照合

厚生労働省[2024年度概況PDFの表11](https://www.mhlw.go.jp/toukei/saikin/hw/c-hoken/24/dl/R06gaikyo.pdf#page=7)で、2020年度19セル／2021年度19セルの**合計38/38一致**を確認した。これらは既にJPSRE v20の公式APIで確認した172セルのうちの一部であり、**全国値の重複を除いた照合率308/674に加算しない**。既存2017–19/2022–24の106セルPDF台帳も概況PDF本文と再度一致確認、以前の集計は修正不要。

## JPSRE v19/v20/v21とSider Scholar

- JPSRE v19 `getMetaInfo(0004027741)` 2026-12-04 23:04:59.839 JST、SHA256 `576536edf94fe7351f668b3088cac7f9150a7f4d97340aeb6eed97a3c7316abe`。
- JPSRE v20 `getMetaInfo(0004044976)` 23:05:02.483 JST、SHA256 `9830871797b41d59c0239ea3745975baa75fb0df72e962d2b34c3525a62dd291`。
- JPSRE v20 `compare_statistical_tables` 23:05:04.892 JST、2020/2021年の表章分類コード `tab/cat01/cat02` 同一、松本市 `20202`・一宮市 `23203` の地域コード追加、`qualityState:HOLD`。
- JPSRE v21 PDF Experiment `prepare_pdf_transfer({})` 23:05:06.893 JST、固定PDF `000040156095` を準備（306,986 bytes, SHA256 `b43b9664442e6435c2244088b62b84a6c7f3036dd63aae94c2230ded992738bb`）。今回の正誤XLSXは**v21ではなくGitHub Actions経由**で取得した。
- Sider Scholar検索ID `11b7a056-f7f5-4d38-842e-74dc625c4f67`、研究方法論候補 Schmidt et al. (2021), `DOI:10.1186/s12874-021-01252-7`、個別取得ID `eaeb3b0a-42f5-4470-b70c-5f30e78d2a88`。データ品質管理の参考文献候補でありH02を対象とした実証論文ではない。

## Google Drive保存先（保存後ハッシュ再取得・4件一致）

1. [2023年度公式正誤XLSX原本](https://docs.google.com/spreadsheets/d/17aXDKFRi88lYcwlxuApjVSYjVKu64TpF/edit) — `272368 B` `478b031733a3562a74a1285cccf2508f3a0894e6dce034ad60219ff271884b0c`
2. [全シート抽出・公式CSV・取得証跡のZIP](https://drive.google.com/file/d/1W-XXay9vEU1BBy-NmfhJe8kO3-SQl3o9/view) — `257894 B` `5f1ed58c44b4eb04f7834f3c3a4ddec3d6c37922e770f863e81425ad0e2e2423`
3. [82訂正表の全件索引CSV](https://drive.google.com/file/d/1wIP5U0kw7Cf38rsNWawKw4QqW4TGDQu2/view) — `20410 B` `d998f3259d8a49d73742cd02c5799e18528b70ed9dd3561463698dbd18e487f1`
4. [H02訂正7行の詳細CSV](https://drive.google.com/file/d/1aDtOHJREyvXbKjBJNvRNhakRGo7tRwyX/view) — `1304 B` `cf828351932606c849d90c4272ed6ab732809eeed48ce5ab65e7a408c790d398`

ローカル監査JSON: `H02_2023_ERRATA_FULL_SOURCE_AUDIT_20261204.json`、SHA256 `252386c801a2d9852a01af4ec9d86acae846006469eaddb752ae2a31b909b089`。

## 判断・次工程

- **2023年度のH02第18表正誤原本監査・訂正後CSV照合を完了。** 既存の49,234と1,474を維持してよい。
- 他の2023年度H02第19–21表が今回の公式正誤一覧に存在しないことを確認。ただし別年次・別通知の訂正可能性を一括否定しない。
- 2024年の「被指導→被支援」「訪問指導→訪問支援」の調査対象・報告定義の同等性は未確定。**全国値674セルの年度間比較可能性はHOLD**。
- 全国値の異形式出版照合は引き続き `308/674`、未照合366。2023正誤資料は既存セル値の原本訂正根拠として扱い、同じ資料の重複出版・内部集計を独立照合数へ水増ししない。
