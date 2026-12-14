# Codex execution contract — production XLS recovery and C02-4 completion

Recorded JST: 2026-12-14 23:40 (minute precision; capability evidence 23:40:03.456 JST).
Priority: P0. Execute, do not merely propose or repeat diagnostics.

```yaml
contract_version: 1
repositories:
  engine: 0FTd95W213sGXXV0C7R2/japan-public-statistics-engine
  research: 0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research
  research_branch: research/acquisition-qa-r142
  engine_issue: 52
  existing_draft_pr: 53
baseline:
  deployment: dpl_39wr7hygda9xDezj6rXUostAvyui
  error: [PARSER_UNAVAILABLE, PARSER_STARTUP_FAILED, LOCAL_LANDLOCK, LAUNCHER_MISSING]
  xls_capability: UNKNOWN
  xlsx_capability: AVAILABLE
  c02_4_compared: 288
  c02_4_target: 384
  exact: 249
  documented_vintage_differences: 39
  missing_2017: 48
  missing_2018: 48
constraints:
  preserve_owner_isolation: true
  preserve_fail_closed_sandbox: true
  preserve_original_hashes: true
  avoid_duplicate_downloads: true
  never_commit_credentials: true
  no_false_pass: true
  minimize_paid_resources: true
  production_promotion: only_after_acceptance
```

## 0. Synchronize and lock scope
Read current heads, open issue #52, draft PR #53, engine deployment configuration and research management/README.md, POLICY.md, QA_STANDARD_20261214.md, PROGRESS.md, HANDOFF.md, PROBLEMS.md and formal QA ledger. Read latest parallel changes before every write; use optimistic concurrency, append evidence, never overwrite unrelated work. Existing counts are historical baseline, not a substitute for current ledger. Do not redo completed work.

## 1. Evidence and fixtures
- Engine issue: https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/52
- Diagnostic PR: https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/pull/53
- Research audit: data/audits/CHATGPT_C02_4_2017_BIFF_LAUNCHER_REVALIDATION_20261214.json
- 2017 manifest: data/audits/CHATGPT_C02_4_2017_12_LEGACY_XLS_OWNER_ORIGINALS_AND_PARSER_GATE_20261214.json
- 2018 dual-vintage manifest: data/audits/CHATGPT_C02_4_2018_MONTHLY_DUAL_VINTAGE_24_OFFICIAL_FILES_20261214.json
- Independent BIFF candidate: data/audits/RESEARCH_C07_9_2016_SPORT_XLS_BIFF8_CANDIDATE_STRUCTURE_QA_20261214.json
- Launcher triage: data/audits/DOT-AUD-20261214-171_C07_9_XLS_RECEIVER_AND_LAUNCHER_TRIAGE.json
- Existing stored XLS A: SHA256 b423a16054ce4ae3a304f478a531819871b653dd1609218cc4fbf6fb6a551633, 58368 bytes.
- Existing stored XLS B: SHA256 722703b1d9fec01584d3183cfb90e1b3ff2052adbc6dc3ab5e2ba6acfe73302c, 1246720 bytes, provenance 1596fe371bb3e4da2feb78f6a45f737b6bbd91ad57ae9e84c4c02d9ee90c30da.

## 2. Fix the actual engine failure
Inspect lib/v20-files.mjs, lib/v20-owned-official-file.mjs, scripts/parser_guard_v20.py, v20-parser-worker-client.mjs and actual deployment runtime. PR #53 differentiates EXECUTABLE_PROBE from PROCESS_SPAWN but does not repair the parser. Reuse its safe changes if still applicable. Determine actual executable presence, permissions, dynamic loader and runtime compatibility using bounded diagnostics in protected preview. Do not infer missing Python solely from ENOENT. Do not keep retrying unchanged production.

Choose one supported implementation based on observed runtime:
A. Provision a genuinely available approved Python runtime with pinned XLS dependencies and functioning Landlock/seccomp.
B. Use existing authenticated REMOTE_WORKER contract with isolated worker, strict endpoint validation, owner binding, bounded time/memory/output and no outbound network during parse.
C. Implement an isolated BIFF parser compatible with deployment, with equivalent resource and security guarantees.
Do not disable sandbox, accept arbitrary PATH executable, parse untrusted XLS in unrestricted application process, or silently substitute CSV/XLSX. Do not expose archive credentials or owner bytes publicly. If a route is impossible, test the next feasible route; do not repeatedly report the same blocker.

## 3. Fix authenticated byte transfer if necessary
The 2017 January transfer returned AUTHENTICATED_CHUNKS metadata, but the receiver did not receive actual byte payload. Inspect actual response schema, MCP serialization and chunk limits. Provide bounded owner-authenticated payload or secure receiver route, with offset, length, total size, digest and stable identity. Verify no gaps, overlap or truncation; independently reconstruct SHA-256 from received bytes. Never treat metadata digest as independent verification. Do not change existing archive identity. Test wrong owner, wrong digest, invalid range, truncated chunk and resume. If parser works directly on verified archive, transfer repair may proceed separately but must not be falsely marked fixed.

