# P01：OxCGRT既存原系列のGitHub内再照合

記録日時（日本時間）：2026-12-01T12:10:16+09:00

対象：日本全国 NAT_TOTAL、4指数。既存の二つのCSVを直接読んで日付、観測行数、空欄、値および出典メタデータを検証した。

- compact national：1096日、56列、2020-01-01～2022-12-31。
- four-index daily：1155日、2020-01-01～2023-02-28。各指数空欄59日。
- 重複日・範囲外の非空欄：検出なし。
- 重複する日付の4指数比較：4384セル、不一致0。
- OxCGRTの出典とCC BY 4.0は既存メタデータで確認。
- 新規ダウンロードなし、既存の原CSV・採用区分変更なし、統計分析なし。

**注意**：二つのCSVは共通のOxCGRT原資料に由来するため、独立した第三者資料との意味論的な照合ではない。NAT_TOTAL指数を都道府県の政策実施や効果と同一視しない。

詳細：data/metadata/p01/p01_oxcgrt_existing_archive_recheck_20261201.json
出典：https://github.com/OxCGRT/covid-policy-dataset
コードブック：https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md
元データ：https://github.com/OxCGRT/covid-policy-dataset/blob/main/data/OxCGRT_compact_national_v1.csv
