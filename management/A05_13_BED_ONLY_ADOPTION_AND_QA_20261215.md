# A05-13 病床先行採用・新基準QA
記録日時（JST）：2026-12-15T15:56:56+09:00（時刻取得時点）
ユーザー明示承認：病床データのみ先行採用し、実働職員数・勤務時間は後日追加。109項目と旧判定履歴は維持。病床は実働医療資源全体の代理指標。
## 新基準第2・8節による既存証拠再監査
対象：厚労省2024-03-27 00:00、47都道府県、全体・中等症II・重症の即応/確保病床6列、F/G/L/M/R/S 9:55。公式URL https://www.mhlw.go.jp/content/001238244.xlsx 。公表2024-03-29。
原本25689 bytes、blob e37c56838806e45d8a81539da29dd0450c4aa939、SHA256 e060effe433db80cfd1d6ff3bf3910f1275fc5860fd4cebd93b9ec5f72abf9af。既存独立読戻し一致。XML対openpyxl全282/282一致、数値108、記号174、ゼロと区別。リスクA、全数照合につき標本追加不要。取得バッチ完了2026-11-19T15:13:29.718445+09:00、個別取得JSTは不明（厳密な取得日時要件の残存注記）。
判定：既存限定S-PASSを維持（6列・1版のみ）。病床時系列全体は未認定、C=PARTIAL_ACQUISITION、I=NOT_ASSESSED、A=NOT_AUTHORIZED。職員不足を病床Sの失格理由としない。個別取得日時の欠落は隠さず、必要なら取得記録確認。全体件数の加算は正式台帳確認まで保留。研究範囲差：他時点・施設粒度・職員・勤務時間、記号の実数補完禁止。
## 証拠
- [QA規程](QA_STANDARD_20261214.md)
- [限定原本監査](../data/audits/CHATGPT_A05_13_20240327_ORIGINAL_282_BED_CELLS_SCOPED_SOURCE_PASS_20261215.json)
- [独立全数監査](../data/audits/CODEX_A05_13_OPENPYXL_ALL_282_CELL_QA_20261215.json)
- [職員範囲監査](../data/audits/CHATGPT_A05_13_2024_WORKFORCE_SOURCE_SCOPE_AND_INTEGRITY_GATE_20261215.json)
本記録は既存監査証拠の再評価であり、新規バイナリ取得・再計算・統計分析ではない。

## 2026-12-15 JST 追加監査：週次171原本の保存証拠三者照合
確認日（JST）：2026-12-15（本ターン。正確な時分秒は未取得）
監査対象：研究ブランチ `research/acquisition-qa-r142` の保存済み3ファイル。
- `data/metadata/mhlw/weekly_inpatient_survey_manifest.json`
- `data/audits/mhlw/weekly_inpatient_survey_audit.json`
- `data/metadata/a04/source_cell_verification_audit.json`
照合方法：3ファイル全171レコードを`snapshot_date`/`date`で一対一対応させ、出典SHA-256、原本保存パス、47都道府県数を項目別比較。3ファイルの記録は各171件・日付重複0件、**全171原本の記録上のSHA・保存パス・都道府県数の不一致0件**。9スキーマ別件数は2/10/1/10/29/40/32/21/26（計171）。範囲2020-12-23～2024-03-27。構造記録の照合であり、本ターンに全171原本バイナリを再取得・再ハッシュ・独立原値監査したわけではない。
過去の原本監査`source_cell_verification_audit.json`の状態は`raw_sources_sha256_verified_cells_extracted_not_adopted`、週次系列`acceptance.weekly=hold`。同監査で抽出済みの入院患者セル8,037等は**病床容量セルの新基準S-PASSを意味しない**。したがって既存の2024-03-27病床6列282/282の**限定S-PASSは維持**し、それ以外の170時点については病床列ごとのS=NOT_ASSESSED（独立原値監査未確認）を継続し、推定で件数加算しない。
未完了ゲート：(1) 9スキーマ各期の病床容量に該当する正確な原票列・脚注・原セル範囲の固定、(2) 病床容量の独立原値標本（リスクA、有限母集団なら所定式、必要なら全数）、(3) 数値0と「－」及び修正履歴の区別、(4) 2024-02-02の掲載日と本文日付の差の保持、(5) 本来の週次原本Sと時系列接続Iを分離して判定。特に早期`最終フェーズにおける即応病床（計画）数`は現時点の即応病床数と**同一指標にしてはならない**。
出典：`docs/A04_WEEKLY_NINE_SCHEMA_SOURCE_NOTES_20261202.md`、`docs/audits/MHLW_HOSPITAL_STATUS_WEEKLY_SCHEMA_AUDIT_20261126.md`（研究ブランチ上）、厚生労働省 https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00023.html 。
分岐注意：`main`の既存成果を改変せず追加記録。完全な管理規程・詳細監査は`research/acquisition-qa-r142`に存在し、`main`とは履歴が分岐しているため、無条件のブランチ全体マージを行わない。

## 2026-12-15 JST追補：研究ブランチの後続全数S-PASSを正式参照
記録日時（JST）：2026-12-15T16:17:34+09:00（作業時刻基準）。本ファイルの旧「2024-03-27版以外の170版は未認定」という表記は**当時の履歴**であり、現在の正式ソース判定ではない。

- 新正式原本QA：[171原本×32,430病床セルの独立XML全数S-PASS](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/audits/A05_13_171_WEEKLY_BED_ORIGINAL_XML_QA_20261215.json)。GitHub Actions [成功実行](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/49486103410)を確認。
- 正式方針：[研究ブランチの管理ページ](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/A05_13_BED_ONLY_ADOPTION_AND_QA_20261215.md)。病床を先行採用し職員・時間は後日追加。
- 後続範囲監査：[2020-2024の3時代・171版のC/定義QA](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/audits/CHATGPT_A05_13_BED_171_COVERAGE_DEFINITION_QA_V2_20261215.json)。判定は**S=限定PASS / C=PARTIAL_ACQUISITION / I=NOT_ASSESSED / A=NOT_AUTHORIZED**。旧109項目集計は維持。

*mainとresearchブランチの全履歴を無条件マージしない。上記の最新証拠を優先する。*
