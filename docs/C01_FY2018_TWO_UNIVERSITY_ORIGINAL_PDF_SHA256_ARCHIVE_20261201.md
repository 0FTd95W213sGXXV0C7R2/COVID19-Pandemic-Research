# FY2018 national compulsory two official university PDF integrity QA

Recorded: 2026-12-01T22:47:05+09:00 JST
Checks: 8; pass: False; errors: 3

The original PDF files must have both a verified SHA256 and exact nine-grade native-text sequence.
This script intentionally performs no OCR. A native extraction failure leaves source unverified.
The original PDF acquisition result is strictly distinct from the previously verified publication-level arithmetic.

## 京都教育大学附属京都小中学校
- Official original: https://www.kyokyo-u.ac.jp/outline/gaiyo2018.pdf
- Result: PASS_SOURCE_PDF_SHA256_AND_NATIVE_TEXT_9GRADE
- SHA256: 37d2864105a4f395f38adc2163acd41bc1ee8875677832ebe156f53c5550d24d
- Native sequence pages: [18]
- Archive path: data/raw/education/c01/national_compulsory_2018/2018_kyoto_education_university_original.pdf

## 福井大学教育学部附属義務教育学校
- Official original: https://www.u-fukui.ac.jp/wp/wp-content/uploads/material2018_2.pdf
- Result: PDF_DOWNLOADED_SHA256_RECORDED_GRADE_NOT_YET_VERIFIED
- SHA256: 859a204155d85838169186099c88e8da77e8d68635400c3acb0dadd4a9ad064e
- Native sequence pages: []
- Archive path: data/raw/education/c01/national_compulsory_2018/2018_fukui_university_original.pdf

**The 64-case C01 coverage gate remains 44 direct / 20 HOLD.**
Any promotion requires separate national-school identity, source date and all dependent gates audit.
No rates, cross-year estimates or causal analysis.

## Errors
- Exact nine-grade ordered native PDF cells not located: 2018_fukui_university_original.pdf
- 福井大学教育学部附属義務教育学校: Unable to certify exact grade sequence in native PDF text; needs manual visual source audit
- Both university PDFs must have SHA256 and exact native grade sequence
