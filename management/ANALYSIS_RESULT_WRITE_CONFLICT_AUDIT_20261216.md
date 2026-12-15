# 独立分析成果物の書き戻し競合：発見と修復

記録日時（日本時間）：2026-12-16T01:15:01+09:00
対象：GitHub ブランチ `research/acquisition-qa-r142`

## 事象
- 飲食店売上高の新しい分析は、[GitHub Actions #49586006378](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/49586006378)で20モデルを正常計算し、保存コミット `1e472f2` が作成された。
- しかし、他の分析ワークフロー `.github/workflows/methodology-v12-check.yml` が `data/analysis_results/methodology_v12_*` 全フォルダを tar・git add の対象にしていた。自身が生成していない古い独立分析成果物も再保存し、sales_auditの最新20モデルを旧14モデルに戻す事故が発生。
- この事象は元データの値ではなく、**派生分析結果のバージョン後退**。正しい最新版と旧版の保存SHAが異なることを確認した。

## 修復と読み戻し
- [保存スコープ限定修正](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/commit/85f32fd43d24c6181e92dcf6f5de110b5aaa5f4c)：汎用ワークフローは自分で生成する `methodology_v12_confirmed`・`methodology_v12_additional`・`methodology_v12_input_audit`・`methodology_v12_replay` の4ディレクトリのみを書き戻すよう変更。
- [sales_audit/summary.json復旧](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/commit/998a344602ce0b670be9698b22c704c1bb78c371)：最新20モデル版（Git blob `2a31815540976d00fcd5336629b2712186f987fa`）。
- [sales_audit/regression_sensitivity.csv復旧](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/commit/4eb01b8e7894e114b7aff3278cc05e9012cb017b)：20モデル版（Git blob `21889ce734e8dbaeb6dab5ed10ca81bf439157c0`）。
- ブランチ最新版からの**読み戻し照合PASS**：summaryモデル件数20、結果CSV行数20、上記SHA両方一致、ワークフローの担当保存スコープ限定を確認。
- 独立分析側の書き戻しは、原入力CSVと監査JSONのSHA-256照合を行ってから保存する。併せて実行成果物をGitHub Actions Artifactsに保存する。

## 原典・品質への影響
- 入力原本や正式109項目QA判定の自動変更なし。探索的HOLDおよび論文採用0は維持。
- 今後は、追加独立分析の保存先を固有ディレクトリに固定し、別の分析による古いバージョンへの上書きがないか、モデル件数・ファイルハッシュを確認する。
- 単純な「GitHub Actions成功」だけでは最新版保存の証拠にならない。保存先の現行ブランチを再取得し、モデル件数とSHAの双方を検査する。
