# COVID-19 Pandemic Research

## 最上位研究計画（ユーザー承認済み・2026-11-29 JST）

本節は下記の旧方針および他の既存計画に優先する。研究目的：日本の感染症対策の利益・損失・間接的影響・負担の分布を検証し、将来の感染症対策に反映する。拡張版27管理領域を基準とし、日次・週次・月次を優先。行政統計、先行研究、補足資料、政策強度、政策効果推定値を取得対象とする。既存データ・コード・監査記録を維持し、新計画に従い再利用する。データ取得・検証を優先し、ユーザーの明示的再開指示まで統計分析を禁止する。GitHubのみを正本とし、NotionにJST付き進捗を記録する。ユーザーの指示なしに変更しない。27領域の個別一覧は承認済み拡張版原文を参照し、未取得の場合は推測で補わない。


## 2026-11-29 研究データ集約監査

[集約の最終監査](docs/audits/RESEARCH_CONSOLIDATION_CLOSEOUT_20261129.md)と[不足データ台帳](data/metadata/consolidation/acquisition_gaps.csv)を参照。

最新の実測値と残作業は[品質監査報告書](docs/DATA_QUALITY_REPORT.md)、台帳・再現手順・分析資料への入口は[研究データ管理](docs/RESEARCH_DATA_MANAGEMENT.md)を参照。

新型コロナウイルス感染症パンデミックにおける医療面・倫理面の問題を、既存データと公的資料に基づいて分析し、将来のパンデミック対策を検討する研究。

## Research Objectives

1. パンデミックによる医療負荷を検証する。
2. COVID-19以外の医療への影響・アクセスの変化を検証する。
3. 権利、公平性、自律性に関する倫理的課題を整理する。
4. 政策決定の透明性と説明責任を検討する。
5. 医療面・倫理面の知見を統合し、将来の対策を提案する。

## Repository Structure

- `MASTER_01_Epidemiology/`: 日本版・疫学5指標と流行波情報のGitHub集約先
- `data/`: 全研究共通のデータ管理とメタデータ
- `src/`: 再利用可能な分析コード
- `analysis/`: 研究課題ごとの分析
- `notebooks/`: 探索・説明用ノートブック
- `results/`: 確定した分析結果
- `docs/`: 研究設計・方法・証拠・判断記録
- `audit/`: データ取得・検証・ハッシュ記録
- `tests/`: テスト

## Data Policy

- **All subsequent data collection must be rebuilt from original sources.** Existing processed datasets and historical extracts are reference/audit material only, not inputs to new canonical datasets, unless the user explicitly approves an exception. See [DATA_COLLECTION_REBUILD_POLICY.md](docs/DATA_COLLECTION_REBUILD_POLICY.md).
- 原データおよび保護対象MASTERは、利用条件と保全条件を確認するまで登録しない。
- 取得・加工・監査・採否の状態を区別し、未検証の成果物を確定データとして扱わない。

## Research Records and Source of Truth

- **研究の取得状況・整理状況・進捗の唯一の正本は、このGitHubリポジトリとする。**
- 現行の進捗スナップショット：[docs/GITHUB_CANONICAL_PROGRESS_20261125.md](docs/GITHUB_CANONICAL_PROGRESS_20261125.md)
- プロジェクト全体の短い状態：[PROJECT_STATUS.md](PROJECT_STATUS.md)
- 参照文献・参考文献・データ取得元の正本は `docs/references/references_master.csv` とする。管理方法は [docs/references/README.md](docs/references/README.md) を参照。
- 新規出典・書誌情報・URL・参照日（JST）、取得コード、監査結果、データ辞書、判断理由はGitHubに記録する。
- Notionは研究目的・倫理的判断・研究設計等の参照用とし、進捗・取得状況の二重管理には使用しない。過去のNotion進捗記録は履歴であり、現在の状態を示す正本ではない。

## Daily indicator analysis files

GitHub is the canonical basis for subsequent analysis. Japanese epidemiology indicators and wave information are organized under [`MASTER_01_Epidemiology/`](MASTER_01_Epidemiology/README.md). The folder contains the five indicators, weekly wave aggregation, provisional wave boundaries, methods, audits, and a dedicated file manifest/data dictionary. Existing files are not automatically approved for new canonical analysis; follow the rebuild policy and each dataset's audit status.

## Research workflow

- The integrated operating procedure for GitHub, source acquisition, validation, and analysis is documented in [RESEARCH_WORKFLOW_PLUGIN_INTEGRATION.md](docs/RESEARCH_WORKFLOW_PLUGIN_INTEGRATION.md).


## 成果物管理の正本（2026-11-29）

[GitHub中心の成果物管理方針](docs/GITHUB_FIRST_STORAGE_POLICY_20261129.md) — Google Driveは一時保管・確認用。研究成果・進捗の正本はGitHub。既存成果の移管と統合索引整備は未完了。

- [成果物整理の進捗・棚卸し台帳（2026-11-29）](docs/STORAGE_CONSOLIDATION_STATUS_20261129.md)

2026-11-29 追補。GitHubから20ファイル、Driveから監査集計1ファイルを復旧・移管した。代表台帳とA～F判定を登録した。 [最終レビュー](docs/audits/RESEARCH_CONSOLIDATION_PR6_FINAL_REVIEW_20261129.md)
