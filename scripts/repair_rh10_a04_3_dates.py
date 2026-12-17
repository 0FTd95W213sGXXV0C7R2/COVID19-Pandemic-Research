"""Rebuild A04-3 gzip to a new path from the audited 14-row date repair."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from itertools import zip_longest
from pathlib import Path

FIELDS = ("period_start", "period_end", "time_grain", "calendar_basis")
OLD = ("", "", "other", "other")
NEW = ("2022-01-05", "2022-01-05", "snapshot", "calendar")
EXPECTED_ROWS = 116164
EXPECTED_SOURCE = "7f8f2434964bb5f61375db2c6e02a9247e32c0aa1ceaf5485bcd6c606ce62520"


def sha(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()


def corrected(row, patch):
    if (row["item_id"] != "A04-3" or row["analysis_permission"] != "NOT_AUTHORIZED"
            or row["series_id"] != patch["series_id"]
            or row["region_code"] != patch["facility_code"]
            or row["category_code"] != patch["category_code"]
            or row["value"] != patch["value"]
            or json.loads(row["notes"])["観測期間"] != "44566"
            or tuple(row[k] for k in FIELDS) != OLD
            or tuple(patch[k] for k in FIELDS) != NEW):
        raise ValueError("Audited row does not match its pinned fingerprint")
    return dict(row, **dict(zip(FIELDS, NEW)))


def rebuild(source, audit, output):
    with source.open("rb") as f:
        old_hash = sha(f)
    if old_hash != EXPECTED_SOURCE:
        raise ValueError("The input gzip does not match the independently audited SHA-256")
    exception = json.loads(audit.read_text(encoding="utf-8"))["exception"]
    patches = {p["input_record"]: p for p in exception["rows"]}
    if (exception["pinned_target_gzip_sha256"] != EXPECTED_SOURCE
            or len(patches) != len(exception["rows"]) or len(patches) != 14):
        raise ValueError("Unexpected audit scope")
    checks = set()
    with output.open("xb") as raw:
        try:
            with gzip.open(source, "rt", newline="", encoding="utf-8-sig") as f:
                src = csv.DictReader(f, strict=True)
                if len(set(src.fieldnames or [])) != 27:
                    raise ValueError("Invalid RH10 header")
                with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
                    with io.TextIOWrapper(gz, encoding="utf-8", newline="") as z:
                        writer = csv.DictWriter(z, src.fieldnames)
                        writer.writeheader()
                        changes = 0
                        for i, row in enumerate(src, 1):
                            if None in row or None in row.values():
                                raise ValueError("Invalid RH10 row width")
                            if i in patches:
                                row = corrected(row, patches[i])
                                changes += 1
                            key = tuple(row[k] for k in ("series_id", "period_start", "period_end",
                                "region_code", "age_group", "sex", "population_group", "category_code"))
                            if key in checks:
                                raise ValueError("Duplicate normalized coordinate")
                            checks.add(key)
                            writer.writerow(row)
                        if len(checks) != EXPECTED_ROWS or changes != len(patches):
                            raise ValueError("Unexpected row or changed-row count")
            raw.flush()
            delta = 0
            with gzip.open(source, "rt", encoding="utf-8-sig", newline="") as f, \
                    gzip.open(output, "rt", encoding="utf-8-sig", newline="") as z:
                for i, (before, after) in enumerate(zip_longest(csv.DictReader(f), csv.DictReader(z)), 1):
                    if before is None or after is None:
                        raise ValueError("Readback row count changed")
                    if after != (corrected(before, patches[i]) if i in patches else before):
                        raise ValueError("Unexpected readback row change")
                    delta += before != after
            if delta != len(patches):
                raise ValueError("Unexpected readback changed-row count")
        except BaseException:
            raw.close()
            output.unlink(missing_ok=True)
            raise
    with output.open("rb") as f, gzip.open(output, "rb") as z:
        return {"rows": len(checks), "changed": changes, "readback_changed": delta,
                "stored_sha256": sha(f), "csv_sha256": sha(z), "bytes": output.stat().st_size,
                "gzip_input_sha256": old_hash, "duplicates": 0, "unchanged_rows": len(checks)-changes}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "audit", "output"):
        cli.add_argument(name, type=Path)
    print(json.dumps(rebuild(**vars(cli.parse_args())), sort_keys=True))
