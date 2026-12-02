# C01：2023・2024年度高校在籍分母・学校基本調査原Excel直接照合

監査日時（JST）：2026-12-02T12:21:15+09:00
QA：PASS_ORIGINAL_HIGH_SCHOOL_DENOMINATORS_2023_2024_8_8__CROSS_YEAR_HOLD / 43件、不一致0件。

## 原表の対応
表135の本科（F列）と中等教育学校後期課程の表185（C列）を原表同士で加算。不登校調査の原報告書在籍者欄と照合。高等学校全課程C列を本科と誤認しない。

## 原資料とSHA256
- 2023 表135 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040128123&fileKind=0 SHA256 e2dddafaded6ada388dcba0533515972536fd7df260d20056e7371eda0844001 data/raw/education/c01/school_basic_2023_2024/2023_school_basic_table_135_statInfId_000040128123_original.xlsx
- 2023 表185 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040128257&fileKind=0 SHA256 e8b16c717477485c81a01bdcd08ad7f29947b9dd08ff1d22565b863c17f35d1b data/raw/education/c01/school_basic_2023_2024/2023_school_basic_table_185_statInfId_000040128257_original.xlsx
- 2024 表135 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040230569&fileKind=0 SHA256 48e9cd074802e2d52049e0a87566255ee9e92cfbcf13aa35ebb9877fdb2f2949 data/raw/education/c01/school_basic_2023_2024/2024_school_basic_table_135_statInfId_000040230569_original.xlsx
- 2024 表185 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040230619&fileKind=0 SHA256 8d6f99dfcfddc636fe228035cf18cbb95a5438f11a2a38b44862454375451c4e data/raw/education/c01/school_basic_2023_2024/2024_school_basic_table_185_statInfId_000040230619_original.xlsx

## 年度・設置者別照合
| 年度 | 設置者 | 高校本科 | 中等後期 | 合計 | 公表在籍数 | 一致 |
|---:|---|---:|---:|---:|---:|---|
| 2023 | all | 2909703 | 15812 | 2925515 | 2925515 | True |
| 2023 | national | 8004 | 1441 | 9445 | 9445 | True |
| 2023 | public | 1894191 | 11042 | 1905233 | 1905233 | True |
| 2023 | private | 1007508 | 3329 | 1010837 | 1010837 | True |
| 2024 | all | 2898357 | 16221 | 2914578 | 2914578 | True |
| 2024 | national | 8036 | 1436 | 9472 | 9472 | True |
| 2024 | public | 1888000 | 11263 | 1899263 | 1899263 | True |
| 2024 | private | 1002321 | 3522 | 1005843 | 1005843 | True |

## 採用制約
今回の成果は2023・2024年度の分母に関する独立原Excel同士の算術一致のみ。2020～2022年度の不登校・長期欠席30日判定断絶は解消しない。横断率・因果分析はHOLD。

## 検証エラー
