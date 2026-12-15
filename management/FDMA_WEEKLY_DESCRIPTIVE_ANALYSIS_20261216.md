# 消防庁救急搬送困難事案×感染症対策：週次記述分析（HOLD）

記録日時（日本時間）：2026-12-16T01:00:16.585758+09:00

## 入力と品質
- [52消防本部の週次入力](../data/analysis_confirmed/d_group_fdma_policy_weekly_20261216.csv)（入力SHA-256: `6b3fec8f762eca5921cbd314d2d9a98e305511757505cea3068f5732d1f70972`）
- [出典照合・QA](../data/analysis_confirmed/d_group_fdma_policy_weekly_qa_20261216.json)（QA SHA-256: `64f6158fffc5852285f60f93aa17cd522e93fe8dfea30f6d849d2860d7ffe566`）
- 104週、52消防本部、47都道府県、5,408行。全国・都道府県全体の発生率ではない。
- 搬送困難総数は5,407/5,408数値、欠測1。欠測を0で代替しない。
- QAで2週の原本と公表集計の不一致が報告されている（2022-03-07、2022-03-14）。この2週の計104行を主要記述集計から除外。原表不一致自体は未解消。
- 政策曝露日数は週次・各本部の都道府県に対応する適用日数（下限・上限）。終了境界日の解釈差を保持する。

## 候補74：緊急事態宣言×搬送困難事案
- 対象2020-03-30〜2021-09-27、4,108行／52消防本部。
- 政策対象日あり（下限が1日以上）：689本部・週、平均93.0件／本部・週。
- 政策対象日なし（上限が0日）：3,412本部・週、平均19.33件／本部・週。
- 境界日解釈により対象が変わる7本部・週は別区分（平均91.43件）。

## 候補142：まん延防止等重点措置×搬送困難事案
- 対象2021-03-29〜2022-03-21、2,704行。原典不一致の2週104行を除き、2,600行の記述集計。
- 政策対象日あり：575本部・週、平均87.46件／本部・週。
- 政策対象日なし：2,025本部・週、平均34.28件／本部・週。

## 保存した機械可読成果物
- [候補別の観測・欠測・除外監査](../data/analysis_results/methodology_v12_fdma/candidate_audit.csv)
- [政策適用の有無と搬送困難件数の集計](../data/analysis_results/methodology_v12_fdma/policy_group_summary.csv)
- [週別52消防本部標本集計](../data/analysis_results/methodology_v12_fdma/weekly_sample_summary.csv)
- [消防本部別集計](../data/analysis_results/methodology_v12_fdma/headquarters_summary.csv)
- [実行日時・入力SHA-256・品質判定](../data/analysis_results/methodology_v12_fdma/summary.json)
- [自動実行のGitHub Actions](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/49583300476)

## 適用できない解釈と次の分析条件
- 対象日ありの週の平均件数が高いことは、政策が搬送困難を増加させたという証拠ではない。感染拡大への政策対応、地域差、時期・季節性などが混在している。
- 分母となる救急出動件数等と原表の整合性が得られない限り、M07/M09による確証的推測は行わない。比率などの適切なアウトカムを構成できれば、地域／消防本部固定効果・週固定効果等の適合性を再検査する。
- 既存の正式研究台帳、原典QA、採用状態を変更しない。採用はHOLD。
- 参照方法論：[METHODOLOGY_V1_2_FINAL_20261215.md](METHODOLOGY_V1_2_FINAL_20261215.md)。
