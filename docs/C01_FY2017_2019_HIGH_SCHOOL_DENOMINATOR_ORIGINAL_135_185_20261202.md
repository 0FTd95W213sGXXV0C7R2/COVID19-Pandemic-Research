# C01：2017～2019年度高校在籍分母・学校基本調査原Excel直接照合

監査日時（JST）：2026-12-02T12:38:15+09:00
QA：PASS_ORIGINAL_HIGH_SCHOOL_DENOMINATORS_2017_2019_12_12__CROSS_YEAR_HOLD / 62件、不一致0件。

## 原表の対応
表135の本科（I列）と中等教育学校後期課程の表185（I列）を原表同士で加算。不登校調査の原報告書在籍者欄と照合。高等学校全課程C列を本科と誤認しない。

## 原資料とSHA256
- 2017 表135 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031656765&fileKind=0 SHA256 d1be2f39f13dbe1be51806877015d983ba1626e22c19f23fab3061590cc4d5c7 data/raw/education/c01/school_basic_2017_2019/2017_school_basic_table_135_statInfId_000031656765_original.xlsx
- 2017 表185 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031656815&fileKind=0 SHA256 fb3cf7becd0c0dc1e0d309b7d96653d9b946f27880c21e6e0acc1fde890d945c data/raw/education/c01/school_basic_2017_2019/2017_school_basic_table_185_statInfId_000031656815_original.xlsx
- 2018 表135 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031776450&fileKind=0 SHA256 31e957bc9aa14490f597ab573ac1fb5ef5814197798cdff8afad27ae8710c0a7 data/raw/education/c01/school_basic_2017_2019/2018_school_basic_table_135_statInfId_000031776450_original.xlsx
- 2018 表185 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031776500&fileKind=0 SHA256 f1c90504875f4c53d3e8125cf8fdf947073face21c73c102448d7583c55d0177 data/raw/education/c01/school_basic_2017_2019/2018_school_basic_table_185_statInfId_000031776500_original.xlsx
- 2019 表135 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031893810&fileKind=0 SHA256 f8d5c736763a26ac194c5c833495e643fbd3d4b75c3bf19a9a7ce02d82c88510 data/raw/education/c01/school_basic_2017_2019/2019_school_basic_table_135_statInfId_000031893810_original.xlsx
- 2019 表185 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031893860&fileKind=0 SHA256 86b9a9ff7e53e68c1dc0f664717c9f3324242f5c9525a898d2926ab1a35fd20c data/raw/education/c01/school_basic_2017_2019/2019_school_basic_table_185_statInfId_000031893860_original.xlsx

## 年度・設置者別照合
| 年度 | 設置者 | 高校本科 | 中等後期 | 合計 | 公表在籍数 | 一致 |
|---:|---|---:|---:|---:|---:|---|
| 2017 | all | 3270400 | 16129 | 3286529 | 3286529 | True |
| 2017 | national | 8548 | 1612 | 10160 | 10160 | True |
| 2017 | public | 2221566 | 10877 | 2232443 | 2232443 | True |
| 2017 | private | 1040286 | 3640 | 1043926 | 1043926 | True |
| 2018 | all | 3226017 | 16048 | 3242065 | 3242065 | True |
| 2018 | national | 8579 | 1566 | 10145 | 10145 | True |
| 2018 | public | 2181682 | 11004 | 2192686 | 2192686 | True |
| 2018 | private | 1035756 | 3478 | 1039234 | 1039234 | True |
| 2019 | all | 3159016 | 15652 | 3174668 | 3174668 | True |
| 2019 | national | 8476 | 1506 | 9982 | 9982 | True |
| 2019 | public | 2128867 | 10917 | 2139784 | 2139784 | True |
| 2019 | private | 1021673 | 3229 | 1024902 | 1024902 | True |

## 採用制約
今回の成果は2017～2019年度の分母に関する独立原Excel同士の算術一致のみ。2020～2022年度の不登校・長期欠席30日判定断絶は解消しない。横断率・因果分析はHOLD。

## 検証エラー
