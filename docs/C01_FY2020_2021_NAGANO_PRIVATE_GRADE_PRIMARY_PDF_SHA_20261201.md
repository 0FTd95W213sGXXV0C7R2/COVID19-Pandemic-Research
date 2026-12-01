# C01 FY2020 and FY2021 Nagano private compulsory school original PDF SHA audit

Recorded JST: 2026-12-01T23:23:43+09:00
Checks: 18; errors: 5; passed: False

One private compulsory school, Karuizawa Kazekoshi Gakuen, directly lists grade counts in Nagano Education Yearbook official PDFs.

| FY | Original 1-6 | Original 7-9 | Original total | Status | Original SHA256 |
|---|---:|---:|---:|---|---|
| 2020 | 119 | 27 | 146 | HOLD_ORIGINAL_NATIVE_GRADE_ROW | 80cb2bc5eecd0c198501d75ad2fd36d8e253fb89f3d628a5e65441ce84d917bc |
| 2021 | 149 | 45 | 194 | HOLD_ORIGINAL_NATIVE_GRADE_ROW | 2faeb91990bae415bc0652479cefeacb495ff191884bde4fd12aef57589780bf |

## Official sources
- FY2020: https://www.pref.nagano.lg.jp/kyoiku/kyoiku02/gyose/zenpan/tokei/yoran/documents/r2-3-5-4.pdf
- FY2021: https://www.pref.nagano.lg.jp/kyoiku/kyoiku02/gyose/zenpan/tokei/yoran/documents/r3-3-5-4.pdf

This report only verifies two-year private grade original source integrity; no stage gate changed.
No nonattendance rates or year-to-year causal comparisons.

## Errors
- 2020 private school identity not on native source page
- 2020 nine original grades not found as intact native owner row
- 2021 private school identity not on native source page
- 2021 nine original grades not found as intact native owner row
- Both directly printed private grade source sequences must be verified
