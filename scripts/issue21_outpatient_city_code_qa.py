#!/usr/bin/env python3
"""Couple reprint geography to exact names in year-end e-Stat code snapshots."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

AUDIT = Path("data/audits")
RAW = Path("data/raw/research/issue21-r2")
CANDIDATE = sorted(Path("data/provisional").glob("R29[89]_A02_1_G4_CITY_REPRINT_*.jsonl"))
OUTPUT = AUDIT / "ISSUE21_R2_A02_1_CITY_CODE_QA.json"


def run():
    occurrences = defaultdict(list)
    for candidate in CANDIDATE:
        for line_no, line in enumerate(candidate.read_text().splitlines(), 1):
            row = json.loads(line)
            assert row["measure"] == "外来患者延数" and row["geography_reprint_non_additive"]
            occurrences[row["year"], row["area"]].append([str(candidate), line_no])
    result = []
    for year in range(2017, 2021):
        path = RAW / f"cities-{year}-12-31.csv"
        with path.open(newline="") as f:
            official = defaultdict(list)
            for line, row in enumerate(csv.reader(f, strict=True), 1):
                if line == 1:
                    assert row[:2] == ["標準地域コード", "都道府県"]
                    continue
                code, prefecture, parent, city, date = row
                if not code.isdigit() or len(code) != 5:
                    raise ValueError(f"Invalid standard code {code}")
                name = city or parent
                official[name].append(dict(code=code, prefecture=prefecture, original_name=name,
                                           recorded_change_date=date, official_csv_row=line))
        for (candidate_year, source_name), coordinates in sorted(occurrences.items()):
            if candidate_year != year:
                continue
            # 東京都の区部 is a grouped publication region. The e-Stat list is used to
            # check an exact aggregate label rather than borrowing a ward code.
            matching = official.get(source_name, [])
            if source_name == "東京都の区部":
                matching = [entry for entry in official.get("特別区部", []) if entry["prefecture"] == "東京都"]
            status = "MATCH" if len(matching) == 1 else ("AMBIGUOUS" if matching else "MISSING")
            result.append(dict(year=year, source_name=source_name, status=status, proposed=matching,
                               publisher_reference_date=f"{year}-12-31", official_path=str(path),
                               candidate_coordinates=coordinates))
    by_status = Counter(r["status"] for r in result)
    record_count = sum(len(row["candidate_coordinates"]) for row in result)
    assert len(result) == len(occurrences) and record_count == 1216
    data = dict(recorded_at_jst=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
                command="python scripts/issue21_outpatient_city_code_qa.py", year_name_pairs=len(result),
                candidate_cells=record_count, statuses=by_status, rows=result,
                source_hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(RAW.glob("cities-*.csv"))},
                limitations=["年末現在のコード。年間の期間中の境界同一性や全国全町村の収録を保証しない。",
                             "地理と病院区分の再掲を非加算。患者延数と実人数は別。"])
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(by_status, [r["source_name"] for r in result if r["status"] != "MATCH"])


if __name__ == "__main__":
    run()
