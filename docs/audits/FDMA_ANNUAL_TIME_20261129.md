# Ambulance time source discrepancy
Recorded JST: 2026/11/29 20:49:56
FDMA R5 white paper reports 2020 40.6 and 2021 42.8 minutes; MHLW republication extraction reports 40.5 and 42.5. Prefer FDMA R5 consistent edition for 2017–2022; discrepancy unresolved, do not silently revise. 2024 prior record not independently reverified. Weekly denominator still missing.
https://www.fdma.go.jp/publication/hakusho/r5/items/r5_kihonkoumoku.pdf
https://www.mhlw.go.jp/content/12404000/001527623.pdf

## Independent recheck (2026-12-09 09:03:53 JST)

- The cited [MHLW republication, PDF p.4](https://www.mhlw.go.jp/content/12404000/001527623.pdf#page=4) shows points for 2020 and 2021 but prints no numeric labels for these two points. The 40.5 and 42.5 figures above should not be cited as exact published values. The original derivation of those extracted figures was not recovered. [FDMA's 2020 prose](https://www.fdma.go.jp/publication/hakusho/r3/chapter2/section5/63923.html) and [2021 prose](https://www.fdma.go.jp/publication/hakusho/r4/chapter2/section5/20501.html) confirm **40.6 and 42.8 minutes** respectively, matching the R5 chart. We did not find evidence of a revision conflict.
- The [2024 source, PDF p.7](https://www.fdma.go.jp/pressrelease/houdou/items/kyuuki_20260116.pdf#page=7) confirms **9.8 and 44.6 minutes**. The `hospital_handover_minutes` field means mean elapsed time from receipt of the 119 call until handoff to a physician, in minutes; it does not measure the post-arrival wait. `arrival_minutes` ends at scene arrival. Neither nationally published time average supplies a weekly denominator. Existing CSV values unchanged. [Audit evidence](../../data/audits/DOT-AUD-20261209-19.json).
