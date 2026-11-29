# P01 compact independent comparison

Recorded JST: 2026-11-29T23:09:56

Compared the two user-uploaded archives `oxcgrt_p01_results.zip` and `covid_research_acquisition.zip` using pandas read_csv and DataFrame.compare. Both tables have 1096 rows and 56 columns; zero differing cells (matching missing values excluded). ConfirmedCases and ConfirmedDeaths differ in inferred dtype (int64 versus float64), not value. Retain first extract as candidate. Byte-level difference is not fully explained by this test. Source: https://github.com/OxCGRT/covid-policy-dataset ; source SHA256 fa5c95fa8f5e386517698cdc17581f7e3333348907c57ad8459c877580d0fe79. No statistical analysis. CSV registration remains pending.
