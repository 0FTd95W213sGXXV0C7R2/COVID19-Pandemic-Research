"""Link archived originals to missing condition evidence without certifying research scope."""
import csv
import io
import json
import subprocess
from datetime import datetime
from urllib.parse import urlsplit

from source_first_pipeline import ROOT, dump, now, sha

MATRIX = "data/audits/source_first/r366_condition_matrix.json"
CHECKPOINT = "data/audits/CODEX_ISSUE20_PHASE1_3_CHECKPOINT.json"
PRIOR_INCOME = "data/processed/C05_4_INCOME_2017_2024_R172.csv"


def load(path):
    return json.loads((ROOT / path).read_bytes())


def git_read(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def main():
    matrix = load(MATRIX)
    missing = {(item["id"], c["id"]) for item in matrix["items"] for c in item["conditions"]
               if not c["references"]}
    revision = matrix["snapshot"]
    receipts = json.loads(git_read(revision, CHECKPOINT))
    records = []
    for receipt in receipts["official_responses"]:
        archive = receipt.get("archive") or {}
        raw = archive.get("path")
        if not raw or not raw.startswith("data/raw/"):
            continue
        targets = [(item, c) for item in receipt["ids"] for c in (4, 5, 6)
                   if (item, c) in missing]
        if not targets:
            continue
        if sha(git_read(revision, raw)) != receipt["sha256"] or archive["sha256"] != receipt["sha256"]:
            raise ValueError(f"historical original mismatch: {raw}")
        link = urlsplit(receipt["url"])
        timestamp = datetime.fromisoformat(receipt["retrieved_at_jst"])
        signals = {4: link.scheme == "https" and bool(link.hostname),
                   5: timestamp.utcoffset() is not None, 6: True}
        for item, condition in targets:
            if signals[condition]:
                records.append({
                    "item": item, "condition": condition, "decision": "BOUNDED_SUPPORT_ONLY",
                    "original": raw, "expected_sha256": receipt["sha256"], "revision": revision,
                    "url": receipt["url"], "acquired_at_jst": receipt["retrieved_at_jst"],
                    "receipt": CHECKPOINT,
                })
    audit_path = "data/audits/source_first/r377_income_components.json"
    candidate = json.loads(git_read(revision, audit_path))
    scope = candidate["bounded_scope"]
    prior = {r["income_year"]: r for r in csv.DictReader(
        io.StringIO(git_read(revision, PRIOR_INCOME).decode("utf-8-sig")))
        if r["indicator_code"] == "001"}
    if sha(git_read(revision, candidate["raw_path"])) != candidate["source_sha256"]:
        raise ValueError("new original mismatch")
    compared = [{"income_year": year, "table_3": cell["raw"], "table_1": prior[year]["raw_value"],
                 "table_3_coordinate": [cell["row"], cell["column"]],
                 "table_1_coordinate": [int(prior[year]["source_row"]), int(prior[year]["source_column"])]}
                for year, cell in scope["reference_year_cells"].items()]
    dump(ROOT / "data/audits/source_first/r377_bounded_evidence.json", {
        "recorded_at_jst": now(), "revision": revision, "missing_historical_conditions": len(missing),
        "bounded_new_links": records, "remaining_without_historical_or_bounded_links": len(missing) -
        len({(r["item"], r["condition"]) for r in records}),
        "cross_table_check": {"prior": PRIOR_INCOME, "candidate": audit_path, "rows": compared,
                              "literal_matches": sum(r["table_3"] == r["table_1"] for r in compared)},
        "new_qa_passes": 0, "analysis": "NOT_RUN",
    })


if __name__ == "__main__":
    main()
