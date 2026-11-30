# A01 消防庁原PDF固定保存・SHA256監査：第6バッチ

記録日時（日本時間）：2026-11-30T22:47:11+09:00 JST

## 実施範囲・結果
2024年12月9日開始週～2025年1月20日開始週（2024年12月9日～2025年1月26日）の7週について、消防庁原PDFをGitHub Actionsでダウンロード。原本形式・出典URLのホスト・第一頁の対象週・原本SHA256・サイズ・ページ数を検査してmainブランチへ保存。**7件中7件成功、失敗0件**。7件とも2頁。

- 2024-12-09～2024-12-15: SHA256 `74772ea64f0310973667bc8cb3e2de3d71d5c14bf1e5389ed81a5e1fbe38e1df`, 577879 bytes, 2 pages, verified
- 2024-12-16～2024-12-22: SHA256 `c695a88f50b72205f3992ee59e60aec95f1c0a62ca17ee2948dcbb9b60ae7633`, 577896 bytes, 2 pages, verified
- 2024-12-23～2024-12-29: SHA256 `e055d70436cdf5a49a396f44108879f6c416ab338ca6f482d0b66627e733fa4b`, 512926 bytes, 2 pages, verified
- 2024-12-30～2025-01-05: SHA256 `556a88547ae76c3086e9fc5cb3cfbe5b0b8a8e823df669b23baf5a47893c6b6a`, 512984 bytes, 2 pages, verified
- 2025-01-06～2025-01-12: SHA256 `6c2b94bc7b8f4d8885fb09d9e0f999a5a43c67fa09d7f93fff2e5b9ca03d6b71`, 513625 bytes, 2 pages, verified
- 2025-01-13～2025-01-19: SHA256 `58fe0eb6fcf428986268d6937734aff45f149c0eb16ef8396115f8cdf75f72da`, 514178 bytes, 2 pages, verified
- 2025-01-20～2025-01-26: SHA256 `f3098092debea5307051f33b248d29ca30116505a8468b296da05c91e7f9c91a`, 513946 bytes, 2 pages, verified

## 検証の証拠
- 一次資料：総務省消防庁の原PDF、URLは `data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20241209.json` に週別に記載。
- 原PDF：`data/raw/fdma/weekly_pdf_2024fy/fdma_YYYY-MM-DD.pdf`。累計42件がmainに存在することを確認。
- 第6バッチ取得・SHA256マニフェスト：`data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20241209.json`。GitHubから再取得し、7件合格・失敗0を確認。
- 処理スクリプト：`scripts/a01_fdma_capture_weekly_pdf_binaries.py`。
- GitHub Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46431793194 （completed, success）。

## 進捗および制限
- **原PDF固定保存・SHA256検証42/51週（82.4%）、未処理9週。**
- 暫定CSVは51/51週転記済みであるが、原PDFとの消防本部別数値・名称の独立全セル照合、訂正履歴や利用条件の確認はまだ終了していない。
- ハッシュ検証は原本の保管と同一性の証拠であり、各数値セルの正しさの証明ではない。原データを正式採用せず、比率計算・統計分析・政策評価は保留。
- 次のバッチは2025年1月27日～3月16日の7週。
