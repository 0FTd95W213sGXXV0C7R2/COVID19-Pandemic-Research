# P01 OxCGRT compact upload gate

Audit: 2026-11-29 22:58:52 JST

User-supplied oxcgrt_p01_results.zip was independently opened; ZIP CRC check passed. National CSV: 1096 rows, 56 columns, 239602 bytes. SHA-256 ab51ad23d951dbbba4af03080973918abd4a89ec773f8835f38cd36ff2b5aab0 matches acquisition report. Source national blob 9dacbe049b034904ab7a2656a983d7fd367766fd (Colab report); subnational JPN rows 0 (Colab report, not independently downloaded). Source: https://github.com/OxCGRT/covid-policy-dataset ; credit Oxford COVID-19 Government Response Tracker, Blavatnik School of Government, University of Oxford; CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Codebook https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md .

Observed vaccine summary values: V1 0/1/2; V2A 0/1/3; V2D/F blank/0/2; V2E blank/0/1/2; V2G blank/1/2; V3 0/5; V4 blank/0. V2B/C are age-band strings or blank. Semantic validation pending. Fiscal E3/E4/H4 discontinued August 2021; H5 potentially incomplete. No imputation or statistical analysis.

Status: attachment integrity verified; CSV and acquisition report not yet registered in GitHub. Do not count as acquisition gate complete. Next: transfer exact CSV bytes and report, readback SHA-256, semantic checks, domestic panel comparison, adoption registry. No change to existing datasets.
