# A01 原本PDF固定化・SHA256監査 バッチ01

記録日時（日本時間）：2026-11-30T22:30:59.780+09:00 JST

## 今回の実施範囲
- 対象：2024-04-08～2024-05-26、各週の月曜開始7件（2024年度51週中7週）。
- 一次資料：総務省消防庁「各消防本部からの救急搬送困難事案に係る状況調査（抽出）の結果」週別原PDF。`https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60408.pdf` から週ごとに開始日を変えて取得。
- 使用スクリプト：`scripts/a01_fdma_capture_weekly_pdf_binaries.py`。Python 3.12 + pypdf==5.9.0。51週の暫定CSVの週・出典URLを取り込み、各PDFの原バイナリ、出典ホスト、最初のページの対象週、ページ数、取得時刻JST、HTTP応答、ETag、Last-Modified、バイト数、SHA256を記録。
- 7件についてHTTP 200、PDFバイナリ形式、2頁、原本第1頁の開始週見出しの一致、SHA256計算を確認。取得PDFとJSONマニフェストをZIPにまとめ、ZIPから取り出した各原本7件のSHA256をローカルで再計算して7件すべて一致。
- 原本保存先：`data/raw/fdma/weekly_pdf_2024fy/fdma_YYYY-MM-DD.pdf`（7ファイル、GitHub mainに保存・一覧照合済み）。
- マニフェスト：`data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20240408.json`（GitHub mainから再取得して7件・合格7件・不合格0件を照合）。
- 検証済みSHA256を恒久記録したCSV：`data/metadata/a01/fdma_2024fy_pdf_binary_sha256_20261130_batch01.csv`。
- GitHub Actions：[初回SHA256取得成功](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46428511465)、[原本をmainへ恒久保存した実行](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46429014225)。ワークフロー `.github/workflows/a01-fdma-weekly-pdf-binaries.yml`。

## 表記揺れの元資料確認（暫定名称候補を無断変更しない）
- ZIP内の7原PDFに対して、以前のPDF取得ライブラリと異なる `pdftotext -layout` で日本語テキストを再抽出。
- 7件×6名称の計42名称出現判定で、原本PDFテキストに「青森地域広域事務組合消防本部」「盛岡地区広域消防組合消防本部」「東京消防庁」「甲府地区広域行政事務組合消防本部」「鳥取県東部広域行政管理組合消防局」「佐賀広域消防局」がそれぞれ記載されていることを確認した。
- 前回のCSVの抽出値に見られた「区域」「東京消防厅」「東京消防所」「島取」等はテキスト抽出に伴う異表記の可能性を補強するが、**これだけで各週52本部の独立同定と全数値セルの正式採用を達成したわけではない**。元CSVを修正していない。

## 注意・残作業
- **原PDF取得・SHA256検証：7/51週。残り44週は未取得・未ハッシュ。**
- PDFの全セルに対する画像等を使った独立照合は7週とも未実施。PDFの対象週のヘッダー照合とハッシュ検証を、数値セルの検証と混同しない。
- HTTP Last-Modifiedは7件とも `2025-10-09T03:00:05Z` と応答した。これは取得時のHTTPヘッダーであり、公表日・訂正日を断定する根拠ではない。改訂履歴照合は未完。
- GitHub Actionsで原本保管を有効化する過程で、入力ファイル未作成による実行失敗、続いて `.gitignore` の原データ除外による登録失敗があった。入力ファイル作成および検証対象の原本への明示的 `git add -f` で対処し、上記の最終実行成功を確認。
- このバッチのPDF・マニフェストはGitHub本体へ保存しているため、Actionsの90日保持ZIPにのみ依存していない。
- 続く7週バッチは `data/requests/a01_fdma_pdf_batch_start.txt` を `2024-05-27` に更新し、完了結果を同じ形式で確認する。

**判定：原PDFバイナリ保全とハッシュ監査は最初の7週のみ完了。2024年度全51週のPDF数値・本部名の正式採用、率計算および統計解析は引き続き保留。**
