# C01：2017～2021年度義務教育学校表95の47都道府県・設置者別学校数

記録日時（日本時間）：2026-12-01T22:01:06+09:00

e-Statの5年度5原Excelを保存SHA256で検証し、原表95の47都道府県×5年度の全所有区分を原セル照合。
FY2017～2020は10行目F/I/K/AB、FY2021は8行目C/F/G/Yの原セルを照合。

| 年度 | 計 | 国立 | 公立 | 私立 | 元Excel ID |
|---|---:|---:|---:|---:|---|
| 2017 | 48 | 2 | 46 | 0 | 000031656725 |
| 2018 | 82 | 2 | 80 | 0 | 000031776410 |
| 2019 | 94 | 3 | 91 | 0 | 000031893770 |
| 2020 | 126 | 4 | 121 | 1 | 000032040478 |
| 2021 | 151 | 5 | 145 | 1 | 000032155947 |

原本検査：1100件、不一致：5件。地方47行×5年度＝235原データ行。
**私立義務教育学校が2017～19年度0校、2020～21年度1校という変化を原本で確認した。**
ただし表95は学校数であり、私立・国立の学年別在籍者の直接原セルではない。
在籍分母の独立原本照合は44/64を維持し、不登校率・統計分析・因果推定は保留。
原本監査JSON：data/metadata/c01/c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json
47都道府県原セルCSV：data/metadata/c01/c01_fy2017_2021_compulsory95_47pref_owner_schoolcount_original_cells_20261201.csv

未解決：
- 2021/福島県/private: missing integer original cell Y15 None
- 2021: not exactly 47 unique original prefecture rows
- 2021/all: prefecture totals != national original source cells
- 2021/public: prefecture totals != national original source cells
- Five-year 47 prefecture count audit incomplete
