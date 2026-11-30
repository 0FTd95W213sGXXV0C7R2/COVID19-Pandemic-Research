# A01 消防庁搬送困難事案：44,308原セル独立検証と出動分母の一次資料探索

記録日時（日本時間）：2026-11-30T21:35:09.454+09:00

## 正本・依存
- 最上位研究計画：`RESEARCH_PLAN.md` と `docs/RESEARCH_DATA_ACQUISITION_MASTER_PLAN_20261129.md`。
- 原表：`data/raw/fdma/emergency_transport/coronavirus_data.xlsx`、SHA256 `bc586c494b32dd83c8d79c1ffd736e828ca208c93a7932667c5a606e1a6a4101`。
- 正規化候補：`data/processed/fdma/emergency_transport/weekly_long.csv`。
- 検証コード：`scripts/a01_fdma_original_cell_integrity.py`。成功した [GitHub Actions #46419790778](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46419790778)。
- 検証結果：`data/metadata/a01/fdma_weekly_source_cell_integrity.json`。数値44,307件、空欄1件、**原セル不一致0件**。原本に保存されたExcel数式731件も照合。原データ53行に記載終了日と7日間の期待期間に差がある（本部52と合計1）。
- 出力44,308行＝52本部詳細43,472行＋52本部合計836行。表構造とゼロ・空欄を保持。4シートの週数は261、261、157、157。

## 救急出動件数という分母の一次資料
- 2024年4月9日付消防庁 [各消防本部からの救急搬送困難事案に係る状況調査（抽出）の結果](https://www.fdma.go.jp/disaster/coronavirus-situ/items/coronavirus_kekka.pdf) の表では、対象52消防本部の「救急出動件数（今回、前週、前年同期）」が**消防本部別に掲載**されている。
- 2024年4月1～7日分の公表表上の52本部合計は、搬送困難事案2,680件、救急出動60,603件。PDF表から読み取った候補値であり、原PDFバイナリのSHA256検証、全本部行の転記及び原Excelとの原セル照合は未実施。率は計算しない。
- 2024年4月1～7日の出動分母が見つかったことは、2020～2025年の全期間・52本部全週の分母が揃ったことを意味しない。消防本部別の母集団と週範囲の同一性を証明してから比較する。
- 2024年4月1日開始週は、既存Excelの印刷終了日が4月8日、当該公式PDFは4月7日までである。原見出しを改変せず期間不一致の確認事項として保持。
- 消防庁の [2024年以降の公表一覧](https://www.fdma.go.jp/disaster/coronavirus-situ/post-1.html) と [2020年からの調査資料](https://www.fdma.go.jp/disaster/coronavirus/post-1.html) が収集入口。
- 出典探索台帳：`data/metadata/a01/fdma_weekly_denominator_discovery_20261130.json`。

## 未解決事項・判定
1. 公表済みPDFを時点・年度別に登録し、PDF原本SHA256、52本部の表と合計、各本部の週を独立に照合する。
2. 2020年4月27日の正式調査開始以前4週分の値の収集経緯を確認する。
3. 2024年4月の様式移行、日付印字異常、訂正履歴、利用規約を確認する。
4. 搬送・収容時間の一次資料は別指標として原本確認する。
5. **A01全期間の比率計算・統計分析は禁止。正式採用は保留。** 52本部の抽出指標は「搬送拒否・治療不能」を意味しない。
