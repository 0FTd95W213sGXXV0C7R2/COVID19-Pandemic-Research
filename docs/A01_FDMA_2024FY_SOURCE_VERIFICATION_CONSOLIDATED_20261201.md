# A01 2024年度：消防庁一次資料・画像証拠の統合監査（2026-12-01）

記録日時（日本時間）：2026-12-01T11:36:55+09:00 JST（125行画像再現性検査完了時刻。統合報告の厳密な作成時刻ではない）

## 根拠と作業範囲

対象は2024-04-08～2025-03-24に開始する51週の、消防庁が公開する救急搬送困難事案の52消防本部抽出表。元データのCSV・保存PDF・保存PNGは変更していない。

### 原PDFバイナリ

1. 原本取得マニフェストの未登録5週（2025-02-10、02-17、02-24、03-03、03-10）を2026-12-01のGitHub Actionsで補完した。5/5週成功、PDFヘッダー・対象週・SHA256を記録。既存の46週と合わせ51/51週。
2. 現行の消防庁公式PDFを51週再取得し、GitHubに固定保存したPDFバイナリ及び各週のSHA256マニフェストと照合した。**51/51週 MATCH、差異0、取得失敗0**。
3. 検証時刻（日本時間）：2026-12-01T11:34:43+09:00。現行公開版と保存版がバイナリ単位で同一であることを確認。
4. Last-Modified（2025-10-09）はサーバーの応答情報であって、統計データ訂正日・初回公表日の証明ではない。過去の公表直後～保存前に訂正や差し替えがなかったことは未確認。

### 消防本部名の原PDF切出し画像

1. 暫定CSVとPDF文字層の名称差異125件について、7バッチ計125件の保存PNGをAI視覚判読し、候補名称一致125、非一致0、判読不能0と記録済み。
2. 2026-12-01に原PDFと画像のSHA256検証、同じ切出し座標アルゴリズムとPyMuPDF==1.26.5による画像再生成、対象行のPDF文字層の名称及び左側数値3欄とAI判読の比較を実行。**125/125件 PASS、要確認0**。
3. 検証時刻（日本時間）：2026-12-01T11:36:55+09:00。ここでのPASSは原本との紐付け・切出し再現性・行の位置補助数値が一致したことを表す。元の切出しロジックを再利用しているため、アルゴリズムから独立した人間の視覚判読を代替しない。
4. レビューキューの125件はすべて human_visual_verified=false、review_decision=PENDING。正式採用0件を維持。

## 品質ゲートと残課題

- **確認できたこと**：保存原PDF51週分が現行公開PDFと一致。PDF由来の保存PNG125件が元画像の切出しルールで再現でき、行の名称・数値3欄が一致。
- **未確定**：初回公表から現行までの全訂正履歴、各PDFに例外的権利表示がないことの個別確認、完全に独立した目視検証、15,912数値セルすべての図像独立確認。
- 消防庁サイトの原則適用規約（PDL1.0）に従い、二次配布・加工公表では出典・加工したことの表示等が必要。個別PDFの例外条件はなお監査対象。
- 分子・分母の定義/期間/消防本部単位の厳格な連結を完了するまで、救急搬送困難率・統計分析・政策効果評価に利用しない。正式採用0件。

## 監査証拠（GitHub main）

- 51週取得台帳：data/metadata/a01/fdma_2024fy_pdf_version_coverage_20261201.csv
- 5週の原本バイナリSHA256：data/metadata/a01/fdma_2024fy_pdf_binary_manifest_20250210.json
- 51週の再照合CSV：data/metadata/a01/fdma_2024fy_remote_binary_comparison_20261201.csv
- 51週の再照合JSON：data/metadata/a01/fdma_2024fy_remote_binary_comparison_20261201.json
- 125件の画像証拠再現性CSV：data/metadata/a01/fdma_2024fy_crop_provenance_recheck_20261201.csv
- 125件の画像証拠再現性JSON：data/metadata/a01/fdma_2024fy_crop_provenance_recheck_20261201.json
- 125件の承認待機表：data/metadata/a01/fdma_2024fy_name_visual_review_queue_20261130.csv
- 既存7バッチのAI判読記録：data/metadata/a01/fdma_2024fy_ai_visual_batch01_20261130.csv～batch07_20261130.csv

Actions実行記録：
- 5週原本確保：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46561875010
- 51週現行公開版照合：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46562079613
- 125件切出し再現性照合：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46562362735

一次資料：総務省消防庁公表PDF（各週のsource_urlは51週照合CSVに個別記載）。消防庁利用規約：https://www.fdma.go.jp/about/others/post3.html

## 次工程
1. 初回公開版・訂正通知・アーカイブ記録等を調査し、訂正履歴の不在を安易に断定しない。
2. 原PDFの画像を用いた候補先入観のない独立確認を実施する。人間の承認が求められる品質ゲートは人間だけが記録する。
3. 利用条件の例外表示と数値・定義・分子分母連結の検証を完了してから正式採用を判定する。
