# 分析実行・保存の監査記録（方法論 v1.2）
記録日時（日本時間）：2026-12-16T00:57:35+09:00

## 実行
- GitHub Actions: https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/49582550709
- 正常終了：計算、入力監査、推測統計、選定スクリーニング、追加記述統計、GitHub書き戻しすべて PASS。
- 入力：data/analysis_confirmed/ の37候補・5,017観測。
- 推測統計：37/37、失敗0。全国時系列OLS-HAC 35組、地域・時間固定効果／地域クラスタ標準誤差2組。
- 事後設定された探索的検定群でBH-FDR q<0.05：13/37組（確証的結果と解釈しない）。
- 図表スクリーニング：STRONG 3、BOUNDED_NEAR_ZERO 4、SIGNIFICANT_SMALL 6、INCONCLUSIVE 13、NOT_SCREENED 11。
- 追加記述統計：9 CSV、合計3,794入力行、4,542集計結果行。各入力の候補キー重複0。
- 追加9ファイルは記述統計に限定、推測統計許可なし。

## 検証された保存先
- [37組全結果](../data/analysis_results/methodology_v12_confirmed/results.csv)
- [37組のサマリー](../data/analysis_results/methodology_v12_confirmed/summary.json)
- [図表候補スクリーニング表](../data/analysis_results/methodology_v12_confirmed/figure_screen.csv)
- [図表スクリーニングサマリー](../data/analysis_results/methodology_v12_confirmed/figure_screen_summary.json)
- [追加9ファイル記述統計](../data/analysis_results/methodology_v12_additional/descriptive_results.csv)
- [追加9ファイルの件数・原本SHA-256・監査](../data/analysis_results/methodology_v12_additional/summary.json)

## 研究上の禁止・留保
- 入力確定と原典QA PASS・正式分析採用を混同しない。全37組と追加記述データは現時点でHOLD。
- 相関は因果関係を意味せず、政策内生性・トレンド・季節性・交絡・報告方式変更を別途検証する。
- BH-FDRの検定群は事後設定された探索的グループであり、事前登録済みと扱わない。
- E00-8×H01-1の強い関連には部分・全体の定義重複の可能性があるため、独立した効果の証拠と扱わない。
- 正式な論文図表への採用0組。適格性・出典・仮説・感度分析の確認を経てから再判定。
- 出典：management/METHODOLOGY_V1_2_FINAL_20261215.md および management/FIGURE_SELECTION_POLICY_20261215.md。
