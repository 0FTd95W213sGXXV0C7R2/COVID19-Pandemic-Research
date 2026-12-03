# H01 JPSRE population unit audit

2026-12-03 JST. Inventory: data/metadata/consolidation/research_domain_data_inventory_v2.csv. Existing mortality displayed cells 416/416 per inventory, not independently verified; original bytes pending. Exact population cells 0/114.

| e-Stat ID | Operation | Retrieved JST | JPSRE reported SHA256 | Status |
|---|---|---|---|---|
|0004021107|getMetaInfo|2026-12-03T18:30:46.316+09:00|602a590f4f33ace7832edcc6828142e221122c9be97bb9d01f19ebd6497256a9|0|
|0004021109|getMetaInfo|2026-12-03T18:30:54.714+09:00|98eaff90cc72e823e85728d4b16bbbac3d75d9a6c469d85ceef95929bb70023b|0|
|0004021109|getStatsData limit=10|2026-12-03T18:30:58.347+09:00|7e15d9e8586c2060912f53fdbd66ae579e0bc70ea21733be06081439beef8920|0|

Sources: https://www.e-stat.go.jp/dbview?sid=0004021107 ; https://www.e-stat.go.jp/dbview?sid=0004021109 . Both updated 2026-12-01 per metadata. 1107 metadata population unit 千人; 1109 all ten sampled data rows unit 千人. Sample is total population both sexes, not target Japanese population sex-age cells. Do not multiply rounded values and treat as exact persons. Reported hashes are JPSRE provenance, not independently verified original file hashes. Exact 114 cells remain pending; analysis HOLD. No new target cells admitted. Recorded on 2026-12-03 JST using acquisition timestamps above; exact commit time is GitHub metadata.
