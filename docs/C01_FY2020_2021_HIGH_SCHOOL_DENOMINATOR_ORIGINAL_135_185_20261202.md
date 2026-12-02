# C01：2020・2021年度高校在籍分母・学校基本調査原Excel直接照合

監査日時（JST）：2026-12-02T12:30:23+09:00
QA：PASS_ORIGINAL_HIGH_SCHOOL_DENOMINATORS_2020_2021_8_8__CROSS_YEAR_HOLD / 43件、不一致0件。

## 原表の対応
表135の本科（F列）と中等教育学校後期課程の表185（C列）を原表同士で加算。不登校調査の原報告書在籍者欄と照合。高等学校全課程C列を本科と誤認しない。

## 原資料とSHA256
- 2020 表135 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032040518&fileKind=0 SHA256 ba00cf4ca98d694e26f4474b333ce1c25ae12030bf0205f8aacb621d4fd962ae data/raw/education/c01/school_basic_2020_2021/2020_school_basic_table_135_statInfId_000032040518_original.xlsx
- 2020 表185 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032040568&fileKind=0 SHA256 e2d94d7cb22e0dc29b49d57f8d9c107321394e0f522de2da674fcdc8d39624ad data/raw/education/c01/school_basic_2020_2021/2020_school_basic_table_185_statInfId_000032040568_original.xlsx
- 2021 表135 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032155987&fileKind=0 SHA256 fb72d709e4dc6449cea14238b7c0354b0863c002221c0e2ee984c76fb8a48786 data/raw/education/c01/school_basic_2020_2021/2021_school_basic_table_135_statInfId_000032155987_original.xlsx
- 2021 表185 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032156037&fileKind=0 SHA256 2c94a81c2c224aa0ffe8b7b97358f9f84e9f15f8921848f5e8d5d131415eac84 data/raw/education/c01/school_basic_2020_2021/2021_school_basic_table_185_statInfId_000032156037_original.xlsx

## 年度・設置者別照合
| 年度 | 設置者 | 高校本科 | 中等後期 | 合計 | 公表在籍数 | 一致 |
|---:|---|---:|---:|---:|---:|---|
| 2020 | all | 3082862 | 15341 | 3098203 | 3098203 | True |
| 2020 | national | 8452 | 1483 | 9935 | 9935 | True |
| 2020 | public | 2062746 | 10817 | 2073563 | 2073563 | True |
| 2020 | private | 1011664 | 3041 | 1014705 | 1014705 | True |
| 2021 | all | 2998930 | 15264 | 3014194 | 3014194 | True |
| 2021 | national | 8254 | 1449 | 9703 | 9703 | True |
| 2021 | public | 1986001 | 10782 | 1996783 | 1996783 | True |
| 2021 | private | 1004675 | 3033 | 1007708 | 1007708 | True |

## 採用制約
今回の成果は2020・2021年度の分母に関する独立原Excel同士の算術一致のみ。2020～2022年度の不登校・長期欠席30日判定断絶は解消しない。横断率・因果分析はHOLD。

## 検証エラー
