#!/usr/bin/env python3
"""R327: compare saved official G-MIS snapshots to the full candidate CSV.

No download or regeneration is permitted. Audit is FAIL CLOSED.
"""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/metadata/mhlw/gmis_all_snapshots_manifest.json"
CANDIDATE = ROOT / "data/metadata/mhlw/gmis_bed_candidate_cells.csv"
OUT = ROOT / "data/audits/R327_GMIS_ALL_43_DIRECT_COMPARISON.json"
OLD = [
    ROOT / "data/audits/R325_GMIS_DIRECT_KEY_COMPARISON.json",
    ROOT / "data/audits/R326_GMIS_2022_SECOND_HALF_DIRECT.json",
]
FIELDS = ["snapshot", "prefecture", "facility_code", "report_status",
          "observation_date", "indicator", "raw_value", "source_path", "source_row", "status"]
METRICS = (("secured", "確保病床数"),
           ("immediate", ("即応病床数", "即応病床")),
           ("inpatient", ("入院中患者数", "入院中")))


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha(path):
    h = hashlib.sha1()
    data = path.read_bytes()
    h.update(f"blob {len(data)}\0".encode())
    h.update(data)
    return h.hexdigest()


def reader(path):
    for encoding in ("utf-8-sig", "cp932", "shift_jis"):
        try:
            with path.open("r", newline="", encoding=encoding) as f:
                rows = list(csv.reader(f, strict=True))
            return rows, encoding
        except (UnicodeDecodeError, csv.Error):
            continue
    raise ValueError(f"Cannot decode CSV {path}")


def header(rows):
    for i, cells in enumerate(rows[:100]):
        h = [x.strip() for x in cells]
        if {"医療機関コード", "実績日", "確保病床数", "都道府県"}.issubset(h):
            return i, h
    raise ValueError("Official CSV header not found")


def col(h, options):
    if isinstance(options, str):
        options = (options,)
    return h.index(next(x for x in options if x in h))


