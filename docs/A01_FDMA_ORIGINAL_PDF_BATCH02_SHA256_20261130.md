# A01 消防庁原PDF固定化とSHA256監査：第2バッチ

記録日時（日本標準時）：2026-11-30T22:35:42+09:00

## 取得・検証結果
対象：2024-05-27開始週～2024-07-08開始週の7週（各週月曜〜日曜）。消防庁の公式PDF7件をGitHub Actionsで原本バイナリ取得し、PDF形式、原本第一頁の対象週見出し、原本バイト数、SHA256を検証した。すべて成功（7/7、失敗0）。すべて2ページ。

- 2024-05-27〜2024-06-02：572881 bytes、SHA256 `8845c5c9cc21b8b880b4dbd72c573d614cfd8a550dfe013f0f23b5e5e46c09ee`、2 pages、verified
- 2024-06-03〜2024-06-09：652560 bytes、SHA256 `b3e600dbba57b9ef33dc0b61dc7e1e3e3b5f2c4787f958615722d6949581fb32`、2 pages、verified
- 2024-06-10〜2024-06-16：573209 bytes、SHA256 `9f774a17a0fd8cffc2c356d18ca0e2ba5a223ffdb36c2d629777a6dd883a9446`、2 pages、verified
- 2024-06-17〜2024-06-23：573742 bytes、SHA256 `50783352a7ea946684276a6db3d74df406e49c0fc5b88a36e6de7539ad270104`、2 pages、verified
- 2024-06-24〜2024-06-30：573752 bytes、SHA256 `e074cbd1a8c0b05b80f30171fd67123587662bd57673497aff17111bbf545b24`、2 pages、verified
- 2024-07-01〜2024-07-07：573699 bytes、SHA256 `667849ade78f0439e9900ccd8a9fa9fa8519ec1164003fab4ddef057ba0e7465`、2 pages、verified
- 2024-07-08〜2024-07-14：573989 bytes、SHA256 `68c1e61896407ca470c1cc5b2c1961166aceb4f9269aefa11488daa842b0c0fc`、2 pages、verified

### 追跡可能性
- 一次出典：各マニフェスト行の `source_url`（総務省消防庁）。
- GitHub原本保存：`data/raw/fdma/weekly_pdf_2024fy/fdma_YYYY-MM-DD.pdf`。
- JSONマニフェスト：`data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20240527.json`。
- 処理コード：`scripts/a01_fdma_capture_weekly_pdf_binaries.py`。
- GitHub Actions実行：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46429835868 （completed/success）。
- GitHub mainから上記マニフェストを再取得し、7件・全件 verified・失敗0を確認。

### 監査上の制限
- 2024年度51週のうち、原PDF固定・SHA256の完了は**14/51週（27.5%）**。未処理37週。
- **PDFと暫定CSVの本部別数値の独立照合は未実施。** PDFの保存・対象週確認とセル監査の区別を維持する。
- 公表後の訂正履歴、利用条件、CSVに残る消防本部名のOCR表記揺れは未検証。元CSVは変更しない。
- 正式採用・割合計算・統計分析・政策効果推定を行わない。

次の7週は2024-07-15開始週〜2024-08-26開始週。
