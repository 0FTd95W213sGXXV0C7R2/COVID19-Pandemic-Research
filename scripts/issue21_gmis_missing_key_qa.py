#!/usr/bin/env python3
"""Validate the R330 repair and materialize snapshot-local missing-code keys."""
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from audit_r327_gmis_direct import METRICS, col, header, reader

AUDIT = Path("data/audits")
FIXTURE = AUDIT / "DOT_GMIS_MISSING_FACILITY_CODE_ACCEPTANCE_20261212.json"
OUTPUT = AUDIT / "ISSUE21_R2_GMIS_MISSING_KEYS.json"
CANDIDATE = Path("data/metadata/mhlw/gmis_bed_candidate_cells_r330.csv")
PREVIOUS = Path("data/metadata/mhlw/gmis_bed_candidate_cells.csv")


def digest(path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


def read_candidate(path):
    with path.open(newline="") as stream:
        rows = {}
        for row in csv.DictReader(stream, strict=True):
            key = row["source_path"], int(row["source_row"]), row["indicator"]
            if key in rows:
                raise ValueError(f"Duplicate candidate {key}")
            rows[key] = row
        return rows


def run():
    fixture = json.loads(FIXTURE.read_text())
    previous, current = map(read_candidate, (PREVIOUS, CANDIDATE))
    changed = [key for key, row in previous.items()
               if key in current and any(current[key][field] != val for field, val in row.items())]
    missing = previous.keys() - current.keys()
    added = current.keys() - previous.keys()
    assert not missing and len(added) == 150
    differences = Counter(field for key in changed for field, val in previous[key].items()
                          if current[key][field] != val)
    assert not (set(differences) - {"observation_date", "raw_value", "prefecture", "facility_code", "report_status"}), differences
    assert all(current[key][field].strip() == val.strip()
               for key in changed for field, val in previous[key].items()), differences
    expected = set()
    local_keys = set()
    validated = []
    source_cache = {}
    for item in fixture["rows"]:
        source = item["source_path"]
        if source not in source_cache:
            path = Path(source)
            raw_rows, encoding = reader(path)
            _, headings = header(raw_rows)
            assert hashlib.sha1(f"blob {path.stat().st_size}\0".encode() + path.read_bytes()).hexdigest() == item["source_git_blob"]
            source_cache[source] = raw_rows, headings, encoding, digest(path)
        raw_rows, headings, encoding, sha = source_cache[source]
        idx = item["source_row"]
        original = raw_rows[idx - 1]
        facility_column = next(i for i, label in enumerate(headings) if "医療機関名" in label or "施設名" in label)
        facility_name = original[facility_column].strip()
        local = ["MHLW_GMIS_SNAPSHOT_LOCAL", item["snapshot"], item["prefecture_code"],
                 item["medical_area_code"], facility_name]
        assert tuple(local) not in local_keys
        local_keys.add(tuple(local))
        assert facility_name == item["facility_name"]
        official_code = original[col(headings, "医療機関コード")].strip()
        status = original[col(headings, "報告状況")].strip()
        metrics = {}
        for metric, options in METRICS:
            key = source, idx, metric
            expected.add(key)
            row = current[key]
            val = original[col(headings, options)]
            assert row["raw_value"] == val and val.strip() == item[metric]
            assert row["observation_date"] == original[col(headings, "実績日")]
            assert row["report_status"].strip() == status == item["report_status"]
            assert not official_code and not row["facility_code"].strip()
            expected_value = str(int(val)) if status == "報告済み" and val.strip().isdigit() else ""
            assert row["value"] == expected_value
            metrics[metric] = {"original_label": headings[col(headings, options)], "raw": val,
                               "eligible_value": expected_value, "unit": row["unit"]}
        validated.append(dict(local_key=local, source_path=source, source_url=item["source_url"],
                              logical_csv_row=idx, encoding=encoding, saved_source_sha256=sha,
                              official_facility_code=official_code, report_status=status,
                              observation_date_literal=item["observation_date_literal"], values=metrics))
    assert added == expected
    # No date-to-date identity is encoded in this projection.
    report = dict(recorded_at_jst=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
                  command="python scripts/issue21_gmis_missing_key_qa.py",
                  expected=150, verified=150, missing_coordinates=0, extra_coordinates=0, duplicates=0,
                  preserved_baseline_cells=len(previous), baseline_whitespace_only_differences=dict(differences),
                  fixture=str(FIXTURE), candidate_path=str(CANDIDATE), candidate_sha256=digest(CANDIDATE),
                  source_rows=validated, research_gate="HOLD",
                  limitations=["原本保存時のGit blobと保存バイトSHAを確認。今回のHTTP再取得は別記録。",
                               "このキーは公表時点内限定。施設縦断キー・全国全施設全期間に使用しない。"])
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(len(previous), len(current), len(validated), differences)


if __name__ == "__main__":
    run()
