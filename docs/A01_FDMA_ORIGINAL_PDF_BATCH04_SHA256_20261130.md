# A01 消防庁原PDF固定化・SHA256監査：第4バッチ

記録日時（日本時間）：2026-11-30T22:41:35+09:00 JST

## 実施範囲と照合結果
2024年9月2日開始週～10月14日開始週（9月2日～10月20日）の7週について、消防庁の公式PDFの原バイナリを取得し、GitHub mainに保存。PDF形式、1頁の対象週見出し、サイズ、SHA256を検証した。**7/7件成功、失敗0件**。全7件は各2頁。

- 2024-09-02～2024-09-08：SHA256 `d8b4c66fbdd3b8a92e836886354408b084f8613c6a2719c7b4d833fadd0b192d`、647741 bytes、2 pages、verified
- 2024-09-09～2024-09-15：SHA256 `d76a09f04569c99e8ef7adebf584b1e203aabb603599153a7e554c978e92891c`、575273 bytes、2 pages、verified
- 2024-09-16～2024-09-22：SHA256 `a9574fe8ab41a93ed5e6e3744b6abd174c46dd12ae6337faa8a79645fc6e7a4f`、576263 bytes、2 pages、verified
- 2024-09-23～2024-09-29：SHA256 `dfae459b6840e7a20338a4ba9c9aa11d3f790e8726b80744914492ed9c6b410f`、576394 bytes、2 pages、verified
- 2024-09-30～2024-10-06：SHA256 `accdc6c52ff732b4d1926fff3c5d457d384bd511542474d4a2bccc21e5b7a05e`、576312 bytes、2 pages、verified
- 2024-10-07～2024-10-13：SHA256 `4d12fb881ca0a1d0f849f5bfad990b46f1dc1e739145b055d7b80306afcb2bc3`、575634 bytes、2 pages、verified
- 2024-10-14～2024-10-20：SHA256 `cafabf7a2d10b99de174a98ad4ac7a0d8a82ee9a208d4c1f469f6fb19d180fdd`、576821 bytes、2 pages、verified

## 追跡用資料
- 消防庁一次資料：マニフェスト中の `source_url`。
- 取得した原PDF：`data/raw/fdma/weekly_pdf_2024fy/fdma_YYYY-MM-DD.pdf`。
- SHA256マニフェスト：`data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20240902.json`。
- 取得・照合スクリプト：`scripts/a01_fdma_capture_weekly_pdf_binaries.py`。
- 成功したGitHub Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46430852244
- main上の原PDF28件・マニフェスト4件を確認し、本バッチのマニフェストをGitHubから再取得して成功7件・失敗0件を確認した。

## 進捗・未完事項
- 2024年度51週分のPDF原本固定保存・SHA256検証：**28/51週（54.9%）**、残り23週。
- 暫定CSVの取得：51/51週。ただし原PDFと暫定CSVの本部別数値の独立全セル照合、消防本部名の原文・原表画像による全件監査、訂正履歴・利用条件確認は未完了。
- PDF原本取得・ハッシュ検証を数値正式採用と混同しない。**正式採用、比率計算、統計分析は保留**。
- 次の7週：2024年10月21日開始週～12月2日開始週（2024年10月21日～12月8日）。
