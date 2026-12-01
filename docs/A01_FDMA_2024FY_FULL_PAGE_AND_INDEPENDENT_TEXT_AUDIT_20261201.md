# A01：102ページ全体の構造検査と15,912数値セルの別エンジン照合

統合報告記録日時（日本時間）：2026-12-01T11:52:18+09:00

## 結果

- **消防庁原PDF 51週 × 2ページ＝102ページ**：各ページ文字層・注記・ページ寸法・画像オブジェクト・ベクトル描画・PDF注釈を調査。102/102件SCREENED、解析エラー0。
- 102ページの文字層で訂正関連語の検出0、権利関連語の検出0、速報・暫定等の記載102ページ。
- 画像オブジェクトまたはテキスト不足を基準とする自動要注意ページ0。これは**視覚的な注記の不存在を保証しない**。
- 既存PyMuPDF抽出から得た暫定CSVの数値を、**別エンジンPoppler pdftotext -bbox-layout** で保存PDFから独立再抽出した。
- 51週 × 52消防本部 × 6数値列＝**15,912セルすべて一致、不一致0、解析不能0週**。
- 51週すべて原PDF SHA256を取得マニフェストに照合した。今回の抽出検査でも51/51件一致。

## 実行時刻・根拠

- 102ページ検査記録：2026-12-01T11:49:04+09:00 JST
- 別エンジン数値照合記録：2026-12-01T11:51:47+09:00 JST
- 102ページ検査JSON：data/metadata/a01/fdma_2024fy_all_pages_exception_inspection_20261201.json
- 102ページごとの検査CSV：data/metadata/a01/fdma_2024fy_all_pages_exception_inspection_20261201.csv
- 15,912セル照合JSON：data/metadata/a01/fdma_2024fy_poppler_independent_numeric_audit_20261201.json
- 不一致検出リスト：data/metadata/a01/fdma_2024fy_poppler_independent_numeric_audit_20261201_issues.csv
- 数値照合の処理：scripts/a01_fdma_poppler_numeric_audit.py
- ページ検査の処理：scripts/a01_fdma_inspect_all_pages.py
- Actions： https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46563886676 （102ページ）
- Actions： https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46564211559 （15,912セル、修正版成功）
- 初回Poppler実行は表外数字を拾う座標条件で51週を解析保留とした。原本値の不一致ではなく座標抽出処理の不備。処理範囲を修正して再実行し成功した。初回失敗は次のActionsに保全：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46564097444

## 監査基準：確認と未確認を分離

**機械検証済み**
1. 51週のPDFバイナリは現行公開版とSHA256一致（別工程）。
2. 102ページの文字層・PDF内部構造を走査（今回）。
3. 15,912数値セルをPyMuPDFとPopplerという別抽出エンジンで比較し一致（今回）。
4. 消防本部名125件について保存画像の生成・AI判読・再現性検証を完了（別工程）。
5. 隣接50週×52本部×2項目、5,200セルの比較は一致（別工程）。

**未確認・保留**
1. PDF全102ページの人間による視覚点検、個別の利用許諾表示が画像化・ベクトル描画で存在しないことの確認。
2. 15,912数値セルの**画像表示からの独立数値読取り**。本工程は2つの文字抽出エンジンの比較であり視覚的読取りではない。
3. 初回公表以降の歴史的な訂正・差し替え履歴の完全性。公開サイトに訂正表記がないことや現在のPDF一致では証明できない。
4. 速報値に伴う定義上の制約、分子・分母の一致、週・消防本部単位の正当な対応付け。
5. 名称125件の人間による独立レビューと正式採用判断。

**品質ゲート：human_visual_verified=false、review_decision=PENDING、正式採用0件、統計分析停止。** 保存原PDF・保存PNG・暫定CSV・元の125件レビューキューは変更していない。

一次資料：消防庁各週PDF。URLは data/metadata/a01/fdma_2024fy_pdf_version_coverage_20261201.csv を参照。消防庁一般利用条件：https://www.fdma.go.jp/about/others/post3.html

## 次工程
未確認事項に優先度を付け、画像上の脚注・権利表示の視覚的検査、速報値の定義・分子分母監査、必要な人間による独立確認に進む。完全な過去版が得られない場合は訂正履歴の有無を未確定のまま記録し、証拠のない「訂正なし」を主張しない。
