# 2026年12月16日：全死因死亡数誤結合の修正と全国月次の再分析（HOLD）

記録日時（日本時間）：2026-12-16T09:48:14+09:00

## 発見・照合
- [全国月次の新規結合データ](../data/analysis_confirmed/)の22候補659行を正式入力 `observations.csv` と同じ候補ID・月で照合。
- 既存の16候補は観測が一致。外来患者数4候補（215、392、442、492）は従来37組の入力に存在せず、別件として探索分析を実行。
- 候補448（E00-7 重症者数×H01-1 全死因死亡者数）と498（E00-8 COVID-19死亡報告数×H01-1）で**それぞれ27/27月、計54セルの目的変数が旧入力と不一致**。
- 訂正版は [national_month_epi_outcome_join_20261216.csv](../data/analysis_confirmed/national_month_epi_outcome_join_20261216.csv)と[QA](../data/analysis_confirmed/national_month_epi_outcome_join_20261216_qa.json)。死亡数は誤った統合表の列ではなく、別の全死因死亡数結合資料から取得。QAによれば延べ35セルの問題が元の広域表にあった。別統計の原典独立再検証は引き続き必要。
- 2020-06〜2022-08の27か月のみ訂正資料と一致。2022-09〜12の各候補4行、計8行は新訂正資料の対象外かつ報告制度変更期を含むため**分析入力から除外**。これを「死亡者数が0」とみなさず、旧版のGit履歴を保持。

## 正式分析入力への変更
- [observations.csv](../data/analysis_confirmed/observations.csv)：変更前5017観測→変更後5009観測（54セル修正・8行除外）。候補数は37のまま。
- 元のBlob SHA `19528b388c4852c18713e4a005a7b56205712212`、54セル訂正後の一時Blob SHA `d39b14965e84fc8b85906279cfc0061b73048d0f`、8行除外後のBlob SHA `b3bf856cdff2cc2cfc8ac63cb2c4eb510e136dee`。
- [batch.csv](../data/analysis_confirmed/batch.csv)：448・498の期待観測数を31→27に変更。候補数37を維持。
- [manifest.csv](../data/analysis_confirmed/manifest.csv)：448・498の出典先を訂正表に修正、2022年8月までの期間限定を記録。
- [再実行プログラム](../scripts/methodology_v12_confirmed_batch.py)：448・498は27か月・期間内・訂正表と数値一致・出典パス一致を満たさなければ、**37組の一括分析をエラー終了**する再発防止検証を追加。

## 統計の再計算
- [37候補の再実行（全工程成功）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/49686634339)：37組・5009観測を再計算、失敗0。探索分析以外の採用権限なし。
- [訂正後37候補の全結果](../data/analysis_results/methodology_v12_confirmed/results.csv)
- [訂正後の図表候補スクリーニング](../data/analysis_results/methodology_v12_confirmed/figure_screen.csv)：強い関連3、実質的に小さい関連の候補3、有意だが比較的小さい6、判定不確実14、非対象11。これらは未承認の探索スクリーニング。
- 候補448：訂正後27か月の Pearson r=+0.23284、無調整HAC p=0.33485、探索的スクリーニング**INCONCLUSIVE**。旧「ほぼ無関連」判定をそのまま使用しない。
- 候補498：訂正後27か月の Pearson r=+0.51751、無調整HAC p=0.00222、探索的スクリーニングは**STRONG**。ただし線形時間トレンド・月別季節性を調整したモデルでは標準化係数+0.33444で、強さの区分が変わる。旧版の相関係数+0.82142は誤った目的変数と不適格期間を含むため無効。訂正による変化と期間制限による変化の内訳は未分離。
- COVID-19死亡報告数は全死因死亡数の構成要素となり得る。部分・全体重複のほか、死亡日/報告日の定義差・交絡・捕捉率の変更を別途審査する。

## 外来患者数4候補の探索的追加分析
- [4候補＋訂正2候補×4モデル＝24モデル](../data/analysis_results/methodology_v12_new_monthly_reconciliation/corrected_and_new_6_sensitivity.csv)：月次水準・月次一次差分のそれぞれで、無調整とトレンド＋暦月固定効果調整を実施。HACラグ3。6候補×4仕様の24モデルすべて計算済み。
- 候補215（P01-12×A02-1）、392（E00-1×A02-1）、442（E00-7×A02-1）、492（E00-8×A02-1）を別管理に追加。これらを既存37組の形式上の研究採用に自動追加しない。独立指標の月次原典照合は未完。
- [全22候補・659行の再照合結果](../data/analysis_results/methodology_v12_new_monthly_reconciliation/source_reconciliation_22.csv)
- [監査用サマリー／入力SHA-256・JST](../data/analysis_results/methodology_v12_new_monthly_reconciliation/summary.json)

## 旧図の扱い
- [旧描画候補448・498](../figures/selected_results/render_test/README.md)：誤った全死因死亡数で描画したPNG/SVG/PDFを監査目的でのみ保持し、README上で無効・利用禁止と明示。訂正版図の生成は行っていない。

## 採用境界
- 本記録は**原典QA PASS、推測統計の確証的推定、正式論文図の承認**を意味しない。全候補HOLD、論文正式採用0。
- 参考方法論：[方法論v1.2](METHODOLOGY_V1_2_FINAL_20261215.md)・[報告制度変更監査](COVID_CASE_REPORTING_BREAK_AUDIT_20261215.md)。計算結果の変更は標準化・説明変数・母集団・サンプル期間の違いにも影響される。
