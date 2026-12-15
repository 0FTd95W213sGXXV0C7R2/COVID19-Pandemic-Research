# 分析入力確定データ・管理ページ

更新日時（JST）：2026-12-16T00:26:33.817+09:00

ここは分析入力として確定したデータの集約先。正式品質PASSや論文採用を意味しない。現時点の全観測はHOLD、探索分析専用。

## 最新データ

| ファイル | 内容 |
|---|---|
| [observations.csv](observations.csv) | 結合済み数値 5017行 |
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

全51候補に数値資料あり。探索統計37組、記述9組、限定資料5組。後者5組は当初設計の分析準備HOLD。合計6818行（異なる粒度を含む）。
