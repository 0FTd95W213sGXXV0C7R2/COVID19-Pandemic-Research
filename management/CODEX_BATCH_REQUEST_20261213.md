# Codex execution contract — revision 2
Recorded (JST): 2026-12-13T09:33:09.082+09:00
Target: research/acquisition-qa-r142; continue PR #22.
Deadline target: 2026-12-13 12:30 JST; do not relax QA.
Previous specification (all item-specific scope constraints remain binding): https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/1f17e1faf2494c01fc7b991a0f0eef9b002d4fa1/management/CODEX_BATCH_REQUEST_20261213.md
Checkpoint: https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/4e42b8362fc7ac4dda5e95b6647cd527818ccbe3/data/audits/CODEX_BATCH_20261213_RESULTS.json

## Objective and execution loop
Deliver verified research data, not a status inventory. Start from repository root. Read the previous specification, current management pages, latest QA/register, PR #22 and Dot audits. Preserve all existing PASS decisions unless contradictory evidence is found. Do not perform analysis or write the paper.
Use one continuing execution session with independent work packets, parallel workers if actually available, otherwise sequential execution. Do not wait for user approval between packets. Each packet must execute acquisition or direct original-value comparison, validate scope and all seven QA conditions, persist results, and move immediately to the next packet. Do not spend the session generating plans, duplicating inherited evidence or building generic automation. Use existing scripts first.
## Queue
First sweep the 43 untouched IDs, grouped by source; then close the six partially processed IDs. Run the partial closure in parallel if possible. Prioritize packets that can yield complete QA quickly; do not let a single difficult item block others.
- Policy: P01-6, P01-7, P01-10, P01-18, P01-20, P01-22, P01-23, P02-1. Reuse Dot's latest local boundaries; no duplicate retrieval.
- Epidemiology: E00-4, E00-7, E00-8, E00-12, E00-13.
- Medical: A01-1, A03-4, A03-6, A05-13.
- Health: H01-12, H02-11, H03-1, H03-7, H04-5, H04-9, H05-6, B01-5.
- Education: C01-1, C01-9, C01-12, C01-16.
- Economy and welfare: C02-4, C02-6, C02-15, C03-1, C03-6, C04-1, C04-9, C07-9, NEW-SUPPLY-01.
- Cross-cutting: X01-1, X01-3, X01-4, X01-19, X01-20.
- Partial closure: A02-1, A04-1, A04-3, A05-2, H01-2, H05-5. Reuse new receipts; resolve city codes, excluded G-MIS rows, remaining population years and upstream hashes, death classification/symbols, municipal exclusions respectively.
## Acceptance gate per ID
A row is not execution. Inherited evidence alone is not new execution. Record a concrete new acquisition or comparison with source locator, actual command/tool, JST timestamp, output path, expected/observed coordinates, differences and independent verification. For an unavailable source, record actual attempts and exact blockers. Distinguish PASS, ATTEMPTED_HOLD, BLOCKED and NOT_RUN. Only PASS when all seven original conditions and full scope are satisfied. User has preapproved adoption of QA PASS; analysis remains prohibited. Propose ID-level register/QA patches for integration; do not overwrite concurrent changes.
## Failure handling
For 429/timeout use small pages, checkpoint, bounded retry (max 3), then official alternative (v19, official API, Excel/PDF/CSV). For inaccessible original use alternate authorized official/public archive; never bypass authentication or pay. For nonpublished scope record authoritative evidence and HOLD; do not invent or narrow scope. For mismatches preserve both versions, check definitions, revisions, denominator and source coordinates. For Git failures inspect logs, fix targeted staging or conflict and retry; preserve audit even if zero downloads. Follow existing storage and licensing rules. Independent HTTP bytes and Git readback are distinct; wrapper hashes do not prove upstream bytes. No proxy substitution, silent imputation or fabricated verification.
## Checkpoint and stopping rule
After each packet commit actual artifacts and update the existing results JSON and a compact execution log. Track unique IDs newly attempted, newly PASS, blocked, and NOT_RUN separately. Continue automatically until all 49 have actual execution or documented genuine blockers, or a real runtime/permission/deadline limit prevents continuation. Do not stop merely because the JSON has 49 rows or a draft PR exists. At a hard limit save partial outputs and exact resume commands and untouched IDs; never label unfinished work complete. Keep PR #22 updated; no new PR unless necessary. Final report must give fixed commit links, actual counts, seven-condition evidence, remaining blockers, and JST. Preserve prior detailed item requirements and acceptance criteria from the pinned specification.


### 2026-12-15 09:51:52 JST — P03-3 archive egress blocker
[Audit](../data/audits/P03-3_CHUNK_EGRESS_BLOCK_20261215.json). MHLW PDF 7,382,526 bytes, SHA256 1e3b85e0bba9c8f973b62eae50f73f5def7f09ccb6cbf859c936430dfb042d9a; durable archive receipt verified, independent full-byte hash pending. Four of 29 chunk receipts confirmed. Later batch returned ARCHIVE_EGRESS_DENIED; runtime call limit also encountered. Codex: diagnose authorized egress policy/quota, reproduce with bounded sequential calls, preserve owner authentication, do not bypass limits or redownload unchanged source. Independently hash full original and record evidence; no PASS until gate met. P03-3 S-HOLD; analysis prohibited. Codex execution not yet confirmed.


### 2026-12-15 09:56:15 JST — P03-4
[Host blocker](../data/audits/P03-4_MOTIVATE_HOST_BLOCK_20261215.json): LSHTM PDF host not approved; no network attempted. Codex to obtain authorized original, verify SHA256 and resolve CI discrepancies against publisher tables; do not bypass policy. S-HOLD.


### 2026-12-15 10:02:47 JST — A03-14 Codex handoff
[Acquisition gate](../data/audits/A03-14_DIRECT_CITATION_GATE_20261215.json). Obtain authorized publisher original for DOI 10.1177/03000605221097375; JPSRE host not approved. Verify original bytes, SHA256 and readback; section 8 direct citation scope (table 2 diagnostic interval and relevant definitions), no unused full-table extraction. Prior numeric claims require original confirmation. S-HOLD; no analysis authorization.


### 2026-12-15 10:09:16 JST — A05-13 XLSX blocker
[Receipt](../data/audits/A05-13_FY2023_FACILITY_RECEIPT_20261215.json): HTTP 200, 6606634 bytes, FILE_STRUCTURE_UNVERIFIED, no saved original. Codex verify archive first and authorized original ZIP structure/hash/readback. No bypass. S-HOLD.


### 2026-12-15 10:14:41 JST — H01-3 source acquisition
[Gate](../data/audits/H01-3_FARRINGTON_SOURCE_GATE_20261215.json). JPSRE OFFICIAL_HOST_NOT_APPROVED. Verify actual publisher download links and archive first; authorized acquisition, independent hash/readback, scope and model definitions, risk A sampling only for extracted values. No analysis.
