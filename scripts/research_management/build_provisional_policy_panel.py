"""Build a provisional panel; unverified absence remains unknown."""
import csv
from datetime import date, timedelta
from pathlib import Path
from collections import defaultdict
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data/policy/staging/policy_intervals_unified_provisional.csv"
OUT = ROOT / "data/policy/staging/policy_daily_panel_provisional.csv"
def build():
    with SRC.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    prefectures = sorted({r["prefecture"] for r in rows})
    assert len(prefectures) == 47
    days = defaultdict(set)
    for r in rows:
        d = date.fromisoformat(r["start_date"])
        end = date.fromisoformat(r["end_date"])
        assert d <= end
        while d <= end:
            state = r["series"].split("_")[0]
            if d == end and r["end_semantics"] == "removal_decision_day_ambiguous":
                state += "_boundary_uncertain"
            days[(r["prefecture"], d)].add(state)
            d += timedelta(days=1)
    count = 0
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["prefecture", "date", "provisional_designation", "quality_status"])
        for p in prefectures:
            d = date(2020, 1, 1)
            while d <= date(2024, 12, 31):
                states = days.get((p, d), set())
                assert len(states) <= 1, (p, d, states)
                w.writerow([p, d.isoformat(), next(iter(states), "unknown"), "not_analysis_ready"])
                count += 1
                d += timedelta(days=1)
    assert count == 85869
    print(count)
if __name__ == "__main__":
    build()