def canonical(fields):
    return tuple(str(v).strip() for v in fields)


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = sorted((i for i in manifest["results"] if i["status"] == "downloaded"),
                   key=lambda i: i["snapshot_date"])
    errors = []
    dates = [i["snapshot_date"] for i in items]
    if len(items) != 43 or len(set(dates)) != 43:
        errors.append("Expected 43 distinct downloaded snapshot dates")
    if not CANDIDATE.exists():
        raise FileNotFoundError(CANDIDATE)
    # Input is ~52.9 MB. DictReader handles embedded newlines as logical records.
    actual = defaultdict(Counter)
    candidate_count = Counter()
    candidate_status = Counter()
    candidate_bad = []
    with CANDIDATE.open("r", newline="", encoding="utf-8-sig") as f:
        dr = csv.DictReader(f, restkey="__extra__", restval=None, strict=True)
        if not set(FIELDS).issubset(dr.fieldnames or []):
            errors.append("Candidate header missing required fields")
        else:
            for r in dr:
                d = r["snapshot"]
                if r.get("__extra__") is not None or any(r.get(k) is None for k in FIELDS):
                    candidate_bad.append({"line": dr.line_num, "reason": "field_count"})
                    continue
                key = canonical(r[k] for k in (
                    "prefecture", "facility_code", "report_status",
                    "observation_date", "indicator", "raw_value"))
                actual[d][key] += 1
                candidate_count[d] += 1
                candidate_status[r["status"]] += 1
                if len(candidate_bad) < 30 and (
                    r["indicator"] not in ("secured", "immediate", "inpatient")
                    or r["source_path"] not in
                    {i["local_path"] for i in items if i["snapshot_date"] == d}
                ):
                    candidate_bad.append({"line": dr.line_num, "reason": "indicator_or_path", "date": d})
    results = []
    old_records = {}
    old_versions = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in OLD if p.exists()}
    for name, audit in old_versions.items():
        for e in audit.get("results", []):
            old_records[e["date"]] = {"audit": name, **e}
    for item in items:
        date = item["snapshot_date"]
        path = ROOT / item["local_path"]
        if not path.is_file():
            results.append({"date": date, "status": "MISSING_ORIGINAL", "source_path": item["local_path"]})
            errors.append(f"{date}: missing original")
            continue
        rows, encoding = reader(path)
        hi, h = header(rows)
        pi, ci, si, di = [col(h, x) for x in ("都道府県", "医療機関コード", "報告状況", "実績日")]
        metric_indices = [(metric, col(h, source)) for metric, source in METRICS]
        expected = Counter()
        logical_rows = 0
        unreported = 0
        for row in rows[hi + 1:]:
            if not any(x.strip() for x in row):
                continue
            row += [""] * max(0, len(h) - len(row))
            # Skip captions, footnotes and other nonfacility lines.
            if not re.fullmatch(r"\d+", row[0].strip()) or not row[ci].strip():
                continue
            logical_rows += 1
            unreported += row[si].strip() != "報告済み"
            for metric, ix in metric_indices:
                key = canonical((row[pi], row[ci], row[si], row[di], metric, row[ix]))
                expected[key] += 1
        missing = expected - actual.get(date, Counter())
        extra = actual.get(date, Counter()) - expected
        source_blob = git_blob_sha(path)
        earlier = old_records.get(date)
        reused = bool(earlier and earlier.get("source_blob") == source_blob
                      and earlier.get("missing") == 0 and earlier.get("extra") == 0
                      and earlier.get("rows") == logical_rows
                      and not missing and not extra)
        # R325 predates source blob recording: do not certify its reuse automatically.
        record = {
            "date": date, "source_path": item["local_path"],
            "source_url": item.get("source_url"), "source_blob": source_blob,
            "source_sha256": digest(path), "encoding": encoding,
            "facility_rows": logical_rows, "unreported": unreported,
            "source_cells": sum(expected.values()),
            "candidate_cells": sum(actual.get(date, Counter()).values()),
            "missing": sum(missing.values()), "extra": sum(extra.values()),
            "duplicate_source_cells": sum(x - 1 for x in expected.values() if x > 1),
            "duplicate_candidate_cells": sum(x - 1 for x in actual.get(date, Counter()).values() if x > 1),
            "missing_examples": [{"key": list(k), "count": v} for k, v in missing.most_common(10)],
            "extra_examples": [{"key": list(k), "count": v} for k, v in extra.most_common(10)],
            "prior_evidence_reused": earlier["audit"] if reused else None,
            "status": "MATCH" if not missing and not extra and logical_rows > 0 else "MISMATCH",
        }
        if record["status"] != "MATCH":
            errors.append(f"{date}: missing={record['missing']} extra={record['extra']}")
        results.append(record)
        print(f"{date}: {record['status']} rows={logical_rows} missing={record['missing']} extra={record['extra']}", flush=True)
    unexpected_dates = sorted(set(actual) - set(dates))
    if unexpected_dates:
        errors.append(f"Unexpected candidate dates: {unexpected_dates}")
    if candidate_bad:
        errors.append(f"Malformed candidate records: {len(candidate_bad)}")
    total_source_rows = sum(r.get("facility_rows", 0) for r in results)
    total_source_cells = sum(r.get("source_cells", 0) for r in results)
    total_candidate_cells = sum(candidate_count.values())
    if total_source_cells != total_candidate_cells:
        errors.append(f"Total cell count mismatch: {total_source_cells} versus {total_candidate_cells}")
    status = "PASS" if not errors and len(results) == 43 else "HOLD"
    result = {
        "recorded_at_jst": datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
        "audit": "R327", "item_ids": ["A04-1", "A04-3"],
        "status": status,
        "scope": "43 stored G-MIS official snapshots versus complete candidate CSV, three bed indicators",
        "candidate_path": str(CANDIDATE.relative_to(ROOT)),
        "candidate_git_blob_sha": git_blob_sha(CANDIDATE),
        "candidate_sha256": digest(CANDIDATE),
        "official_manifest": str(MANIFEST.relative_to(ROOT)),
        "official_manifest_sha256": digest(MANIFEST),
        "method": "Independent quote-aware logical CSV reader, header crosswalk, multiset comparison of prefecture, facility code, report status, raw observation date, metric and raw value; all three indicators. Original CSVs not re-downloaded.",
        "totals": {
            "snapshots": len(results), "matched_snapshots": sum(r.get("status") == "MATCH" for r in results),
            "facility_rows": total_source_rows, "source_cells": total_source_cells,
            "candidate_cells": total_candidate_cells,
            "candidate_status_counts": dict(candidate_status),
            "unreported_rows": sum(r.get("unreported", 0) for r in results),
            "missing_cells": sum(r.get("missing", 0) for r in results),
            "extra_cells": sum(r.get("extra", 0) for r in results),
            "prior_same_version_evidence_reused": sum(bool(r.get("prior_evidence_reused")) for r in results),
        },
        "candidate_malformed_examples": candidate_bad[:30],
        "unexpected_candidate_dates": unexpected_dates, "errors": errors,
        "results": results,
        "limitations": [
            "Candidate cell value and coordinate identity is not evidence that unreported legacy values represent current beds.",
            "The G-MIS 43-point publication scope does not alone certify A04 research scope or formal item QA.",
            "The 2021/2022 R325 record lacks source blob evidence, so no unverified version reuse is claimed.",
            "Official public source re-download and semantic/definition audit are not performed.",
        ],
        "item_qa_updated": False, "research_adoption_updated": False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, **result["totals"], "errors": errors}, ensure_ascii=False), flush=True)
    if status != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
