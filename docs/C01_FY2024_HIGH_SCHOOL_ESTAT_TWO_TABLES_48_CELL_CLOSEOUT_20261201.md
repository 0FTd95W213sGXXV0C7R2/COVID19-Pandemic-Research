# C01：2024年度高校のe-Stat 5-1-1・5-1-2 原Excel／文科省改訂PDF 直接照合

記録日時（日本時間）：2026-12-01T13:59:05+09:00

## 対象・原典

文部科学省『令和6年度児童生徒の問題行動・不登校等生徒指導上の諸課題に関する調査結果』（2026年1月16日修正版）：https://www.mext.go.jp/content/20260116-mxt_jidou02-100002753_1_3.pdf

- e-Stat 5-1-1（国公私立別）：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040366367 、原Excel `data/raw/education/c01/estat_fy2024/mext_c01_fy2024_high_school_5_1_statInfId_000040366367.xlsx`。16,720バイト、SHA256 `575d1323a3a271658bc6b09017ad1e039e9921884853f4934e234eb92d383bfc`。
- e-Stat 5-1-2（欠席期間別実人数）：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040366368 、原Excel `data/raw/education/c01/estat_fy2024/mext_c01_fy2024_high_school_5_1_2_statInfId_000040366368.xlsx`。36,800バイト、SHA256 `0e9bba2d1df0bc612bcf4929b33951bf702096d92f25170c298a70cc5cf8ba85`。
- 元PDFの研究台帳：`data/metadata/c01/c01_fy2024_high_school_absence_original_pdf_cell_audit_20261201.csv`。

## 直接照合の結果

| 表 | 検証設置者 | 比較フィールド | 対象セル | PDFと原Excelの一致 | 備考 |
|---|---|---|---:|---:|---|
| 5-1-1 | 国立、公立、私立、計 | 在籍、病気、経済的理由、不登校、その他、理由別長期欠席計 | 24 | 24 | Excel行13/16/19/22、見出しD/E/F/G/L/M列 |
| 5-1-2 | 国立、公立、私立、計 | 欠席30～49日、50～89日、欠席90日以上の出席11日以上／1～10日／0日、不登校総計 | 24 | 24 | 『全・定合計』の行7/8/9/10、人数D/F/H/J/L/N列、割合の列は除外 |
| **合計** | | | **48** | **48** | 不一致0 |

- 5-1-1検証：`data/metadata/c01/c01_fy2024_high_school_estat51_direct_source_cell_reconciliation_20261201.json`。Actions https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46579085802 （success）。
- 5-1-2検証：`data/metadata/c01/c01_fy2024_high_school_estat512_direct_pdf_excel_reconciliation_20261201.json`。列名修正後の再実行 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46579523314 （success）。
- 5-1-2原本取得 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46579517303 （success）。
- 2表ともダウンロード後にSHA256を検証し、Excelの設置者行・単位・項目名を検査してからPDF値と直接比較。単純な数値の全シート検索と正式な原セル照合を区別した。

## データ辞書の修正（重要）

元の2024年度高校CSVでは、欠席期間別の後半3列を誤って `nonattendance_90_179`、`nonattendance_180_299`、`nonattendance_300plus` としていた。しかし表5-1-2の原Excelシート `高校長欠(5-1-2)` 5行目・6行目は以下の定義であり、旧ラベルではない。

1. `nonattendance_90plus_attendance_11plus`：欠席日数90日以上で**出席日数11日以上**。
2. `nonattendance_90plus_attendance_1_10`：欠席日数90日以上で**出席日数1～10日**。
3. `nonattendance_90plus_attendance_0`：欠席日数90日以上で**出席日数0日**。

該当変数名のみを訂正。元の人数（全国8,312・1,310・466人）は変更なし。更新したCSV・元データ監査スクリプト・直接照合スクリプトの再実行で**24/24**セル一致を確認。旧ラベルに依存する下流コード・二次資料があれば、新名に更新する必要がある。

## 採用条件と制約

- **2024年度高校の該当2表について、原Excelと改訂PDFの48セルが一致**することを確認。高校の不登校総数67,782人、理由別長期欠席計103,608人の出典一致は支持される。
- このことは2017～2023年度の訂正対象の完全網羅、年度横断定義の一致、e-Statのその他の関連表の一致を証明しない。2017～2024年度の正式な研究分析用時系列への自動昇格は保留。
- 2020～2022年度の独立理由「新型コロナウイルスの感染回避」と不登校区分を混同しない。学校種間の生徒母集団を無条件統合しない。
- e-Stat公開原本のSHA256と研究に必要な検証記録を保全。第三者再配布等の利用条件に関する独立の権利確認を行ったとは主張しない。
- 本研究独自の統計分析、効果推定、行政機関への直接照会は実施しない。

## 次工程

2017～2022年度の8件の正誤表の対象表・対象セルの網羅的監査（不登校人数と不登校要因の区別）、2020～2023年度の高校欠席期間別詳細セルの照合、2024年度分との定義クロスウォークの完成。
