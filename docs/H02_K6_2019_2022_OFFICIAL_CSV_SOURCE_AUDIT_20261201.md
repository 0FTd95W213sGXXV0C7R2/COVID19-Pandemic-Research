# H02 K6心理的苦痛：2019・2022年の一次公表CSV原本バイナリ監査

記録日時（日本時間）：2026-12-01T13:10:58+09:00

e-Stat『国民生活基礎調査』健康票のこころの状態の公表表を元のstatInfIdに固定してAPIキー不要の公式配布ファイルとして取得。統計モデルは未実行。

| 調査年 | 表番号・原表 | 原本 | SHA256 |
|---|---|---|---|
| 2019 | [表24：世帯人員（12歳以上），こころの状態（点数）・性・年齢（5歳階級）別](https://www.e-stat.go.jp/stat-search/files?cycle=7&layout=dataset&month=0&stat_infid=000031964338&tclass1=000001141142&tclass2=000001142126&toukei=00450061&tstat=000001141126&year=20190) | data/raw/mental_health/h02/k6/mhlw_k6_2019_table_24_statInfId_000031964338.csv | ea306fda0a1cbd6e1742b362fbd00e76f86a846f8f68851b2fd664f757f6c10b |
| 2022 | [表24：世帯人員（12歳以上），こころの状態（点数階級）・性・健康意識別](https://www.e-stat.go.jp/stat-search/files?cycle=7&layout=dataset&stat_infid=000040071796&tclass1=000001206254&toukei=00450061&tstat=000001206248&year=20220) | data/raw/mental_health/h02/k6/mhlw_k6_2022_table_24_statInfId_000040071796.csv | 9338b11ccb1aaec00071fe97311bcdd1e51398ae7a725f3359c52c370577b4e7 |

**注意**：同じ『表24』でも2019年は心の状態の『点数』×性×年齢、2022年は『点数階級』×性×健康意識であり、列構造・軸・区分が一致していない。研究上の接続・割合・カットオフ値を導く前に『K6尺度の定義』『階級と点数への変換』『分母不詳・対象年齢・非回答』を別途監査する。
患者調査の推計患者数・総患者数、自殺統計の死亡者数とは独立の観測単位であり、同一時系列に連結しない。
出典：2019年 https://www.e-stat.go.jp/stat-search/files?stat_infid=000031964338 、2022年 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040071796 。
調査間で観測のない2020/2021年を推定で補間しない。行政照会なし、統計分析なし。
監査結果：data/metadata/h02/h02_k6_2019_2022_official_csv_binary_audit_20261201.json
