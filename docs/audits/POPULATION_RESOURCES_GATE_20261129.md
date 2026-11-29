# 人口・医療資源整備（部分完了）
記録日時 2026/11/29 19:17:50 JST
全国人口8年を data/processed/demography/national_population_2017_2024.csv に登録。総務省2024人口推計概要表1、千人単位、2020国勢調査、2017–19補間補正済み系列。10月1日時点で年間人年の厳密分母ではない。
都道府県人口2024 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040268913 、年齢5歳階級 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040269091 、2021–24 DB https://www.e-stat.go.jp/stat-search/database?layout=dataset&statdisp_id=0003448231 。2017–20別基準の確認必要。
医師2024主従業地・就業形態 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040383772 。看護師2024実人員・常勤換算 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040298314 （訂正予定注意）。2018/20/22/24実測年のみ、未観測年補間なし。供給地と居住地区別。
既存病院報告都道府県年次2017–24は再利用。GitHub検索 population/physicians/nurses は結果なし、未存在の証明ではない。県別人口・人員原表取得、結合、比率算出未実施。工程4部分完了。
