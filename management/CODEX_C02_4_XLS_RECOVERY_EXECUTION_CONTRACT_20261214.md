# Codex execution contract — C02-4 legacy XLS recovery and 96-cell closure

Issued: 2026-12-14 23:40:03 JST (JPSRE capability check). Execute, do not merely propose a plan. User has requested Codex to resolve this blocker. Scope: engineering recovery and source QA, not statistical inference or expansion of research scope.

## 1. Inputs and authority
Research repo: 0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research, branch research/acquisition-qa-r142.
Engine repo: 0FTd95W213sGXXV0C7R2/japan-public-statistics-engine.
Read current HEADs, management/README.md, management/POLICY.md, management/PROGRESS.md, management/HANDOFF.md, management/PROBLEMS.md and current formal QA ledger data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json. Follow the current adopted QA rules and preserve concurrent updates.
Read these exact research inputs:
- data/audits/CHATGPT_C02_4_2017_12_LEGACY_XLS_OWNER_ORIGINALS_AND_PARSER_GATE_20261214.json (12 owner-verified originals, hashes, provenance, sizes).
- data/audits/CHATGPT_C02_4_2018_MONTHLY_DUAL_VINTAGE_24_OFFICIAL_FILES_20261214.json (two separate 12-month catalog series).
- data/audits/CHATGPT_C02_4_2017_BIFF_LAUNCHER_REVALIDATION_20261214.json.
- Find existing C02-4 API raw records and prior 288-cell comparison audits by repository search; recover exact four monthly coordinates, definitions, units and vintage mapping from them, not guesses.
Engine issue https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/52 and draft PR https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/pull/53. CI blocker issue #54. PR base at inspection: codex/v20-storage-verified-20261214; head fix/issue-52-launch-phase-diagnostics-20261214. Verify current refs before editing.
Known production dpl_39wr7hygda9xDezj6rXUostAvyui, commit 70a827d18b6e8451055a0b92e1a44d6da4b5299577236ed9734fdcd808c5034d. XLS route LOCAL_LANDLOCK status UNKNOWN, XLSX NODE_XLSX_WORKER AVAILABLE. Do not assume these remain current.

## 2. Mandatory invariants
- No redownload of the 12 saved 2017 originals; use owner archive. No bypass of owner auth, Landlock/seccomp or equivalent verified isolation, no unrestricted execution, no secrets in logs or GitHub. No untrusted workbook macro execution, external links, formula evaluation, network access by parser, or write access beyond designated temporary storage.
- Keep existing size, time, output and memory limits; validate OLE/BIFF structure, bounds, cycles, malformed records, encrypted files, unsupported formats and resource exhaustion. Reject safely, no partial success falsely labeled complete.
- Do not modify raw data, silently convert missing/suppressed values to zero, choose a vintage by numerical closeness, or mix series. Do not promote QA based on parser success.
- Avoid repeated nonretryable calls, duplicate acquisition, unnecessary deployments or paid resource changes. No new paid infrastructure without user approval. Existing user authorization permits a single consolidated production deployment only after protected preview acceptance and rollback readiness; otherwise report the exact blocker.
- Preserve unrelated branches, files, ongoing research and concurrent changes. No force push. Use least privilege and fresh HEAD/expected blob SHA for shared records.

## 3. Engineering execution
Inspect lib/v20-files.mjs, lib/v20-owned-official-file.mjs, scripts/parser_guard_v20.py, lib/v20-parser-worker-client.mjs and current tool schemas/response adapters. Review PR #53, do not duplicate it.
1. Trace approved Python executable probing vs spawn ENOENT in the actual deployed environment. Use the existing allowlisted launchPhase diagnostic. Verify packaging, interpreter, loader, sandbox compatibility and dependencies with evidence. Do not infer cause solely from LAUNCHER_MISSING.
2. Select a supported isolated execution route: repair the local guarded launcher if feasible; otherwise use an existing authenticated isolated remote worker compatible with the current protocol, or implement an equivalently isolated bounded BIFF parser worker on supported runtime. Document threat model and actual isolation. A plain Node library in the API process is not equivalent isolation. If production provisioning is blocked, still complete independent research extraction using a trusted isolated local process where authenticated original bytes are accessible.
3. Inspect read_official_file_chunk / transfer_official_file response schemas and actual raw response (including adapter filtering). Determine whether bytes are present but stripped or not emitted. Restore an explicit owner-authenticated bounded byte delivery route if necessary; do not expose public URLs or change authorization. Keep metadata-only behavior compatible where required. Use existing authenticated transfer instead of inventing endpoints if possible.
4. Test with known saved 2016 fixture SHA b423a16054ce4ae3a304f478a531819871b653dd1609218cc4fbf6fb6a551633 (58,368 bytes) and 2017-01 SHA 722703b1d9fec01584d3183cfb90e1b3ff2052adbc6dc3ab5e2ba6acfe73302c (1,246,720 bytes). Verify receiver-side SHA independently, not merely server digest echo. Persist parsed manifest and read back bounded sheet/cell results.
5. Run focused actual tests, including valid BIFF8, invalid/truncated OLE, wrong owner, missing auth, invalid offsets, digest mismatch, oversized input/output, timeout, malicious links/macros, unsupported/encrypted workbook, parser crash, missing launcher and XLSX/CSV regression. Assert failures do not archive successful results. Run existing regression suite when feasible. If Actions #54 still has no runner, run equivalent tests in available trusted local environment and report CI separately; no repeated blind reruns.
6. Protected preview: verify actual isolation, same saved SHA, parser output, provenance, owner readback and denial tests. Check deployment quota and rollback target. Only then consolidate production deploy, repeat authenticated acceptance and record deployment ID/commit. If no access, do not pretend deployment succeeded.

