# A01 消防庁原PDF保存・SHA256検証：第3バッチ

記録日時（日本時間）：2026-11-30T22:38:48+09:00 JST

## 実施対象と結果
2024年7月15日開始週から8月26日開始週まで、合計7週（7月15日～9月1日）。消防庁の週次PDF原本をGitHub Actionsで取得し、PDF形式、最初のページの対象週見出し、SHA256、バイト数、2ページ構成を検査した。**7件中7件成功、失敗0件**。

- 2024-07-15〜2024-07-21: SHA256 `1acb76ba4429451425b3fa4595a5c856746de62b2f035896e51b3aa47242e32c`, 574092 bytes, 2ページ, verified
- 2024-07-22〜2024-07-28: SHA256 `e62b3bc631f99c08fbc6c503a86db1e9fd1907df1cf9aded8eec76f1cea9efbd`, 575438 bytes, 2ページ, verified
- 2024-07-29〜2024-08-04: SHA256 `2b24f7e041b9c60e8a460423b4c0be9b95841f2189ef77d2d9e7c3987fd8322d`, 574494 bytes, 2ページ, verified
- 2024-08-05〜2024-08-11: SHA256 `1114797c9f5ac9ab14f6c38d2d768d88bb34190b0ae62b4a74ca05e8f79e7038`, 574558 bytes, 2ページ, verified
- 2024-08-12〜2024-08-18: SHA256 `6eb48023dc44dac69fe85c52fbd8ec6e114a316fc35a3d63412fc44536d7e68a`, 574577 bytes, 2ページ, verified
- 2024-08-19〜2024-08-25: SHA256 `31e5ffd9570177ddf498e7885fb2f40a4dc3def650a03b999698dcbc41c3d096`, 576682 bytes, 2ページ, verified
- 2024-08-26〜2024-09-01: SHA256 `4c29c2a5cda6f93c90e3d8fefe5ad2389f98589564798d2812957293e745bbba`, 574225 bytes, 2ページ, verified

## 証拠と保存位置
- 原本PDF：`data/raw/fdma/weekly_pdf_2024fy/fdma_YYYY-MM-DD.pdf`。
- SHA256・取得日時JST・HTTP応答等：`data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20240715.json`。
- 実行スクリプト：`scripts/a01_fdma_capture_weekly_pdf_binaries.py`。
- 成功したGitHub Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46430391464
- GitHub main上にPDFが合計21件あり、マニフェスト3件があることを確認。バッチ03のマニフェストをGitHubから再取得し合格7件・失敗0件を確認。

## 進捗と制限
- 2024年度51週のPDF固定保存・SHA256照合：**21/51週（41.2%）、残30週**。
- 既存の暫定CSVは51/51週取得済み。ただしPDFとの**独立全セル照合は未実施**。原本保存・SHA256は数値セル採用を意味しない。
- 消防本部名のPDF画像による独立検証、原資料の訂正履歴、利用条件監査も未完。正式採用、比率計算、統計分析は保留。
- 次回バッチ（7週）：2024-09-02～2024-10-20。
