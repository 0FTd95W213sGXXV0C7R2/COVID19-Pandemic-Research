# R192 Codex handoff
Recorded JST: 2026-12-08T17:46:56.124+09:00
## Objective
Audit existing evidence before further acquisition. Weekly quota is limited; prioritize deterministic local scripts, avoid repeated model-driven scans.
## Inputs
- R173 series and condition evidence ledgers; R174 source queue; R175–R191 audit records.
- data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv
- scripts/research_management/ and .github/workflows/research-acquisition-qa.yml
## Tasks
1. Verify actual files and schemas; independently recompute all reported counts. Baseline claims (not assumed true): 109 items, 15 item PASS, 41 series PASS, 38 API tables, 34088 retrieved cells, 29 verified originals.
2. Normalize API coordinates using table ID, classification dimensions, time, unit and vintage. Detect within-table duplicates and cross-table overlap separately. Never merge revised vintages silently. Preserve raw markers and annotations.
3. Map 17 e-Stat and 12 MHLW verified originals to registered URLs and research IDs; distinguish file ID from file format and provenance. Do not claim numeric extraction from archive-only evidence.
4. Reevaluate seven conditions per item. Scope and granularity remain HOLD unless approved requirements are evidenced. Preserve actual acquisition dates separately from register comparison date. No unsupported PASS.
5. Update register and versioned series/condition ledgers only with traceable evidence. Preserve prior files. Update QA scripts/workflow references from R147 to the new validated ledger; run regression tests and report commands/results.
6. Save R192 machine-readable audit, discrepancy list, remaining source-first queue, and human-readable report with JST timestamps, input hashes and commit references. Verify saved files.
## Constraints
No new external acquisition, no credentials exposure, no production merge, no fabricated results. Work on research/acquisition-qa-r142. If quota or missing evidence blocks completion, commit a checkpoint with exact restart location. Do not write the student's paper.
