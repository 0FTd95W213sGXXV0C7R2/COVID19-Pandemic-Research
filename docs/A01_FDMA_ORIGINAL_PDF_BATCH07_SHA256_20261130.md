# A01 消防庁原PDF固定保存・SHA256監査：第7バッチ

記録日時（日本時間）：2026-11-30T22:50:22+09:00 JST

## 実施範囲と結果
2025-01-27開始週～2025-03-10開始週の7週（2025年1月27日～3月16日）。総務省消防庁の公式PDFを取得してPDF原バイナリ形式、取得元ドメイン、原本の対象週見出し、原本SHA256、バイト数、ページ数を照合。**7/7件成功、失敗0件**。7件とも2ページ。

- 2025-01-27～2025-02-02: SHA256 `2583dcf47c13faf833760eda8c64a646a0ab90e2424918565c6b6ff68637f265`, 513925 bytes, 2 pages, verified
- 2025-02-03～2025-02-09: SHA256 `435d6df12bfc87d813e72100c4f6c36d419dd871de8cebcee37fd763e9826422`, 514166 bytes, 2 pages, verified
- 2025-02-10～2025-02-16: SHA256 `523dd07a915bbcf39fa5dbb4f3d6375a71aa9a087ede39f90e921f93542712cc`, 514138 bytes, 2 pages, verified
- 2025-02-17～2025-02-23: SHA256 `de2a9e1105d3a953d78c233a4431284714f459551156edb0ae092f0d5f7d2187`, 513220 bytes, 2 pages, verified
- 2025-02-24～2025-03-02: SHA256 `f36ea19bebf14e32850aee6c3b44e1f00ad1882b339b9aa25d6abfa1d131a732`, 512449 bytes, 2 pages, verified
- 2025-03-03～2025-03-09: SHA256 `9fc561715d8ccaa883447e62c870eeb7f326c60f8d16047b088efd55f75abc8c`, 514400 bytes, 2 pages, verified
- 2025-03-10～2025-03-16: SHA256 `a6e0f02ae7131f354f487f775c66c9d439c1608ea9cb44408796c3d3afea5ad4`, 514466 bytes, 2 pages, verified

## 監査証跡
- 出典：総務省消防庁の原PDF。各週の一次資料URLはJSONマニフェストの `source_url` に保存。
- 原本のGitHub main保存先：`data/raw/fdma/weekly_pdf_2024fy/fdma_YYYY-MM-DD.pdf`（累計49ファイル）。
- 原本SHA256・取得日時JSTを保存したマニフェスト：`data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20250127.json`。GitHubから再取得して7件合格・0件失敗を確認。
- 実行コード：`scripts/a01_fdma_capture_weekly_pdf_binaries.py`。
- GitHub Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46432353112（completed, success）。

## 進捗・品質制限
- 原PDF固定保存・SHA256検証は**49/51週（96.1%）**、残り2週（2025年3月17日開始週、3月24日開始週）。
- 暫定CSVは51/51週転記済み。原PDFと暫定CSVの消防本部別数値の独立全セル照合、消防本部名の原文・画像照合、改訂履歴・利用条件の監査は未完。
- PDF保存・SHA256一致を数値の正式採用と誤認しない。正式採用、率計算、統計分析、政策効果推定は保留。
- 次回は51週の残余2週を実行する。GitHub Actionsの手動入力 `count=2` と `start=2025-03-17` を使用するか、実行ワークフローの既定値を残余2週に合わせて変更して監査結果を保存する。
