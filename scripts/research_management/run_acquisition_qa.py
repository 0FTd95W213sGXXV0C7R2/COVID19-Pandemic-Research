#!/usr/bin/env python3
"""Dispatch explicitly supported acquisition and verification tasks from the R147 queue."""
import argparse
import csv
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from acquisition_qa import AUDITS, JST, REGISTER, ROOT, digest, inspect_file, write_json
from recompute_qa import evaluate, evidence_bytes
from recheck_r147 import absence, activity, age_population, annual_proxy, api_check, mortality, policy_intervals, workbook
from resume_estat import filters, resume

QUEUE = AUDITS / "ACQUISITION_TASK_QUEUE_R147_20261208.json"
CACHE = AUDITS / "ACQUISITION_CACHE_INDEX_R147_20261208.json"
DECISIONS = AUDITS / "CONDITION_EVIDENCE_R192_20261208.json"
SERIES = AUDITS / "SERIES_QA_R192_20261208.json"
API_TASKS = {
    "activity": ("H03-7", [351]),
    "screening_other": ("A03-4", [101]),
    "screening_count": ("A03-4", [101, 201, 301]),
    "absence": ("C02-4", [51, 101, 151]),
    "mortality_rate": ("H01-8", [101, 201, 301]),
}
# Counts are the exact scope of each existing approved independent comparator.
COMPARATORS = {
    "H01-8": (mortality, 352, 352),
    "H03-7": (activity, 270, 270),
    "A05-2": (age_population, 228, 228),
    "C05-4": (lambda: api_check("income", "data/audits/C05_4_INCOME_API_20261207.json"), 63, 63),
    "C01-12": (lambda: workbook("C01-12"), 18, 18),
    "C03-6": (lambda: workbook("C03-6"), 678, 859),
    "H04-9": (lambda: workbook("H04-9"), 190, 266),
    "P01-6": (policy_intervals, 65, 65),
    "P01-7": (policy_intervals, 65, 65),
    "P01-20": (annual_proxy, 3, 3),
    "C02-4": (absence, 9, 9),
}
EXPECTED_SERIES = {k for k in COMPARATORS if k not in {"P01-6", "P01-7", "P01-20", "C02-4"}}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def canonical(url):
    p = urlsplit(url)
    return urlunsplit((p.scheme, p.netloc, p.path, urlencode(sorted(parse_qsl(p.query))), ""))


def task_manifest(queue, cache):
    artifacts = {canonical(r["url"]): r for r in cache["sources"]}
    manifest = {}
    for item in queue["items"]:
        ident = item["id"]
        tasks = []
        if ident in COMPARATORS:
            _, matches, slots = COMPARATORS[ident]
            tasks.append({"task_id": ident + "-coordinate", "handler": "coordinate_recheck", "route": "offline",
                          "expected_scope": "R147の既存照合契約内", "expected_keys": slots,
                          "expected_numeric_matches": matches,
                          "dependencies": ["scripts/research_management/recheck_r147.py"],
                          "input_parameters": {"variable_id": ident}})
        for name, (owner, positions) in API_TASKS.items():
            if ident != owner:
                continue
            initial = AUDITS / f"R147_API_{name}.json"
            entry = load(initial)
            paths = [initial, *(AUDITS / "r148_api" / f"{name}_{p}.json" for p in positions)]
            # Include later committed continuation pages, ordered by official start position.
            later = {}
            for directory in sorted(AUDITS.glob("r*_api")):
                if directory.name == "r148_api":
                    continue
                for candidate in directory.glob(f"{name}_*.json"):
                    position = int(candidate.stem.rsplit("_", 1)[1])
                    if position in positions or position in later:
                        raise ValueError(f"Duplicate committed seed position: {name}/{position}")
                    later[position] = candidate
            paths.extend(later[p] for p in sorted(later))
            # R440 archived original response pages are immutable continuation seeds.
            # Reuse the verified 6,000 cells before requesting a later e-Stat position.
            archive_roots = [
                ROOT / "data/raw/research/r440" / ident / (ident + "-estat-" + name),
                ROOT / "data/raw/research/qa_alternative_20261213" / ident / (ident + "-estat-" + name),
            ]
            archived = sorted(
                (page for folder in archive_roots for page in folder.glob("*.json")),
                key=lambda page: int(page.stem),
            )
            known_positions = {int(p.stem.rsplit("_", 1)[-1]) for p in paths[1:] if p.stem.rsplit("_", 1)[-1].isdigit()}
            for original in archived:
                position = int(original.stem)
                if position in known_positions:
                    raise ValueError(f"Duplicate archived e-Stat page seed: {ident}/{name}/{position}")
                known_positions.add(position)
                paths.append(original)
            tasks.append({"task_id": ident + "-estat-" + name, "handler": "resume_estat", "route": "api",
                          "input_parameters": filters(entry["provenance"]["parameters"]),
                          "dependencies": [str(p.relative_to(ROOT)) for p in paths],
                          "expected_scope": "第147回と同じ絞り込み。取得完了と項目QAを別に判定",
                          "expected_keys": entry["provenance"]["pagination"]["TOTAL_NUMBER"]})
        seen = set()
        for url in item["official_urls"]:
            original = artifacts.get(canonical(url))
            if not original or not original.get("github_path") or original["sha256"] in seen:
                continue
            seen.add(original["sha256"])
            tasks.append({"task_id": ident + "-cache-" + original["sha256"][:12],
                          "handler": "verify_cache", "route": "cache", "expected_scope": "バイト・形式の確認",
                          "expected_keys": None, "input_parameters": original,
                          "dependencies": [original["github_path"]]})
        research = item.get("researcher_judgment")
        if not tasks or item["pending_conditions"]:
            tasks.append({"task_id": ident + "-review", "handler": "manual", "route": "manual",
                          "reason": "研究者判断が必要" if research else "項目全体の証拠確認を自動化していない",
                          "next_action": item["resume"], "dependencies": [],
                          "expected_scope": item["scope_in_register"], "expected_keys": None,
                          "input_parameters": {"pending_conditions": item["pending_conditions"]}})
        manifest[ident] = tasks
    return manifest


