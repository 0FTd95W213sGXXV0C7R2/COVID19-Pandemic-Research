# H01｜年齢×性別死亡統計の追加取得経路と人口分母の受入条件（2026-12-03 JST）

記録日（日本時間）：2026-12-03 JST。前回の原転記：2026-12-03 10:44–10:47 JST。本追補は資料探索・原資料の受入条件監査のみであり、統計的推定ではない。

## 現時点の確定した記録
- 2019/2024年の死亡人数（年齢26区分×男女×2年）は104セル、既存GitHub原転記CSVに保存。6/6の性別・男女計照合は差0人。今回104セルを再取得したものではない。
- 2017–2018年、2020–2023年の同粒度死亡人数312セルは未取得。補完・ゼロ代入しない。
- 2017–2024年の日本人人口分母は未取得。年齢調整死亡率、超過死亡、新規因果・政策効果モデルは実施しない。
- 2019/2024年の公式年鑑原Excel/PDFのバイナリ、年齢別全セルの原表画像照合、SHA-256はHOLDのまま。

## 今回確認した一次資料アクセス経路
1. 総務省統計局『第76回日本統計年鑑』第2章には、2024年「2-20 年齢、男女別死亡数及び死亡率」の公式Excel（公開ページ上22KB表記）が掲載されている：https://www.stat.go.jp/data/nenkan/76nenkan/02.html 。公式PDFの同表：https://www.stat.go.jp/data/nenkan/76nenkan/pdf/02.pdf#page=48。公開ページ・PDFの存在確認とバイナリ実取得は区別する。ウェブPDFページ画像取得はツール側で失敗したため今回は画像照合済みとしない。
2. 2019年の政府公開転記元は『第71回日本統計年鑑』2-20：https://www.stat.go.jp/data/nenkan/71nenkan/zenbun/jp71/book/pageindices/index109.html 。
3. 人口分母の母集団は死亡確定数の「日本国内の日本人」と揃え、全国・日本人人口・各歳・男女別・各年10月1日現在を第一取得候補とする。総人口と日本人人口は別系列。人口推計の方法：https://www.stat.go.jp/data/jinsui/1.html。2024年各歳/男女/日本人人口Excel：https://www.stat.go.jp/data/jinsui/2024np/index.htm。2023年も同形式：https://www.stat.go.jp/data/jinsui/2023np/index.html。
4. 2016–2019年の年齢別人口は2020年国勢調査に基づく補間補正人口の版を優先し、2017年データの2019年3月29日再集計告知に伴う版差を注記する。2020年は国勢調査値と推計の区分を確かめる。
5. 厚労省e-Stat確定死亡の表・版照合に2024年一覧を使用：https://www.e-stat.go.jp/stat-search/files?cycle=7&layout=datalist&month=0&tclass1=000001053058&tclass2=000001053061&tclass3=000001053065&tclass4val=0&toukei=00450011&tstat=000001028897&year=20240 。最終的な年次の年齢階級定義と区分が年鑑の26区分と一致するか確認する。

## データ受入ゲート（適合しなければHOLD）
- SOURCE: 発行主体、統計表ID、原本URL、刊行/更新日、取得日JST、原ファイルのSHA-256を記録。ページ表示確認と原ファイル取得は別状態。
- UNIVERSE: 暦年、日本国内の日本人死亡、日本人人口、男女別、全国、年齢・不詳の取り扱いを照合。
- AGE: 死亡表は0、1、2、3、4歳と5歳階級～100歳以上および年齢不詳の計26区分。分母は単歳を合算して対応させ、不詳人口を恣意的に割り当てない。
- DENOMINATOR: 10月1日人口は特定時点人口であり、年間人年とは等価でないことを記載。年齢0歳の死亡率は出生数分母の乳児死亡率と人口分母の年齢0歳死亡率を混同しない。
- ROUNDING: 公刊人口の千人単位四捨五入による内訳と計の差を欠測や転記ミスと誤判定しない。
- QUALITY: 各年26区分の男女計および年次確定死亡数の整合性を照合。年齢不詳を保持。6年×26×2=312セルの個別採録まで新規「完了」宣言しない。
- AUTHORITY: 2026年12月15日提出・27領域最上位/従属計画を保持。ユーザーが明示的に許可するまで新規統計解析・独自因果推論は停止。

## 学術情報の追加索引
Sider Scholar（2026-12-03 JST）「Japan COVID mortality age standardization excess deaths」検索結果ID b1a0f8b8-5e11-45d4-8afe-fb29fae9baf9。日本関連候補：Nomuraら「Impact of the COVID-19 Pandemic on Cancer Death Locations in Japan」、Korsgaard「All-cause mortality and Japan's early countermeasures」、Okui「Difference in excess mortality during the COVID-19 pandemic depending on marital status in Japan」。これらは検索候補であり、この実行では全文・査読状態・評価指標・研究期間を確認していない。KojimaらのPreprints.org掲載物を査読済みと誤表記しない。Undermindの新規search/read_pdfsは利用上限により今回実行不能（制限解除見込み：2026-12-03 12:00 JST）。既存のTanaka/Okada全文監査は別記録として保持する。

## 未完了作業
2017–18・2020–23年の312セル原表取得／人口分母2017–24の全セル／原本ExcelバイナリとSHA-256／ページ画像全件監査。現段階のHOLD判定は変更しない。
