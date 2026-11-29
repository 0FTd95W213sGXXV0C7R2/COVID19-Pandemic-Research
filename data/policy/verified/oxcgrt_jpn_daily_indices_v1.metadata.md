# OxCGRT Japan national daily indices v1
Audit: 2026-11-29 21:36:34 JST
Source: https://github.com/OxCGRT/covid-policy-dataset (final v1, June 2023).
Credit: Oxford COVID-19 Government Response Tracker, Blavatnik School of Government, University of Oxford. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Academic reference: https://doi.org/10.1038/s41562-021-01079-8 . Codebook: https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md .
Transformation: select JPN NAT_TOTAL, transpose dates, join four average-version indices on identical dates, retain original numeric strings and empty cells. 1155 rows, 2020-01-01 to 2023-02-28; each index 1096 observed, 59 missing (2023), zero out-of-range values. Units 0–100. No interpolation. National scores may represent geographically targeted policies; not prefecture-level exposure, compliance or effectiveness. No pre-pandemic or recovery observations. Existing domestic policy panel remains separate; comparability review pending.
Data: data/policy/verified/oxcgrt_jpn_daily_indices_v1.csv; registration commit 826555cc6e747efcec65fdc2ecaa18f171807377; prior readback matched.
Source Git blob identifiers:
- StringencyIndex: e6cc36bd314717b3982cd712410b24266b197009
- GovernmentResponseIndex: 8f2e4d8ccc34256639c16133389c9d5edd0ce78c
- ContainmentHealthIndex: 633c43bde63749a4876b9baedbd5eca7c4afa7a1
- EconomicSupportIndex: f6ce753166a6f9a8be2ef96c36b770db5ce9f3e4
