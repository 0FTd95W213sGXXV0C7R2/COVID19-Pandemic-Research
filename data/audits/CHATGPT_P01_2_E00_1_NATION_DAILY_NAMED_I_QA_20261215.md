# 109項目研究／P01-2 × E00-1 全国日次・用途別統合QA（限定）

記録日（JST）：2026-12-15（正確なこの監査の実行時刻は独立取得していない。JPSRE能力確認の時刻は `2026-12-15T14:34:17.768+09:00`）。
起点ブランチ：`research/acquisition-qa-r142`、最初に確認したHEAD：`4fdc3931839a6e5b6ee90933dc252fa0d071b2ac`。

## 範囲
全109項目は維持し、本監査は[共通基盤](../management/ANALYSIS_COMMON_BASE_20261215.md)のJ01「P01-2 × E00-1 全国・日次の**記述的な日付結合**」という一用途に限る。感染抑制効果・政策因果効果・人口率・属性差は対象外。

## 使用した保存原本
- P01-2: `data/policy/verified/oxcgrt_jpn_compact_national_v1.csv`（Git blob `2d73e4610c9e1533ad95dfeedbe3265b0df312da`、1,096行・56列）、JPN/NAT_TOTAL、2020-01-01～2022-12-31。値の列は `StringencyIndex_Average`。既存独立原本監査：[P01_SEVEN_CONDITION_QA_20261208.json](P01_SEVEN_CONDITION_QA_20261208.json)。上流原本：<https://github.com/OxCGRT/covid-policy-dataset/blob/main/data/OxCGRT_compact_national_v1.csv>。この段階で上流の再ダウンロードはしなかった。
- E00-1: `data/raw/research/r143/E00-1.csv`（Git blob `0c5cc6b9c407230a5a2530bb784ddaaeda8e3de6`、1,209行・49列）、元公表 `Date,ALL`。厚労省全国・報告日2020-01-16～2023-05-08。原資料URL：<https://covid19.mhlw.go.jp/public/opendata/newly_confirmed_cases_daily.csv>。既存監査：[ORIGINAL_SOURCE_BATCH_R144_20261208.json](ORIGINAL_SOURCE_BATCH_R144_20261208.json)（当時の公式取得JSTと原本SHA）。既存研究用系列 `MASTER_01_Epidemiology/data/01_New_cases/national_new_cases_daily_20200116_20230508.csv`（Git blob `013a4d25a456eacac3a26e0058c3780135bb3ef1`、1,209行・2列）。
- 最新109項目正式台帳：[CODEX_ISSUE20_QA_ADOPTION_109.json](CODEX_ISSUE20_QA_ADOPTION_109.json)。P01-2とE00-1はそれぞれ S=PASS, C=COMPLETE, I=NOT_ASSESSED（今回まで）。

## 本ターンの再現可能な検査結果
1. 原本CSVを各ファイル全量読み取り、見出しから `CountryCode`, `Jurisdiction`, `Date`, `StringencyIndex_Average`, `ALL` を特定。政策日付YYYYMMDDと陽性報告日付YYYY/M/DをISO日付へ正規化。
2. 期間の共通部分は2020-01-16～2022-12-31の**1,081日**。期待カレンダー日数1,081、両系列が一致する日付1,081、日付欠落0、各系列の日時重複0、地域識別子の不一致0。
3. P01-2の共通範囲の政策指数：非数値0、最小2.78、最大55.09。E00-1の共通範囲：整数以外0、負値0。政策の共通期間外15日、陽性報告の共通期間外128日は結合済みとしない。
4. E00-1の保存公式原本 `ALL` と研究用 `New_cases` を全1,209日で独立の日付照合：**1,209/1,209一致**。元公式CSVの列幅不一致0。
5. 共通期間の陽性報告数を整数加算：29,167,191人。これは報告日別公表件数の単純和であり、重複感染を除いた固有人数や政策効果ではない。
6. 例：2020-01-16 指数2.78／新規報告1、2021-01-01 指数48.15／新規報告3249、2022-12-31 指数33.33／新規報告107104。いずれも保存CSVの値。
7. 同一日付であることは感染から報告までの遅延0日を意味しない。指数は政策強度で、実施・遵守の測度ではない。

## JPSRE v20 本ターンの検証
- `get_service_capabilities` 成功：検査JST `2026-12-15T14:34:17.768+09:00`。原本取得・所有者保存・CSV処理は能力状態AVAILABLE、サービス全体のqualityStateはHOLD。
- `search_saved_files` で厚労省の当該URLを所有者索引のoffset0,32,64から検索。各32件を走査、候補0、最終nextOffset96、**indexedScanComplete=false / coverageComplete=false**。非発見は原本不存在を示さない。
- `preview_official_csv` は `TOOL_EXECUTION_FAILED`、公式サイトへの再到達・現在版のHTTPバイト比較は今回未完了。公式CSVの再ダウンロードは実行していない。
- GitHub上の既存原本照合とJPSREのライブ公式原本QAは区別し、失敗を隠さない。

## QA判定
- **保存原本に限る「同日×全国の記述的な2列結合」のI-QA = PASS_FOR_NAMED_USE（限定）**。日付・国・系列定義・値型を明示し、全1,081日を検証。これは元109項目の全研究要求や統合分析PASSを意味しない。
- P01-2とE00-1の**既存S=PASS/C=COMPLETEを据置**。新しいS-PASS件数増分なし。
- A-QA = NOT_ASSESSED（統計モデル未実施、効果推定未実施）。政策因果効果／感染抑制効果のIはNOT_ASSESSED。
- 109件の旧判定・全研究項目・他用途のI状態は変更なし。旧109正式台帳は本監査では書き換えない。

## 次の行動
実際の分析に先立ち、政策制定日と適用日、感染確認日と報告日、検査・報告定義の変更をモデル仕様として固定する。因果推論は独立したI/A審査で扱う。今回の1,081行は新CSVとして無断保存せず原本から再構築可能な規則と結果のみ記録する。
