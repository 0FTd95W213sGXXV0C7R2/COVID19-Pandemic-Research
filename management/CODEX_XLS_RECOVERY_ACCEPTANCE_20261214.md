# XLS recovery acceptance

2026-12-15T00:11:19+09:00 · Research head b42a42b4e8934e9d2ebf009c6b638c51d5bb4450 · [Execution contract](CODEX_XLS_RECOVERY_EXECUTION_CONTRACT_20261214.md)

|Gate|Result|Evidence|
|---|---|---|
|ENGINE_ACCEPTED|NO|Local real fixtures passed. Preview owner POST, deployed isolation evidence and production tests outstanding.|
|TRANSFER_ACCEPTED|YES, bounded to fixtures A and B on the existing production owner endpoint|Full payloads reconstructed from MCP text. Archive identity and server unchanged.|
|C02_4_COMPLETE|YES for 384 unique comparisons|345 exact, 39 documented publication differences with individual causes on HOLD.|
|QA|No promotion|Existing S decisions stay limited to their named scopes. C partial for C02-4 and C07-9, C unverified for C02-15, I unassessed, A unauthorized.|

## Implementation and release boundary

[Issue 52](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/52) stays open. [Draft PR 53](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/pull/53) includes the diagnostic changes from b31a6c1, worker 125a178 and [preview revision 11bd6b4](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/commit/11bd6b46c2f546112f02306290566980515208b0ed4dd802752d328672e2ee6e). Production dpl_39wr7hygda9xDezj6rXUostAvyui was unchanged. No production retry, merge, paid provisioning or bypass.

The deployment bundles scripts but does not provision an approved Python installation. ENOENT alone cannot establish executable absence, permissions or loader compatibility. The Cloud host returned ENOSYS for the Landlock ABI query. This says nothing about the Vercel kernel. The existing Python extractor independently limits total worksheet area to 15,000 cells. B has 24 × 114 × 43 grid positions. Route C removes both dependencies from the default owned XLS path. Explicit remote and bubblewrap settings remain separate. The XLSX parser stays unchanged.

SheetJS @e965/xlsx 0.20.3 executes inside QuickJS 0.32.0 WASM in an empty-environment worker. The guest gets an ArrayBuffer and no host I/O bindings. No macros or formulas run. Limits include 2,000,000 input bytes, 192 MiB QuickJS allocation budget, 150,000 cells including blank stubs, 64 sheets, 8,000,000 serialized guest bytes, 14 s interruption and 16 s worker cutoff. No fallback to a host BIFF reader. Unsupported versions, encrypted records and malformed streams fail closed. Scope is BIFF8 worksheets. Numeric lexical forms and complete style or formula reconstruction are not certified.

