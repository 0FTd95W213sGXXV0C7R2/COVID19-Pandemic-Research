# A01 消防庁原PDF固定保存・SHA256監査：第5バッチ

記録日時（日本時間）：2026-11-30T22:44:25+09:00 JST

## 対象と結果
2024年10月21日～12月8日、週開始日2024-10-21～2024-12-02の7件。GitHub Actionsで消防庁公式PDF原本を取得し、PDF形式、出典ホスト、最初のページの週見出し、原本SHA256、サイズ、ページ数を検証。**7/7成功、失敗0**。各原本は2ページ。

- 2024-10-21～2024-10-27: SHA256 `79e1740cc97586589179befa48cb8d05080de2f700f5208ca82699037eb91aab`; 575873 bytes; 2 pages; verified
- 2024-10-28～2024-11-03: SHA256 `dc5c22907a5966351b8ce3d9a063733556707c53cc5fdc79e6136c737b967d97`; 576567 bytes; 2 pages; verified
- 2024-11-04～2024-11-10: SHA256 `ce3214b76ba8a2000f742c4e32aeff544f1764fa92a018c84fed3f1b0f018d16`; 575520 bytes; 2 pages; verified
- 2024-11-11～2024-11-17: SHA256 `6d753e7edeec4b1d028f4ff5758d4d0d286b7e49d3f2c32f71d38e358e943d27`; 577279 bytes; 2 pages; verified
- 2024-11-18～2024-11-24: SHA256 `98d16c5f5716a9cd600656892601285c92548409ad81883270c6e969927b54cc`; 577412 bytes; 2 pages; verified
- 2024-11-25～2024-12-01: SHA256 `595832a4530129a327a6a80aae522aaa59809d409246211faee26fabd2b00d6f`; 577559 bytes; 2 pages; verified
- 2024-12-02～2024-12-08: SHA256 `78e7dc75e203d2a72b9c20637dc89dd3c648ef65c9889251fdc5547178740ae2`; 577547 bytes; 2 pages; verified

## 参照・成果物
- 公式一次出典：上記マニフェストの `source_url`、総務省消防庁。
- 原本：`data/raw/fdma/weekly_pdf_2024fy/fdma_YYYY-MM-DD.pdf`（GitHub main、今回7ファイルを追加、累計35ファイル）。
- 検証マニフェスト：`data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20241021.json`。GitHubから再取得して記録日時・週・ハッシュ値・7件合格を照合。
- 実行スクリプト：`scripts/a01_fdma_capture_weekly_pdf_binaries.py`。
- GitHub Actions実行：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46431338378 （completed, success）。

## 現在の範囲と未解決
- **原本保存・SHA256監査35/51週（68.6%）、残り16週。** 暫定CSVの転記は51/51週。
- 数値全セルをPDF原表から独立検証したわけではない。名称表記揺れの原本画像による照合、改訂履歴、使用条件も未完。
- 原本取得・ハッシュ一致を正式採用と誤認しない。**正式採用・率計算・推測統計・政策評価は保留**。
- 次バッチ7週：2024年12月9日～2025年1月26日。