def select(queue, manifest, ids, route, cap, previous_output=None):
    known = {r["id"] for r in queue["items"]}
    chosen = set(ids)
    if chosen - known:
        raise ValueError("Unknown variable IDs: " + ", ".join(sorted(chosen - known)))
    items = []
    for row in queue["items"]:
        ident = row["id"]
        if chosen and ident not in chosen:
            continue
        tasks = manifest[ident]
        if not chosen and row["item_qa"] == "PASS" and not any(t["route"] == "api" for t in tasks):
            continue
        tasks = [t for t in tasks if route == "all" or t["route"] == route]
        if previous_output and not chosen:
            done = {"ACQUISITION_COMPLETE", "COORDINATES_MATCHED", "ORIGINAL_HASH_VERIFIED", "MANUAL_REQUIRED"}
            tasks = [t for t in tasks if not (previous_output / "tasks" / t["task_id"] / "task.json").is_file()
                     or load(previous_output / "tasks" / t["task_id"] / "task.json").get("verification_state") not in done]
        if tasks:
            items.append((ident, tasks))
    # A limit applies to variables rather than pages. Start executable work before manual-only work.
    if not chosen:
        items.sort(key=lambda x: not any(t["handler"] != "manual" for t in x[1]))
    return items[:cap]


def check_cache(original):
    path = ROOT / original["github_path"]
    raw = evidence_bytes(original["github_path"])
    if digest(raw) != original["sha256"] or len(raw) != original["bytes"]:
        raise ValueError("Original SHA-256 or size mismatch")
    receipt = {"sha256": digest(raw), "bytes": len(raw), "github_path": original["github_path"]}
    if original["kind"] in {"csv", "json", "xls", "xlsx", "zip"} and path.is_file():
        receipt["format_check"] = inspect_file(path, original["kind"])
    return receipt


