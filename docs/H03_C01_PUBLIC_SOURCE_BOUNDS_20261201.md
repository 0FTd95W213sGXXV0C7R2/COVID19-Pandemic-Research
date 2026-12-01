# H03・C01：学校保健統計と教育不登校の公式一次資料の取得ゲート

記録日時（日本時間）：2026-12-01T13:23:02+09:00

## H03：学校保健（裸眼視力）
- 文部科学省の学校保健統計2025年度版『学校種別　疾病・異常被患率等の推移（昭和23年度～令和7年度）』Excel元ファイルを取得： https://www.e-stat.go.jp/stat-search/files?stat_infid=000040409506 、実際のダウンロード `fileKind=0` 。
- 原本 `data/raw/child_health/h03/mext_school_health_2025_history_statInfId_000040409506.xlsx` は267,574 bytes、SHA256 `d9c4f95134f7db4e290653956feedefb085c561a2b32909aa256adc58e961684`。元Excel12シートの構造・裸眼視力見出しを監査。
- 1948年度（昭和23年度）からの連続行と和暦省略を照合し、**全12シート×2017～2024年度＝96件の原表年ラベル位置を確認**。`data/metadata/h03/h03_school_health_year_rows_2017_2024_20261201.json`。年次ヘッダーが「29年」「30年」「令和元年」「2年」などのため、年号完全一致のみで欠測と誤判定しない。
- 学校保健統計の裸眼視力は医学的近視診断ではない。矯正者・非矯正者と各視力区分の分母や定義を原表注記ごとに確認するまで数値を採用しない。2020年度の実施時期にも注意する。
- 取得Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46574783989 、構造監査：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46574926763 、年軸監査：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46575211605 （いずれも成功）。

## C01：教育・不登校
- 文科省『児童生徒の問題行動・不登校等生徒指導上の諸課題に関する調査』年次原資料の公式一覧：https://www.mext.go.jp/a_menu/shotou/seitoshidou/1302902.htm
- 同調査の公式調査概要・対象範囲：https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/gaiyou/chousa/1267368.htm
- 年度別の訂正・更新は元表配布版ごとに確認：https://www.mext.go.jp/a_menu/shotou/seitoshidou/1300356_00003.htm
- 2017～2024年度の不登校（小中高校）の定義・30日以上欠席・病気等の除外・学年別母数・都道府県別表の最細公表粒度を確認してから公表数を取得する。
- **C01の原資料のバイナリおよび2017～2024年度の元表セルは今回未取得**。掲載ページへのリンク発見は数値取得済みを意味しない。

学校保健の2020年度の健診条件、不登校の年度定義と疾病欠席者の分類を統合しない。行政への照会なし、統計分析停止。


---

## H03・2017～2024年度の裸眼視力原表セル取得（2026年12月1日、JST 2026-12-01T13:27:20+09:00）

前節の『数値を採用しない』は前工程時点の状況。**現在は原本Excel内の原表数値セルを転記保存済み**。分析への正式採用は未了。

- 文科省e-Stat公式Excel：`statInfId=000040409506`、原ファイルのSHA256 `d9c4f95134f7db4e290653956feedefb085c561a2b32909aa256adc58e961684`。対象は幼稚園・小学校・中学校・高校の4学校種×計・男・女3区分×2017～2024年度8年。
- 裸眼視力関連の公表13列（B～N）×12シート×8年度の**1,248セルを転記**。数値セル **1248**、非数値・欠測セル **0**。数値は公表百分率であり、人数とは解釈しない。
- 原表K列『裸眼視力1.0未満 計』とL～N列の視力区分内訳について**96組を照合、丸め許容範囲0.031百分点を超えた組は0**。元の値を自動修正していない。
- **2020年度の健康診断実施時期・分母構成、視力矯正者/非矯正者の集計仕様は継続保留**。裸眼視力1.0未満は近視の臨床診断ではない。
- 原表セルCSV：`data/metadata/h03/h03_mext_2017_2024_vision_original_cells_20261201.csv`。照合JSON：`data/metadata/h03/h03_mext_2017_2024_vision_original_cells_20261201.json`。監査書：`docs/H03_MEXT_VISION_2017_2024_1248_CELL_AUDIT_20261201.md`。
- Actions： https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46575665382 とコード最適化後の https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46575762136 （両方成功）。
- C01の不登校原表は依然未取得。次優先として公式年次報告2017～2024年度の原本URL・訂正版を固定。行政照会・独自統計分析は引き続きしない。


---

## C01：不登校2017～2024年度の公的原本取得と2024年度原セル照合（日本時間：2026-12-01T13:39:56+09:00）

- **調査年度8年分の公式PDF原本すべて保存・SHA256確認済み**。元文科省ページ https://www.mext.go.jp/a_menu/shotou/seitoshidou/1302902.htm 。原PDFは`data/raw/education/c01/mext_school_guidance_absenteeism_fyYYYY_published_report.pdf`、原本照合台帳 `data/metadata/c01/c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json`。
- **過年度正誤表の9件すべて取得**。対象年度は2017・2018・2019・2020・2021（2件）・2022（2件）・2024。2023年度は当該一覧に正誤表なし。訂正通知の存在と各不登校数値の変更を同一視しない。`data/metadata/c01/c01_2017_2024_official_errata_pdf_register_20261201.json`。
- e-Stat政府統計コード`00400304`の**2024年度原Excel3表**（`statInfId=000040366333`、`000040366338`、`000040366344`）を取得・原本SHA/構造確認済み。このうち`000040366338`はExcelシートのグラフのみで、**通常セルには数値がない**。グラフから推測して原数字を転記しない。
- **2024年度の小学校不登校137,704人・中学校216,266人、合計353,970人**。欠席期間5区分の合計と学校種総数が3/3一致。e-Stat原数表`000040366333`。
- **中学校47都道府県別の長期欠席理由別4項目（疾病、経済的理由、不登校、その他）**を原表`000040366344`から転記。全国行・都道府県47行を照合し、理由別の公表内訳、国公私立別の公表内訳と各合計が一致。中学校全国不登校216,266人は学校種別欠席期間表と一致。
- データ：`data/metadata/c01/c01_2024_national_school_absence_period_original_cells_20261201.csv`、`data/metadata/c01/c01_2024_junior_high_prefecture_absence_reasons_original_cells_20261201.csv`、監査`data/metadata/c01/c01_2024_national_prefecture_source_cell_reconciliation_20261201.json`。報告`docs/C01_FY2024_SCHOOL_PREFECTURE_OFFICIAL_COUNT_RECONCILIATION_20261201.md`。
- 原資料取得Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46576255026 、e-Stat表：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46576512852 、正誤表：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46576629897 、セル監査：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46577206352 （すべて成功）。
- **品質ゲート**：2017～2023年度の正誤表の具体的対象欄と現在公表される年次原表の改訂差分は未照合。2024年度は2026-01-16修正版PDFを参照、e-Stat 2024年度公表Excelとは版差の可能性があるため数値別照合が必要。高校不登校、各学年の分母は次工程。
- 学校種別不登校は疾病・経済的理由・その他を含む長期欠席の全員数ではない。2020年度の欠席理由・新型コロナ感染回避の計上仕様を確認するまで同条件の8年時系列として採用しない。
- 行政への照会なし、統計分析停止。
