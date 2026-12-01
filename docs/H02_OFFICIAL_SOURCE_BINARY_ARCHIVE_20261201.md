# H02：警察庁2024年報・2017/2018年の図表原PDF一次資料の実取得

記録日時（日本時間）：2026-12-01T12:58:53+09:00

公式年報：https://www.npa.go.jp/safetylife/seianki/jisatsu/R07/R6jisatsunojoukyou.pdf
過去年報一覧：https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/hukushi_kaigo/seikatsuhogo/jisatsu/jisatsu_year_old.html

## 実際に取得された一次ファイル
- npa_2024: HTTP 200, bytes 570794, SHA256 6be72a5d166e91da78c9b8d75cd332713e9c2b51dc16ad5366b35d3d48222965, path data/raw/mental_health/h02/npa_2024_annual_confirmed_report.pdf, error None
- 2017_chart: HTTP 200, bytes 221346, SHA256 104fe90a6d25f9c5c246c84b85144b937ef730463133ecb1b2bddaa340bf3633, path data/raw/mental_health/h02/mhlw_2017_chart.pdf, error None
- 2018_chart: HTTP 200, bytes 95716, SHA256 f7db6b261c21e25469dd24c3fa2fdc40bde909dcf6665c4019cee10d2e675d67, path data/raw/mental_health/h02/mhlw_2018_chart.pdf, error None

PDFのテキスト層・表ページの構造を点検し、**この工程では月別人数の確定値をまだ抽出していない**。
警察庁年報の月別数値と、人口動態統計の自殺死亡は対象・計上時点が異なるため代入不可。
2016～2022年を対象に2024年12月の訂正告知がある。対象表・版の差を確認するまで2017/2018月次を無条件採用しない。
行政機関への照会なし、研究統計分析なし。

構造ログ：data/metadata/h02/h02_official_2017_2018_chart_and_2024_pdf_probe_20261201.json
