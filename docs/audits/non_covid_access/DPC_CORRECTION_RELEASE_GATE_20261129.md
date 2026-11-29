# DPC correction and release gate
Recorded: 2026/11/29 19:55:36 JST

Official sources checked:
- https://www.mhlw.go.jp/stf/shingi2/newpage_00203.html — FY2024 DPC replacement on 2026-06-30 due to erroneous hospital notification numbers.
- https://www.mhlw.go.jp/chosakuken/index.html — PDL1.0 default absent special rights notices; attribution and explicit processing required.

PR #13 head 81bde6b46f1027c6d16383dbed7e227cb42ac39e: semantic manifest reports 70 conditional, 783333 held, 608 excluded, zero validated. Existing licensing ledger leaves 42 of 43 source files pending. Do not infer individual clearance from general terms. Do not merge pending releases of historical numeric payloads until clearance or separation is documented.

FY2024 DPC: match original acquisition hashes to current official files; if changed, compare affected facility identifiers and numeric cells before use. No binary comparison performed in this audit. Facility joins remain held; nationwide totals not assumed unaffected. NDB 70 conditional rows are not directly affected by this DPC correction. Existing source-cell evidence remains historical evidence, not proof of current version.

Continue independent FDMA denominator and regional resource acquisition rather than block whole research. No new numerical dataset adopted.
