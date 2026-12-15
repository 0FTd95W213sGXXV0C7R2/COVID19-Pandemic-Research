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