## 4. Research execution (can proceed independently of production fix)
Use existing 2017 owner archive and the 2018 dual-vintage catalog. For 2018 first search owner index by exact resource/URL/hash; acquire only missing originals from the recorded official e-Stat URLs, with bounded resumable jobs and provenance. Keep the two series separate; verify labels and census base from publisher documentation. Preserve all 24 catalog entries even if only one series is needed for a given comparison; obtain missing originals as needed to establish version correspondence, document any unnecessary duplicate or inaccessible original. Never use a newer vintage as a substitute for old without labeling.
Use a pinned BIFF-capable reader (e.g. xlrd in an isolated local environment), or the repaired verified worker. Read actual cells, headers, merged-header context, notes and displayed missing markers; preserve raw values and coordinates. Independently spot-check representative cells using a second trusted reader or publisher rendering where available; do not count this as a separate observation.
Recover the 96 expected coordinate keys from saved API data, confirm 48 per year and 4 per month. For every key, record month, API table ID and category codes, source statInfId, vintage, SHA, sheet, A1 address, row/column labels, region, sex, status, industry, unit, raw cell type/value, normalized value, API raw value, conversion rule, difference, classification and evidence for any vintage difference. Record actual timestamps JST. Use decimal arithmetic and explicit published rounding only. Preserve missing and suppressed markers distinctly.
Classify each unique coordinate as EXACT, DOCUMENTED_VINTAGE_DIFFERENCE, UNEXPLAINED_DIFFERENCE, MISSING_OR_UNREADABLE, or NOT_COMPARABLE. Only the first two count toward the established resolved comparison metric; documented vintage difference requires independent publisher evidence, not just a mismatch. Never count both 2018 vintages twice.

## 5. Executable acceptance logic (Python reference; adapt to actual repository schemas)
```python
from hashlib import sha256
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

def verify_original(payload, expected_bytes, expected_sha):
    assert len(payload) == expected_bytes
    assert sha256(payload).hexdigest() == expected_sha
    assert payload[:8] == bytes.fromhex("D0CF11E0A1B11AE1")

def validate_comparison(rows, expected_keys):
    keys = [tuple(r["key"]) for r in rows]
    assert len(expected_keys) == 96
    assert len(set(keys)) == len(keys)
    assert set(keys) == set(expected_keys)
    assert Counter(k[0][:4] for k in keys) == {"2017": 48, "2018": 48}
    assert all(n == 4 for n in Counter(k[0] for k in keys).values())
    allowed = {"EXACT", "DOCUMENTED_VINTAGE_DIFFERENCE",
               "UNEXPLAINED_DIFFERENCE", "MISSING_OR_UNREADABLE",
               "NOT_COMPARABLE"}
    for r in rows:
        assert r["classification"] in allowed
        if r["classification"] in {"EXACT", "DOCUMENTED_VINTAGE_DIFFERENCE"}:
            assert all(r.get(f) for f in ("source_sha256", "sheet", "cell",
                                         "vintage", "unit", "evidence"))
            assert r.get("receiver_sha_verified") is True
        if r["classification"] == "EXACT":
            assert r["normalized_value"] == r["api_normalized_value"]
        if r["classification"] == "DOCUMENTED_VINTAGE_DIFFERENCE":
            assert r.get("publisher_vintage_evidence")
    counts = Counter(r["classification"] for r in rows)
    resolved = counts["EXACT"] + counts["DOCUMENTED_VINTAGE_DIFFERENCE"]
    return {"recorded_at_jst": datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
            "new_resolved": resolved, "new_unresolved": 96-resolved,
            "classification_counts": dict(counts),
            "closure_candidate": resolved == 96}
```
This is a reference gate, not a complete parser or proof of semantic equivalence. Independently validate coordinate mapping, provenance, version evidence and current prior baseline before invoking. Historical baseline 288/384 = 249 exact + 39 documented differences; if unchanged, new resolved total = 288 + new_resolved. Reconcile concurrent updates by key, not by blindly adding counts. If all 96 resolved, 384/384 is comparison completion only, not automatically full research QA.

## 6. Required deliverables and stopping conditions
Commit implementation and tests to engine branch/PR; publish an acceptance report in engine repo with actual commands, results, failures/skips, isolation evidence, deployment status and rollback. Update Issue #52 and PR #53; close only when production acceptance actually succeeds. Issue #54 remains separate.
Commit research audit JSON + per-coordinate CSV + reproducible extraction/comparison script (no credentials), source manifest and evidence references under existing research directory conventions. Update PROGRESS, HANDOFF, PROBLEMS and relevant Issue #20 with actual JST, hashes, results and exact next action; read back committed files. Update formal QA ledger only for gates demonstrably satisfied under current rules; preserve existing bounded S-PASS, legacy HOLD, C PARTIAL, I NOT_ASSESSED and A NOT_AUTHORIZED unless independently justified under current policy. No fabricated PASS.
Execution priority: (1) independent 2017 extraction 48 cells, (2) 2018 vintage-specific 48 cells, (3) general production repair and acceptance, running independent tracks in parallel where safe. Do not stop after writing another diagnosis if a verified alternative can finish the research. If blocked, complete all independent work, provide exact missing permission/runtime/resource and reproducible resume command; never invent test success.
Final report: links to immutable commits, 2017/2018 original counts and verified bytes, exact/difference/unresolved counts, production and QA status separately, new issues only if distinct, residual blockers. No background promises. 