## 4. Executable acceptance logic (Python-style pseudocode; adapt to actual APIs)
```python
def accept_engine(preview, production, fixtures):
    for env in (preview, production):
        for f in fixtures:
            original = owner_readback(env, f.sha256)
            assert original.verified and original.size == f.size
            parsed = parse_existing_original(env, f.sha256)
            assert parsed.success and parsed.parsed_sha256
            manifest = owner_read_parsed_manifest(env, parsed.parsed_sha256)
            assert manifest.original_sha256 == f.sha256
            assert manifest.sheet_count > 0
            assert verify_real_cells_against_independent_reader(f, manifest)
        assert negative_tests_pass(env)  # bounded, authorized, non-destructive
        assert xlsx_regression_pass(env)
        assert isolation_evidence_verified(env)
        if env == preview:
            promote_verified_build_only()
    return "ENGINE_ACCEPTED"

def complete_research(current_ledger, original_manifest, catalog_2018):
    expected = derive_exact_target_keys_from_existing_audits()
    pending = expected - current_ledger.verified_keys
    for key in sorted(pending):
        source = select_official_source_matching_period_and_vintage(key)
        original = reuse_verified_archive_or_acquire_once(source)
        cell = extract_with_headers_and_coordinates(original, key)
        api = load_existing_api_value_or_fetch_missing_only(key)
        result = compare_preserving_units_and_missing_markers(cell, api)
        persist_evidence_atomically(key, result)
    assert unique_verified_keys() == expected
    assert all_differences_resolved_or_explicitly_blocked()
    apply_current_research_qa_standard_without_automatic_promotion()
```
Functions above are specification placeholders, not existing callable APIs. Implement actual runnable tests/scripts in appropriate repositories; do not claim pseudocode execution.

Required tests: valid real XLS (both stored fixtures); corrupt OLE/BIFF; unsupported/encrypted workbook; malformed record/oversized output; timeout; missing launcher; wrong owner; manifest persistence/readback; XLSX and storage regression. Test blank vs zero vs literal dash, merged headers, shared strings, numeric RK/NUMBER and cached formula handling where encountered. Never execute macros or formulas. Use focused real tests; mock tests alone are insufficient. If CI runner fails, use available local/preview execution and record actual evidence; do not mark skipped tests passed.

## 5. Complete C02-4 after parser recovery
2017: reuse all 12 stored originals, four target cells per month (48). 2018: two separate 12-month publication vintages, 24 catalog entries; check latest archive first and acquire only missing originals needed for comparison and vintage adjudication. Keep both vintage identities separate; do not assume newer/older equivalence. Recover exact four target keys, definitions and existing API reference from prior audits; never guess row/column or series. Confirm national scope, period, sex, employment status, industry, unit, census basis, revisions and source footnotes. Record source URL, original/provenance SHA, sheet, A1 coordinate, raw cell, header context, unit, API table/category/time/value, difference and classification. Preserve missing markers. Count unique target keys, not files or duplicate vintage comparisons. Historical target 384; 96 remaining as of baseline. Reconcile latest parallel work first. Existing 39 vintage differences require documentary support; unexplained differences remain unresolved. Do not alter 249 exact comparisons without evidence.

## 6. Reuse repair for C07-9 and other blocked XLS work
Read latest QA ledger and problems register; identify items actually blocked by the same parser. Reuse repaired route, avoid duplicate downloads and duplicate audits. For C07-9 verify source-linked cells and statistical semantics independently; candidate BIFF audit is not production acceptance. Apply current QA standard per item; parser success alone is not S-PASS, integration or analysis authorization.

## 7. Deliverables and stop conditions
- Engine code, pinned dependencies/config, focused tests, PR and deployment evidence.
- Production authenticated real XLS parse for both stored fixtures; parsed manifests and actual source cells verified; independent transfer hash if transfer repair claimed.
- C02-4 per-key machine-readable comparison ledger and summary, with actual counts and unresolved differences.
- Update engine issue #52/PR #53, research PROGRESS/HANDOFF/PROBLEMS and formal ledger only when warranted; timestamp every record in ISO8601 JST (+09:00). Record commit/deployment IDs, commands, test outcomes, source links, exact blockers and next resumable checkpoint.
- Write final report management/CODEX_XLS_RECOVERY_ACCEPTANCE_20261214.md. Separate ENGINE_ACCEPTED, TRANSFER_ACCEPTED, C02_4_COMPLETE, QA status. Do not close issue #52 without production evidence.
- Continue through implementation, test, protected preview, promotion and research comparison within available execution budget. If hard external access/credential/runtime constraint prevents completion, preserve work and state precisely what owner action is necessary; never invent successful tests or bypass controls. No repeated unchanged probes, no unnecessary broad acquisitions, no paid provisioning without authorization.
