# C05 binary and CSV verification
Recorded 2026-11-30T00:00:57 JST
All five originals downloaded from registered Drive IDs and independently hashed using sha256sum. All match data/metadata/kakei_originals_20261129.md.
Python csv.reader, strict cp932, newline='', four header rows. All rows have expected widths.
| File | data rows | months | numeric cells | unique row IDs |
|---|---:|---:|---:|---:|
| monthly_amount.csv |185|321|59385|185|
| items_2015_2019.csv |703|60|42180|703|
| items_2020_2024.csv |690|60|41400|690|
All data cells match numeric lexical pattern; no empty or nonnumeric tokens. This does not establish semantic missingness or comparability. Previous simple split missed 69 rows in each item file. Japanese labels decoded; first ten rows include household characteristics, not all yen. Row 11 consumption expenditure, row 12 food in all three. XLS parsing blocked by missing xlrd; no conversion performed. No analysis. Original source and Drive links in registered ledger. Formal adoption pending.
