# C04：2026年12月1日　公開原表の取得・検証・転記の統合結果

記録日時（日本時間）：2026-12-01T12:37:06+09:00

## 出典資料と取得の範囲
- 中小企業庁「倒産の状況」：https://www.chusho.meti.go.jp/koukai/chousa/tousan/index.html
- 中小企業庁2025年版「中小企業白書」：https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html
- 年次企業倒産Excel・第1-1-60図：https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_60.xlsx
- 月次倒産従業員規模別Excel・第1-1-61図：https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_61.xlsx
- 年次休廃業・解散Excel・第1-1-62図：https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_62.xlsx
- 2026年10月版の公式月次統計：https://www.chusho.meti.go.jp/koukai/chousa/tousan/bankruptcy.xlsx?202610

## 成果と検証

| 出力 | 範囲 | 確認した品質 | 位置 |
|---|---|---|---|
| 年次倒産（TSR） | 暦年2017～2024、8値 | 原Excelの年ラベル・セル・原本SHA256、2024年10,006件等の本文照合 | data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.csv |
| 年次休廃業解散（TDB） | 暦年2017～2024、8値 | 別原Excelの年ラベル・セル・原本SHA256、2024年69,019件等の本文照合 | 同上 |
| 月次倒産（TSR） | 2022年1月～2024年12月、36値 | 各月の元6区分の値とセル座標、月軸36・年次合計3年一致 | data/metadata/c04/c04_2022_2024_monthly_bankruptcy_original_cells_20261201.csv |

**重要**：月次36値は第1-1-61図の各月6区分から算術的に合計した**復元値**。原Excelの月次総数をそのままコピーした値ではない。異なる2026年版Excelの年計と対応するかの独立照合は今後の作業であり、同一年度合計・年次表との照合が完了している段階と区別する。

2026年10月版統計原本、白書第1-1-60/61/62図の合計4ファイルはHTTP200、ZIP CRC、XLSX判定、シート形状、SHA256を確認済み。原本は一時的にGitHub Actions実行環境で扱い、著作権・第三者の再配布権限の不確定性から公開リポジトリにXLSX全体を置かない。数値事実・ファイル出典・セル座標とSHA256を公開台帳に保存。

## 採用・解釈の制限
- TSR倒産とTDB休廃業・解散は異なる対象・定義。単純合算はしない。
- 倒産件数の負債額1,000万円以上という調査下限を保持。
- 2024年度と2024暦年を同一視しない。2017～2021月次系列は未取得。月次休廃業・解散も未取得。
- 元の年次数値を恣意的に按分して月次系列の欠損を埋めない。社会政策との相関・因果効果は推定しない。
- 資料出所に第三者著作物を含む場合の利用条件確認を維持し、行政機関への照会は行わない。
- 本研究への正式採用・統計分析は、上位計画のゲートに従い保留。

## 再現性・監査記録
- data/metadata/c04/c04_primary_source_links_probe_20261201.json
- data/metadata/c04/c04_original_official_workbook_structural_audit_20261201.json
- data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.json
- data/metadata/c04/c04_2022_2024_monthly_bankruptcy_original_cells_20261201.json
- scripts/c04_primary_source_link_probe.py
- scripts/c04_official_original_xlsx_audit.py
- scripts/c04_whitepaper_source_cell_transcribe.py
- scripts/c04_monthly_bankruptcy_source_cells.py

ワークフローの成功記録：
- https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46568921559
- https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46569088880
- https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46569322129
- https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46569650238

行政機関への照会なし、統計分析なし。
