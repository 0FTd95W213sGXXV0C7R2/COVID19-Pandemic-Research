"""Validate a prospective panel and exercise R304 figure designs on synthetic data.

Run: python scripts/research_management/issue20_analysis_preflight.py --synthetic-output DIR
The executable has no project-data input. The validation functions perform no estimation.
"""
import argparse
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
import unittest


STATUSES = {"numeric", "unclassified_marker", "missing", "suppressed", "not_applicable"}


@dataclass(frozen=True)
class Observation:
    item: str
    period_start: date
    period_end: date
    frequency: str
    geography_level: str
    geography_code: str
    population: str
    measure: str
    unit: str
    version: str
    denominator_id: str | None
    source_sha256: str
    source_coordinate: str
    raw: str
    status: str


def validate_panel(rows):
    """Require explicit measure, version, date, and source identity per coordinate."""
    coordinates = set()
    by_series = defaultdict(list)
    for row in rows:
        if not all((row.item, row.frequency, row.geography_level, row.geography_code,
                    row.population, row.measure, row.unit, row.version, row.source_coordinate)):
            raise ValueError("incomplete coordinate or provenance")
        if len(row.source_sha256) != 64 or any(c not in "0123456789abcdef" for c in row.source_sha256):
            raise ValueError("invalid source SHA-256")
        if row.period_end < row.period_start or row.status not in STATUSES:
            raise ValueError("invalid period or value status")
        if row.status == "numeric":
            try:
                value = Decimal(row.raw)
            except InvalidOperation as exc:
                raise ValueError("invalid numeric observation") from exc
            if not value.is_finite():
                raise ValueError("nonfinite observation")
        elif row.raw == "0":
            raise ValueError("numeric zero must retain its numeric status")
        series = (row.item, row.frequency, row.geography_level, row.geography_code,
                  row.population, row.measure, row.unit, row.version, row.denominator_id)
        coordinate = (*series, row.period_start, row.period_end)
        if coordinate in coordinates:
            raise ValueError("duplicate observation")
        coordinates.add(coordinate)
        by_series[series].append(row)
    for observations in by_series.values():
        observations.sort(key=lambda row: row.period_start)
        for previous, current in zip(observations, observations[1:]):
            if current.period_start <= previous.period_end:
                raise ValueError("overlapping periods within one series")
    return by_series


def comparison_signature(row):
    return (row.item, row.frequency, row.geography_level, row.population,
            row.measure, row.unit, row.version, row.denominator_id)


def check_comparison(rows, *, regional):
    validate_panel(rows)
    if len({comparison_signature(row) for row in rows}) != 1:
        raise ValueError("incompatible population, measure, period grain, version or denominator")
    periods_by_area = defaultdict(set)
    for row in rows:
        periods_by_area[row.geography_code].add((row.period_start, row.period_end))
    if regional:
        periods = list(periods_by_area.values())
        if len(periods) < 2 or any(p != periods[0] for p in periods[1:]):
            raise ValueError("regional comparison requires the same periods")
    elif len(periods_by_area) != 1:
        raise ValueError("time series requires one geography")


def synthetic_panel():
    rows = []
    for area in ("SYN01", "SYN02"):
        for offset, value in enumerate(("4", "0", "…", "7")):
            day = date(2000, 1, 1) + timedelta(days=offset)
            rows.append(Observation("SYNTHETIC", day, day, "day", "synthetic_region", area,
                                    "synthetic participants", "synthetic count", "count", "demo-v1",
                                    None, "a" * 64, f"{area}:{offset}", value,
                                    "missing" if value == "…" else "numeric"))
    return rows


def render_synthetic_figures(output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output.mkdir(parents=True, exist_ok=True)
    rows = synthetic_panel()
    check_comparison(rows, regional=True)
    segment = [row for row in rows if row.geography_code == "SYN01"]
    check_comparison(segment, regional=False)
    figure, axis = plt.subplots(layout="constrained")
    axis.plot([row.period_start for row in segment],
              [float(row.raw) if row.status == "numeric" else float("nan") for row in segment],
              marker="o")
    axis.set(title="Synthetic series (gap = missing)", ylabel="Count")
    figure.autofmt_xdate()
    figure.savefig(output / "time-series.png")
    plt.close(figure)

    figure, axis = plt.subplots(layout="constrained")
    same_day = [row for row in rows if row.period_start == date(2000, 1, 4)]
    axis.bar([row.geography_code for row in same_day], [float(row.raw) for row in same_day])
    axis.set(title="Synthetic regional comparison", ylabel="Count")
    figure.savefig(output / "regional-comparison.png")
    plt.close(figure)

    figure, axis = plt.subplots(layout="constrained")
    axis.errorbar([0.3], [0], xerr=[[0.5], [0.5]], fmt="o")
    axis.axvline(0, color="gray")
    axis.set(title="Synthetic estimate display", xlabel="Example contrast with interval",
             yticks=[0], yticklabels=["Demo only"])
    figure.savefig(output / "estimate-display.png")
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(8, 2), layout="constrained")
    axis.axis("off")
    axis.table(cellText=[["Illustrative", "Illustrative", "Unassessed", "Unassessed"]],
               colLabels=["Benefits", "Harms", "Distribution", "Uncertainty"], loc="center")
    axis.set_title("Synthetic ethical evidence matrix")
    figure.savefig(output / "ethics-matrix.png")
    plt.close(figure)


class SyntheticTests(unittest.TestCase):
    def setUp(self):
        self.rows = synthetic_panel()

    def test_compatible_coordinates(self):
        check_comparison(self.rows, regional=True)
        self.assertEqual(len(validate_panel(self.rows)), 2)

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_panel(self.rows + self.rows[:1])

    def test_incompatible_vintage(self):
        with self.assertRaisesRegex(ValueError, "incompatible"):
            check_comparison([replace(self.rows[0], version="demo-v2"), *self.rows[1:]], regional=True)

    def test_incompatible_denominator(self):
        with self.assertRaisesRegex(ValueError, "incompatible"):
            check_comparison([replace(self.rows[0], denominator_id="other"), *self.rows[1:]], regional=True)

    def test_misaligned_geographies(self):
        with self.assertRaisesRegex(ValueError, "same periods"):
            check_comparison(self.rows[:-1], regional=True)

    def test_zero_and_missing_are_distinct(self):
        self.assertEqual(self.rows[1].raw, "0")
        self.assertEqual(self.rows[2].status, "missing")
        with self.assertRaisesRegex(ValueError, "zero"):
            validate_panel([replace(self.rows[1], status="missing")])

    def test_invalid_provenance(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            validate_panel([replace(self.rows[0], source_sha256="unknown")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic-output", type=Path, required=True)
    args = parser.parse_args()
    tests = unittest.defaultTestLoader.loadTestsFromTestCase(SyntheticTests)
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    if not result.wasSuccessful():
        raise SystemExit(1)
    render_synthetic_figures(args.synthetic_output)
