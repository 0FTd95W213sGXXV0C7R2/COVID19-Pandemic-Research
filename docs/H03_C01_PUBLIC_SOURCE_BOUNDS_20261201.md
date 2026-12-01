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
