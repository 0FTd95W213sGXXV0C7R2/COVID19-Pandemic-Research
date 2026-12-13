#!/usr/bin/env python3
"""Fail-closed 49-ID QA batch checkpoint: preserve actual evidence without promoting QA."""
import argparse
import hashlib
import json
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
ASSIGNED = set("""
P01-6 P01-7 P01-10 P01-18 P01-20 P01-22 P01-23 P02-1
E00-4 E00-7 E00-8 E00-12 E00-13
A01-1 A03-4 A03-6 A05-13
H01-12 H02-11 H03-1 H03-7 H04-5 H04-9 H05-6 B01-5
C01-1 C01-9 C01-12 C01-16
C02-4 C02-6 C02-15 C03-1 C03-6 C04-1 C04-9 C07-9 NEW-SUPPLY-01
X01-1 X01-3 X01-4 X01-19 X01-20
A02-1 A04-1 A04-3 A05-2 H01-2 H05-5
""".split())

def read_json(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source)

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if len(ASSIGNED) != 49:
        raise ValueError("49-ID assignment count changed")
    main_qa = read_json(ROOT / "data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json")
    items = main_qa["items"]
    official = {r["id"]: r["item_qa"] for r in items}
    if len(items) != 109 or len(official) != 109:
        raise ValueError("Unexpected 109-item official QA baseline")
    if not all(official.get(k) == "HOLD" for k in ASSIGNED):
        raise ValueError("Assignment or official QA status changed; reconcile before proceeding")
    if sum(x == "PASS" for x in official.values()) != 18:
        raise ValueError("Formal QA baseline changed; re-evaluate before proceeding")
    if len(set(official) - ASSIGNED - {k for k, v in official.items() if v == "PASS"}) != 42:
        raise ValueError("ChatGPT/Codex partition not disjoint 49/42")
    execution = read_json(args.input / "execution.json")
    selected = execution["selected_ids"]
    if len(selected) != 49 or set(selected) != ASSIGNED:
        raise ValueError("Actual executed selection differs from fixed 49-ID assignment")
    results = execution["tasks"]
    by_id = {k: [] for k in ASSIGNED}
    artifact_receipts = []
    for item in results:
        task_id = item["task_id"]
        key = next((a for a in ASSIGNED if task_id.startswith(a + "-")), None)
        if key is None:
            raise ValueError("Unassigned task result: " + task_id)
        by_id[key].append(item)
        for relative in item.get("output_paths", []):
            source = (args.input / relative).resolve()
            if not source.is_relative_to(args.input.resolve()) or not source.is_file():
                raise ValueError("Result evidence missing or outside work dir: " + relative)
            # Keep actual source pages in the Actions artifact; avoid giant Git commits.
            receipt = {"item_id": key, "task_id": task_id, "artifact_path": str(relative),
                       "byte_size": source.stat().st_size, "sha256": sha256(source),
                       "committed_to_git": source.stat().st_size <= 2_000_000}
            if receipt["committed_to_git"]:
                dest = args.output / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
                if sha256(dest) != receipt["sha256"]:
                    raise ValueError("Checkpoint copy hash mismatch")
            artifact_receipts.append(receipt)
    for state_file in sorted((args.input / "tasks").glob("*/task.json")):
        dest = args.output / "tasks" / state_file.parent.name / "task.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(state_file, dest)
        if sha256(dest) != sha256(state_file):
            raise ValueError("Task receipt copy mismatch")
    # Keep newly acquired API response snapshots as durable repository originals.
    # This is separate from a transport-byte hash of the upstream HTTP body.
    baseline_archive = ROOT / "data/audits/R440_NEW_ORIGINAL_PAGE_ARCHIVE.json"
    prior_page_shas = set()
    if baseline_archive.is_file():
        prior_page_shas.update(x["saved_sha256"] for x in read_json(baseline_archive)["new_originals"])
    raw_destination = ROOT / "data/raw/research/qa_alternative_20261213"
    for prior in raw_destination.glob("*/*/*.json"):
        prior_page_shas.add(sha256(prior))
    new_source_pages = []
    today_jst = datetime.now(ZoneInfo("Asia/Tokyo")).date().isoformat()
    for state in results:
        if state.get("handler") != "resume_estat":
            continue
        task_id = state["task_id"]
        ident = task_id.split("-estat-", 1)[0]
        folder = args.input / "tasks" / task_id
        checkpoint = read_json(folder / "checkpoint.json")
        for page in checkpoint["pages"]:
            if not str(page["retrieved_at_jst"]).startswith(today_jst):
                continue
            if page["sha256"] in prior_page_shas:
                continue
            source = folder / "pages" / page["file"]
            raw = source.read_bytes()
            if hashlib.sha256(raw).hexdigest() != page["sha256"]:
                raise ValueError("Unverified new original page: " + task_id)
            obj = json.loads(raw)
            details = obj["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["RESULT_INF"]
            if (int(details["FROM_NUMBER"]), int(details["TO_NUMBER"])) != (
                int(page["start"]), int(page["end"])
            ):
                raise ValueError("Source page range mismatch: " + task_id)
            dest = raw_destination / ident / task_id / page["file"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists() and sha256(dest) != page["sha256"]:
                raise ValueError("Existing archived original differs")
            shutil.copyfile(source, dest)
            if sha256(dest) != page["sha256"]:
                raise ValueError("New original copy hash mismatch")
            prior_page_shas.add(page["sha256"])
            new_source_pages.append({
                "item_id": ident, "task_id": task_id,
                "official_table": checkpoint["filters"]["statsDataId"],
                "start": page["start"], "end": page["end"],
                "original_retrieved_at_jst": page["retrieved_at_jst"],
                "saved_path": dest.relative_to(ROOT).as_posix(),
                "saved_sha256": page["sha256"],
                "api_response_sha256_reported": page["response_sha256"],
                "independent_upstream_transport_hash_verified": False,
            })
    statuses = []
    for key in sorted(ASSIGNED):
        tasks = by_id[key]
        ran = [t for t in tasks if t.get("handler") != "manual"]
        statuses.append({"id": key, "baseline_qa": "HOLD",
                         "actual_auto_tasks": len(ran),
                         "manual_review_not_completed": any(t.get("handler") == "manual" for t in tasks),
                         "new_original_values_verified": False,
                         "tasks": [{"task_id": t["task_id"], "handler": t["handler"],
                                    "state": t["verification_state"],
                                    "checked_at_jst": t.get("checked_at_jst"),
                                    "last_error": t.get("last_error")} for t in tasks]})
    counts = Counter(t["verification_state"] for t in results)
    summary = {"recorded_at_jst": datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
               "executor": "GitHub Actions / existing Python acquisition runner",
               "target_assignment": "Codex 49 IDs, independent replacement, no PR22 mutation",
               "source_runner": "scripts/research_management/run_acquisition_qa.py",
               "selected_item_count": 49,
               "items_with_real_automated_attempts": sum(bool([t for t in by_id[k] if t.get("handler") != "manual"]) for k in ASSIGNED),
               "items_with_manual_only_tasks": sum(not any(t.get("handler") != "manual" for t in by_id[k]) for k in ASSIGNED),
               "run_state_counts": dict(counts),
               "captured_artifacts": artifact_receipts,
               "new_originals_persisted": new_source_pages,
               "new_original_source_cells": sum(p["end"] - p["start"] + 1 for p in new_source_pages),
               "items": statuses,
               "formal_QA_PASS_before": 18,
               "formal_QA_PASS_after": 18,
               "new_formal_QA_PASS": 0,
               "official_QA_file_modified": False,
               "source_http_byte_hash_independently_verified_by_this_wrapper": False,
               "meaning_and_scope_QA": "NOT_ASSESSED_BY_THIS_CHECKPOINT",
               "analysis": "NOT_RUN",
               "limitations": "Comparator or cache verification covers only its named subset. Manual-required means NOT EXECUTED. Do not infer 49-ID QA closure from row count or from artifact existence."}
    write_json(args.output / "summary.json", summary)
    write_json(args.output / "execution.json", execution)
    if read_json(args.output / "summary.json")["new_formal_QA_PASS"] != 0:
        raise ValueError("Unexpected automatic promotion")
    print(json.dumps({"recorded_at_jst": summary["recorded_at_jst"],
                      "item_count": 49,
                      "automated_item_attempts": summary["items_with_real_automated_attempts"],
                      "status_counts": summary["run_state_counts"],
                      "new_pass": 0}, ensure_ascii=False))

if __name__ == "__main__":
    main()
