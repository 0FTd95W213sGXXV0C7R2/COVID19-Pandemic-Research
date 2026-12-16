# 分析入力確定データ・管理ページ

更新日時（JST）：2026-12-16T00:58:22.408+09:00

ここは分析入力として確定したデータの集約先。正式品質PASSや論文採用を意味しない。現時点の全観測はHOLD、探索分析専用。

## 最新データ

| ファイル | 内容 |
|---|---|
| [observations.csv](observations.csv) | 結合済み数値 5009行（全死因死亡数54セル訂正、比較不適格8行除外） |
| [batch.csv](batch.csv) | 実行対象 37組 |
| [manifest.csv](manifest.csv) | A/B候補51組、未確定14組を含む |

## 運用
- Pythonは observations.csv と batch.csv を読み、candidate_id単位で実行する。
- 追加確定時は両CSVとmanifestを整合させ、READMEにJST更新日時・件数を記録する。
- 元データと過去版は削除しない。正式採用と探索入力確定を区別する。
- 陽性者報告制度変更、死亡報告増分の定義、政策内生性に注意する。
- 既存データの複製であり、自動同期は未設定。

## 元ファイル
- [data/analysis_ready/PRIORITY_ANALYSIS_OBSERVATIONS_20261216.csv](../../data/analysis_ready/PRIORITY_ANALYSIS_OBSERVATIONS_20261216.csv)
- [data/analysis_items/PRIORITY_ANALYSIS_BATCH_20261216.csv](../../data/analysis_items/PRIORITY_ANALYSIS_BATCH_20261216.csv)
- [data/analysis_items/ANALYSIS_AB_RUN_MANIFEST_51_V3_20261216.csv](../../data/analysis_items/ANALYSIS_AB_RUN_MANIFEST_51_V3_20261216.csv)

追加入力：data/analysis_ready/NATIONAL_MONTH_EXTENDED_V2_20261216.csv

## 追加記述データ（2026-12-16T00:32:13.159+09:00）

- [倒産](bankruptcy_descriptive.csv)：3組320行
- [感染症年次](respiratory_annual_descriptive.csv)：6組18行
- [外来年次](outpatient_annual_descriptive.csv)：4組8行、月次未確定、全国値は47県合計の代替値
- [宣言期間内人流](mobility_emergency_interval_descriptive.csv)：1組1455行、対照群なし
- [判定一覧](quality_status.csv)

全51候補に数値資料あり。探索統計37組、記述9組、限定資料5組。後者5組は当初設計の分析準備HOLD。合計6810行（異なる粒度を含む）。

## D群 A01-1（消防庁・週次消防本部サンプル）追加 2026-12-16T00:58:22.408+09:00

- [d_group_fdma_policy_weekly_20261216.csv](d_group_fdma_policy_weekly_20261216.csv)：候補74（P01-6×A01-1）、142（P01-7×A01-1）の週次結合パネル5,408行。52消防本部・47都道府県・104週。
- [d_group_fdma_policy_weekly_qa_20261216.json](d_group_fdma_policy_weekly_qa_20261216.json)：原本Blob、政策Blob、出典不一致2週、秋田市の欠測1セルと内訳不一致1セルを保存。
- 正式品質・論文採用はHOLD。消防本部標本を都道府県の全救急搬送件数とみなさない。観測本体observations.csvには未統合であり、別パネルとして保持。

## 救急搬送困難（候補74・142）の修正候補
2026-12-16T01:30:49.195+09:00（JST）。[固定CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/b7369b52dd6e87cb82216c8630f122b9cdf29644/data/analysis_ready/DOT_A01_1_FDMA_POLICY_WEEKLY_CORRECTED_20261216.csv)は秋田市の3月7日週の原表空欄・3月14日週の1件を修正済み。[照合証拠](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/864e4fac46fa89305b4d9cf43e34a636f0841276/data/audits/DOT-AUD-20261216-218_FDMA_CORRECTED_PANEL_READBACK.json)。既存要約は両週を除外した旧入力版で、修正候補と混用しない。自動実行には未接続、HOLD維持。

### 訂正入力の適用
DOT219：修正後CSVとQA、週フラグの検証処理を同じコミットで適用。入力CSV SHA-256 `43ae0adbfa897db7dfc38952d0e14d3fdb5d3f032af1b9811d316fbf2d8cd064`。3月7日週は原表空欄のため除外、3月14日週は照合済み。既存のFDMA要約は旧入力から保存されたため、修正後の集計とは区別する。CI再実行なし。HOLD維持。

### FDMA訂正後の記述成果物
2026-12-16 02:30 JSTに既存の集計処理のみ再生し、[訂正後の成果物](../analysis_results/methodology_v12_fdma/summary.json)を保存。3月7日週は不完全で比較不可、3月14日週は52本部の有値で3,764。旧版はGit履歴に保持。回帰・統計的推論や正式採用への移行はしていない。

## 全死因死亡者数（H01-1）の結合訂正と新規外来分析（2026-12-16T09:48:25+09:00）
- [訂正・再計算監査](../../management/ALLCAUSE_CORRECTION_AND_OUTPATIENT_ANALYSIS_20261216.md)。
- 候補448・498は旧統合表に誤った全死因死亡者数が格納されていたため、27か月×2候補＝54セルを別の死亡数結合表で訂正した。2022年9〜12月の計8観測は訂正裏付けがなく、報告制度移行期でもあるため除外。
- `observations.csv` は **5009行／37候補**。候補448・498は各27行、2020-06〜2022-08、`batch.csv` と入力数整合PASS。
- [全国月次22候補の照合](../analysis_results/methodology_v12_new_monthly_reconciliation/source_reconciliation_22.csv)：計659行。既存16候補は一致、全死因死亡数の誤結合2候補は修正済み、外来患者数4候補は37組とは独立に探索分析。
- [訂正2候補＋外来4候補の24モデル](../analysis_results/methodology_v12_new_monthly_reconciliation/corrected_and_new_6_sensitivity.csv)。
- 誤結合に基づく候補448・498の旧統計結果・旧描画は論文で使用しない。新しいスクリーニングは探索用のままHOLD。正式採用0。

## 企業倒産（全国月次・10業種）の追加分析（2026-12-16T09:54:00+09:00）
- [新規業種別倒産結合表](national_month_industry_bankruptcy_join_20261216.csv)：候補429/479/529、計610業種・月行。元の倒産原典候補の数値と610/610一致、欠落0。正式QAはHOLD。
- 各月の全国感染指標を10業種へ重複記録したため、610件を独立標本とは扱わず、10業種合計の全国月次23か月（候補429）・19か月（479/529）で分析した。
- [新規分析12モデルと記述統計・前年同月比較](../analysis_results/methodology_v12_bankruptcy_industry/)：12/12探索的モデル成功。水準値と月次一次差分では関連の有意性が一致しない。因果推論・正式図表掲載不可。
- [研究監査記録・出典・JST](../../management/BANKRUPTCY_INDUSTRY_ANALYSIS_AUDIT_20261216.md)。既存37組の正式実行セットは変更しない。