Vercel rejected the first include glob over 256 characters. The corrected [protected preview](https://jpsre-v20-chatgpt-9x395lozf-allocation.vercel.app/api/mcp-v20) dpl_HrbMuynfCUaVqivH9F7TFfXZRzPy reached READY. Protected GET returned application HTTP 401. The available Vercel fetch tool only accepts a URL. The connected JPSRE owner tools have no preview-host parameter. No owner token was copied. Native CI is unverified.

**Resume** by connecting an owner-authorized MCP client to that protected preview, retaining Vercel protection and owner-scoped storage. Confirm the deployment SHA, read both existing originals, call parse_official_excel, resume checkpoints if needed and read manifests and partitions via read_official_excel_cells. Compare to the independent reader, test isolation, ownership rejection, malformed input, timeout, transfer, XLSX and storage on preview. Promote only that verified build after all checks. Repeat acceptance on production before closing #52. Archive round-trip performance for B's many partitions remains untested on Vercel.

## Local acceptance

Node 22.24.0, pinned xlrd 2.0.2 in a read-only, no-network container with dropped capabilities, no new privileges, 512 MiB and bounded CPU. The comparison checked sheet names and each nonblank row, column and value. Local disk partitions and manifest SHA were reread. These IDs have no production storage claim.

|Fixture|Bytes|Original SHA-256|Local parsed manifest SHA-256|Nonblank cells|
|---|---:|---|---|---:|
|A|58,368|b423a16054ce4ae3a304f478a531819871b653dd1609218cc4fbf6fb6a551633|ebad485beab5bd036c3b4bc2a10c30e1a85c91675fd242948c34275d718dbc8f|1,969|
|B|1,246,720|722703b1d9fec01584d3183cfb90e1b3ff2052adbc6dc3ab5e2ba6acfe73302c|87abc4608d6097a1649091cfa719bfaf3bb8a56f68de225cbc29494a176ce27f|93,720|

Run from the engine checkout with a private directory containing A.xls, B.xls and ref.json. The reference is an array in A,B order, each workbook an array of [name,nrows,ncols,values] from xlrd with formatting_info=True. Values are [one-based row,one-based column,value] in row order excluding types 0 and 6.

```sh
XLS_FIXTURES="$PRIVATE_DIR" node --test test/v20-{biff,node-xlsx,p0-transfer-capabilities,supabase-storage-transport,xls-launch-phase}.test.mjs
```

24 passed, 0 failed, 1 skipped (opt-in bubblewrap integration). Includes truncated OLE, unsupported BOF, injected FILEPASS, malformed record length, input limit, merged headers, blanks, zero, dash, numeric and string values, owner and digest rejection, invalid ranges, truncation, resume, missing launcher classification, XLSX and storage tests. No real password-protected workbook or live foreign account was used. Additional local guest fault injection in a disposable copy found no process, require, fetch, WebSocket, std or os. A generated 8,000,001-byte result was rejected and an infinite loop terminated after 14.114 s. Independent xlrd cache comparison matched all 252 formula cells in archive/official/xls/47034743950/original.xls. No claim of exhaustive BIFF opcode coverage.

Authenticated read_official_file_chunk includes base64 inside JSON in content[0].text. structuredContent alone omits it. The receiver verified original and provenance identity, total length, contiguous offsets, exact decoded lengths, chunk digests, terminal offsets and independent whole-file SHA-256. See lib/v20-chunk-receiver.mjs. The live reconstruction used a separate bounded receiver. No owner payloads are published.

## C02-4

[Ledger at 4e5ba38](../data/audits/CODEX_C02_4_384_20261214.json) · [Offline verifier](../scripts/verify_xls_recovery_20261214.py) · [API table](https://www.e-stat.go.jp/dbview?sid=0003022755)

Run `python3 scripts/verify_xls_recovery_20261214.py` from the research repository. The key is month and industry. National, both sexes, all employed persons absent from work, unit 万人. Industry codes 00, 10, 67 and 78 cover all industries, manufacturing, accommodation and food service, and health and welfare. Absence does not establish cause. API minus original is reported without tolerance. The [published symbol rules](../data/audits/CHATGPT_C02_4_OFFICIAL_SYMBOL_RULES_20261214_2123.json) distinguish below-unit zero, no applicable figure and no collection or calculation. No target required marker conversion.

The seven historical comparison audits reproduce 288 unique keys, 249 equal and 39 different. PDF records retain page and audit pointers without invented A1 or byte hashes. The [official benchmark method](../data/audits/CHATGPT_C02_4_OFFICIAL_BENCHMARK_REVISION_METHOD_20261214.json) documents revisions but does not prove each rounded cell adjustment. All 39 remain separate, with no imputation or normalization.

2017 used all 12 owner originals on the 2015 census basis. Sheet 1 column N rows 15, 25, 82, 93 matched 48/48. The independent xlrd and WASM paths agreed on the populated first-sheet cells. 2018 used the newer II-3 publication scope for comparison with the current API. All 24 catalog IDs were checked against the registered owner index before acquisition. The newer 12 are OOXML despite the catalog label. Column P at the same rows matched 48/48 with explicit national, period, industry and unit labels. The January full-workbook Node path reached XLSX_XML_LIMIT at 60,001 cells. Independent targeted XML extraction in the isolated container used the workbook relationship, shared strings and first worksheet. No production XLSX change. The [dual catalog](../data/audits/CHATGPT_C02_4_2018_MONTHLY_DUAL_VINTAGE_24_OFFICIAL_FILES_20261214.json) retains separate 2015-basis legacy identities. There was no new discrepancy needing a second vintage. The newer label alone does not establish the census basis or equivalence.

January–April 2018 used authenticated owner receipts. May returned RECOVERY_STATE_WRITE_FAILED. The saved-file recheck found no May–December matches and no corresponding prepared entry was identified. [Direct official responses and provenance](../data/audits/CODEX_II3_2018_DIRECT/) preserve those eight e-Stat files. Their provenance digests refer to adjacent JSON files, not JPSRE objects. Immediate, saved and sha256sum hashes agreed.

## Other items

[2016 national sports source](https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031577972&fileKind=0) and [original record](../data/audits/RESEARCH_C07_9_SPORT_2016_ORIGINAL_20261214_1624.json) identify A. Table 3 on A00300 distinguishes participation rate in percent from days per year. O7:O9 and the sex labels identify O11 total 68.8, O26 men 73.5 and O41 women 64.4 for persons aged 10 and above. Estimated populations in thousands in N11/N26/N41 are 113300/55207/58093. Counts in M11/M26/M41 are samples 179297/85299/93998. These measures cannot establish opportunity restrictions. Preserve the separate 2021–22 bounded decision.

C02-15 shares the legacy XLS launcher issue for the Ministry of Health, Labour and Welfare local monthly survey. The [owner manifest](../data/audits/JPSRE_C02_15_2017_2024_96_MONTH_LOCAL_OFFICIAL_ARCHIVE_20261214.json) identified 24 monthly XLS files. Deduplicating 35 matching index entries yielded 24 independent receipts. The [local parser results](../data/audits/CODEX_C02_15_XLS_REUSE_20261215.json) cover 24/24 workbooks and 96 sheets. Structural result only. The separate XLSX XML issue and statistical QA remain open. No repeat of earlier split-file audits.