def execute(task, output, app_id, max_pages, deadline):
    folder = output / "tasks" / task["task_id"]
    path = folder / "task.json"
    previous = load(path) if path.exists() else {}
    state = {**task, "last_error": None, "retry_count": previous.get("retry_count", 0),
             "output_paths": [], "checkpoint": "started", "verification_state": "REVIEW_REQUIRED"}
    handler = task["handler"]
    try:
        if handler == "manual":
            state.update(checkpoint="waiting_for_review", verification_state="MANUAL_REQUIRED")
        elif time.monotonic() + 16 >= deadline:
            state.update(checkpoint="deferred", verification_state="PENDING", last_error="DEADLINE_CHECKPOINTED")
        elif handler == "resume_estat":
            seeds = [ROOT / p for p in task["dependencies"]]
            page = resume(folder, task["input_parameters"], seeds, app_id, max_pages, deadline)
            state.update(checkpoint=page["next_position"], retry_count=page["retry_count"],
                         output_paths=[str((folder / "checkpoint.json").relative_to(output))],
                         verification_state="ACQUISITION_" + page["status"], last_error=page.get("last_error"))
        elif handler == "coordinate_recheck":
            key = task["input_parameters"]["variable_id"]
            fn, goal, _ = COMPARATORS[key]
            result = fn()
            matches = result.get("matched", result.get("matched_notice_records"))
            exact = matches == goal and (result.get("expected_only", 0) == 0 or key == "A05-2")
            if "nonnumeric_matched" in result:
                exact = exact and matches + result["nonnumeric_matched"] == task["expected_keys"]
            if key == "C02-4":
                exact = exact and not result["different_vintage"]
            receipt = folder / "comparison.json"
            write_json(receipt, result)
            state.update(checkpoint="compared", verification_state="COORDINATES_MATCHED" if exact else "REVIEW_REQUIRED",
                         output_paths=[str(receipt.relative_to(output))], numeric_matches=matches)
        elif handler == "verify_cache":
            receipt = folder / "original.json"
            write_json(receipt, check_cache(task["input_parameters"]))
            state.update(checkpoint="original_checked", verification_state="ORIGINAL_HASH_VERIFIED",
                         output_paths=[str(receipt.relative_to(output))])
        else:
            raise ValueError("Unregistered handler")
    except Exception as exc:
        # The operator can see the failure class; arbitrary upstream strings are not written to artifacts.
        state.update(checkpoint="failed", verification_state="ERROR", last_error=type(exc).__name__,
                     retry_count=state["retry_count"] + 1)
    state["checked_at_jst"] = datetime.now(JST).isoformat()
    write_json(path, state)
    return state


def series_snapshot(results, output):
    snapshot = load(SERIES)
    by_item = {r["input_parameters"]["variable_id"]: r for r in results
               if r["handler"] == "coordinate_recheck" and r.get("numeric_matches") is not None}
    updated = 0
    for item in snapshot["items"]:
        r = by_item.get(item["id"])
        if item["id"] not in EXPECTED_SERIES or not r:
            continue
        for entry in item["series"]:
            if entry["series_id"] != item["id"] + "/r147-verified-scope":
                continue
            entry["last_recheck"] = {"state": r["verification_state"], "checked_at_jst": r["checked_at_jst"],
                                     "evidence": r["output_paths"], "matched_coordinates": r["numeric_matches"]}
            updated += 1
    snapshot["runtime_rechecks"] = updated
    write_json(output / "series_qa.json", snapshot)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--ids", default="", help="Comma-separated exact variable IDs")
    mode.add_argument("--all-pending", action="store_true")
    parser.add_argument("--route", choices=("all", "offline", "api", "cache", "manual"), default="all")
    parser.add_argument("--max-items", type=int, default=15)
    parser.add_argument("--max-pages", type=int, default=5)
    parser.add_argument("--budget-seconds", type=int, default=900)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.max_items <= 109 or not 0 <= args.max_pages <= 20 or not 25 <= args.budget_seconds <= 1200:
        parser.error("Use max-items 1–109, max-pages 0–20 and budget-seconds 25–1200")
    queue = load(QUEUE)
    manifest = task_manifest(queue, load(CACHE))
    ids = [i.strip() for i in args.ids.split(",") if i.strip()]
    selected = select(queue, manifest, ids, args.route, args.max_items, args.output if args.all_pending else None)
    deadline = time.monotonic() + args.budget_seconds
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(args.output / "executable_queue.json", manifest)
    jobs = [t for _, tasks in selected for t in tasks]
    app_id = os.getenv("ESTAT_APP_ID", "").strip()
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda t: execute(t, args.output, app_id, args.max_pages, deadline), jobs))
    with REGISTER.open(encoding="utf-8-sig", newline="") as stream:
        qa = evaluate(list(csv.DictReader(stream)), load(DECISIONS))
    write_json(args.output / "register_qa.json", qa)
    history = [load(p) for p in sorted((args.output / "tasks").glob("*/task.json"))]
    series_snapshot(history, args.output)
    summary = {"checked_at_jst": datetime.now(JST).isoformat(), "selected_ids": [i for i, _ in selected],
               "registered_variables": len(manifest), "automated_items": sum(any(t["handler"] != "manual" for t in ts)
               for ts in manifest.values()), "manual_only_items": sum(all(t["handler"] == "manual" for t in ts)
               for ts in manifest.values()), "pass_count": qa["pass_count"],
               "hold_count": len(manifest) - qa["pass_count"], "formal_adoption": "HOLD", "tasks": results}
    write_json(args.output / "execution.json", summary)
    print(json.dumps({k: v for k, v in summary.items() if k != "tasks"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
