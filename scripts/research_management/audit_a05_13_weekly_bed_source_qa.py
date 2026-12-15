#!/usr/bin/env python3
"""A05-13 risk-A original-bed-cell QA; independent XLSX XML readers, no network access.

Never conflate planned final-phase beds with current immediate-response beds.
Does not join dates, extrapolate missingness, or perform statistical analysis.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.dom import minidom
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
NAMESPACE = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS = "{" + NAMESPACE + "}"
MANIFEST = ROOT / "data/metadata/mhlw/weekly_inpatient_survey_manifest.json"
CROSSWALK = ROOT / "data/audits/mhlw/weekly_inpatient_survey_variable_crosswalk_candidates.json"
BASELINE = ROOT / "data/audits/CODEX_A05_13_OPENPYXL_ALL_282_CELL_QA_20261215.json"
OUTPUT = ROOT / "data/audits/A05_13_171_WEEKLY_BED_ORIGINAL_XML_QA_20261215.json"

SPECS = {
    "6745ac0f25": {7: "all_secured", 12: "severe_secured"},
    "5ff08f9bbd": {7: "all_secured", 12: "severe_secured"},
    "f3472b74b1": {7: "all_secured", 12: "severe_secured"},
    "9bf2552d51": {7: "all_secured", 12: "severe_secured"},
    "72624e14af": {8: "all_immediate", 9: "all_secured",
                   15: "severe_immediate", 16: "severe_secured"},
    "534cb4f6b8": {7: "all_immediate", 8: "all_secured",
                   16: "severe_immediate", 17: "severe_secured"},
    "ac15de1f12": {7: "all_immediate", 8: "all_secured",
                   16: "severe_immediate", 17: "severe_secured"},
    "910a6b6ca1": {6: "all_immediate", 7: "all_secured",
                   13: "severe_immediate", 14: "severe_secured"},
    "5cf78895c1": {6: "all_immediate", 7: "all_secured",
                   12: "moderate_II_immediate", 13: "moderate_II_secured",
                   18: "severe_immediate", 19: "severe_secured"},
}
PREFECTURES = """北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県
埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県
岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県
鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県
佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県""".split()
assert len(PREFECTURES) == 47


def letter(column: int) -> str:
    result = ""
    while column:
        column, remainder = divmod(column - 1, 26)
        result = chr(65 + remainder) + result
    return result


def shared_strings(z: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in z.namelist():
        return []
    root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    result = []
    for si in root.findall(NS + "si"):
        parts = []
        for child in si:
            if child.tag == NS + "t":
                parts.append(child.text or "")
            elif child.tag == NS + "r":
                t = child.find(NS + "t")
                if t is not None:
                    parts.append(t.text or "")
        result.append("".join(parts))
    return result


def from_et(xml: bytes, strings: list[str]) -> dict[str, object]:
    root = ET.fromstring(xml)
    values = {}
    for cell in root.findall(".//" + NS + "sheetData/" + NS + "row/" + NS + "c"):
        loc = cell.attrib["r"]
        typ = cell.attrib.get("t", "n")
        node = cell.find(NS + "v")
        raw = node.text if node is not None else None
        if typ == "s":
            values[loc] = strings[int(raw)] if raw is not None else None
        elif typ == "inlineStr":
            inline = cell.find(NS + "is")
            values[loc] = "".join(x.text or "" for x in inline.iter(NS + "t")) if inline is not None else None
        elif typ in ("str", "e"):
            values[loc] = raw
        elif typ in ("n", "") and raw is not None:
            values[loc] = Decimal(raw)
        elif typ == "b" and raw is not None:
            values[loc] = bool(int(raw))
        else:
            values[loc] = None
    return values


def from_dom(xml: bytes, strings: list[str], needed: set[str]) -> dict[str, object]:
    document = minidom.parseString(xml)
    result = {}
    for cell in document.getElementsByTagNameNS(NAMESPACE, "c"):
        loc = cell.getAttribute("r")
        if loc not in needed:
            continue
        typ = cell.getAttribute("t") or "n"
        vs = cell.getElementsByTagNameNS(NAMESPACE, "v")
        raw = "".join(n.data for n in vs[0].childNodes if n.nodeType == n.TEXT_NODE) if vs else None
        if typ == "s":
            value = strings[int(raw)] if raw is not None else None
        elif typ == "inlineStr":
            parts = cell.getElementsByTagNameNS(NAMESPACE, "t")
            value = "".join("".join(n.data for n in part.childNodes if n.nodeType == n.TEXT_NODE) for part in parts)
        elif typ in ("str", "e"):
            value = raw
        elif typ in ("n", "") and raw is not None:
            value = Decimal(raw)
        elif typ == "b" and raw is not None:
            value = bool(int(raw))
        else:
            value = None
        result[loc] = value
    document.unlink()
    return result


def numeric(value: object) -> Decimal | None:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, str):
        try:
            compact = value.replace(",", "")
            if re.fullmatch(r"-?\d+(?:\.\d+)?", compact):
                return Decimal(compact)
        except InvalidOperation:
            pass
    return None


def classify(value: object) -> str:
    if value is None or value == "":
        return "blank"
    if value == "－":
        return "dash"
    if numeric(value) is not None:
        return "numeric"
    return "other"


def normalize_pref(value: object) -> str:
    text = re.sub(r"\s+", "", str(value or ""))
    return re.sub(r"^\d{1,2}", "", text)


def run() -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    crosswalk = json.loads(CROSSWALK.read_text(encoding="utf-8"))
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    by_date = {s["snapshot_date"]: s for s in crosswalk["snapshots"]}
    profiles = defaultdict(list)
    for candidate in crosswalk["candidate_variables"]:
        for p in candidate.get("date_profiles", []):
            profiles[(p["date"], p["column"])].append(p)
    failures = []
    anomalies = []
    per_schema = defaultdict(Counter)
    sources = []
    full_comparisons = 0
    last_282_matches = 0
    frames = []
    items = manifest["results"]
    if len(items) != 171 or len(by_date) != 171:
        failures.append("Expected 171 distinct weekly workbooks")
    for source in items:
        date = source["snapshot_date"]
        meta = by_date.get(date)
        if not meta or meta["schema_id"] not in SPECS:
            failures.append("Missing schema or date: " + date)
            continue
        schema = meta["schema_id"]
        path = ROOT / source["local_path"]
        if not path.is_file():
            failures.append("Missing saved original: " + str(path))
            continue
        raw_bytes = path.read_bytes()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        if sha != source["sha256"] or sha != meta["actual_sha256"] or not meta["sha256_match"]:
            failures.append("Source SHA-256 mismatch: " + date)
            continue
        if len(raw_bytes) != source["bytes"]:
            failures.append("Original byte length mismatch: " + date)
        first = int(meta["first_prefecture_row"])
        if int(meta["prefecture_rows_detected"]) != 47:
            failures.append("Wrong number of regions: " + date)
        prefecture_col = 3 if date < "2021-12-22" else 1
        needed = {letter(prefecture_col) + str(r) for r in range(first, first + 47)}
        for column in SPECS[schema]:
            needed.update(letter(column) + str(r) for r in range(first, first + 47))
        with zipfile.ZipFile(path) as z:
            badzip = z.testzip()
            if badzip:
                failures.append("ZIP CRC error: " + date + ":" + badzip)
                continue
            strings = shared_strings(z)
            xml = z.read("xl/worksheets/sheet1.xml")
            values = from_et(xml, strings)
            other_values = from_dom(xml, strings, needed)
        if set(other_values) != needed:
            failures.append("Missing direct XML coordinates: " + date + "; " + str(len(needed - set(other_values))))
        for ix, name in enumerate(PREFECTURES):
            cell = letter(prefecture_col) + str(first + ix)
            if normalize_pref(values.get(cell)) != name:
                failures.append("Region key mismatch: " + date + ":" + cell)
        for column, metric in SPECS[schema].items():
            key = (date, column)
            if len(profiles[key]) != 1:
                failures.append("Ambiguous historic column profile: " + str(key))
                continue
            historic = profiles[key][0]
            counts = Counter()
            observed = []
            for row in range(first, first + 47):
                cell = letter(column) + str(row)
                v1 = values.get(cell)
                v2 = other_values.get(cell)
                full_comparisons += 1
                if v1 != v2:
                    failures.append("Independent reader mismatch: " + date + ":" + cell)
                category = classify(v1)
                counts[category] += 1
                if category == "numeric":
                    observed.append(numeric(v1))
                if category == "other":
                    anomalies.append({"date": date, "cell": cell, "prefecture": PREFECTURES[row-first],
                                     "metric": metric, "source_literal": str(v1)})
                if date == "2024-03-27":
                    expected = baseline["cells"].get(cell, "__NO_REFERENCE__")
                    if expected == "__NO_REFERENCE__":
                        failures.append("Missing existing 2024 source-cell reference: " + cell)
                    elif (numeric(v1) == Decimal(str(expected)) if isinstance(expected, (int, float)) else v1 == expected):
                        last_282_matches += 1
                    else:
                        failures.append("2024 independently recorded source cell mismatch: " + cell)
            for typ, field in [("numeric", "numeric_count"), ("dash", "dash_count"), ("blank", "blank_count")]:
                if counts[typ] != historic[field]:
                    failures.append("Historic extracted count differs: " + date + "/" + metric + "/" + typ)
            if observed:
                for func, field in [(min, "numeric_min"), (max, "numeric_max")]:
                    if historic[field] is not None and func(observed) != Decimal(str(historic[field])):
                        failures.append("Historic extracted extrema differ: " + date + "/" + metric + "/" + field)
            per_schema[schema][metric + ":numeric"] += counts["numeric"]
            per_schema[schema][metric + ":dash"] += counts["dash"]
            per_schema[schema][metric + ":other"] += counts["other"]
            frames.append({"date": date, "schema_id": schema, "column": letter(column),
                           "metric": metric, "numeric": counts["numeric"], "dash": counts["dash"],
                           "other": counts["other"], "blank": counts["blank"]})
        sources.append({"date": date, "sha256": sha, "bytes": len(raw_bytes), "original_path": source["local_path"],
                        "schema_id": schema})
    rng = random.Random(20261215)
    sample_indices = sorted(rng.sample(range(full_comparisons), min(299, full_comparisons)))
    n = full_comparisons
    d = math.ceil(0.01 * n)
    miss_probability = 1.0
    for i in range(len(sample_indices)):
        miss_probability *= (n - d - i) / (n - i)
    total_counts = Counter()
    for data in per_schema.values():
        total_counts.update(data)
    total_numeric = sum(v for k, v in total_counts.items() if k.endswith(":numeric"))
    total_dash = sum(v for k, v in total_counts.items() if k.endswith(":dash"))
    total_other = sum(v for k, v in total_counts.items() if k.endswith(":other"))
    if full_comparisons != 32430 or last_282_matches != 282:
        failures.append("Full bed frame size / existing independently recorded cells mismatch")
    return {
        "item": "A05-13", "reviewed_at_jst": datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
        "rule": "management/QA_STANDARD_20261214.md sections 2, 6, 8",
        "scope": "171 dated source versions, 47 prefectures, original secured/immediate COVID bed cells only",
        "originals_sha256_verified": len(sources), "source_binary_reacquired": False,
        "two_independent_xml_reader_cell_comparisons": full_comparisons,
        "historic_openpyxl_profile_count_and_extrema_crosschecked": len(frames),
        "prior_2024_03_27_independent_cell_exact_matches": last_282_matches,
        "schema_count": len(per_schema), "numeric": total_numeric, "dash": total_dash,
        "other_non_numeric": total_other, "blank": full_comparisons - total_numeric-total_dash-total_other,
        "other_non_numeric_source_cells": anomalies,
        "sample_design": {
            "risk": "A", "population": n, "hypothetical_error_count": d,
            "nonreplacement_sample_n": len(sample_indices), "deterministic_seed": 20261215,
            "nonreplacement_miss_probability": miss_probability,
            "note": "Full XML comparison of all bed cells exceeds risk-A sample; seed given for reproducibility only."
        },
        "source_manifest": str(MANIFEST.relative_to(ROOT)),
        "historic_column_crosswalk": str(CROSSWALK.relative_to(ROOT)),
        "reference_2024_original_282": str(BASELINE.relative_to(ROOT)),
        "source_versions": sources, "column_date_profiles": frames,
        "errors": failures, "error_count": len(failures),
        "S_qa": "PASS_FOR_EXACT_171_SOURCE_BED_COLUMNS_ONLY" if not failures else "HOLD",
        "C_qa": "PARTIAL_ACQUISITION", "I_qa": "NOT_ASSESSED", "A_qa": "NOT_AUTHORIZED",
        "disclaimers": [
            "S acceptance is for original published cells and exactly identified sheet versions; not a claim of same definition across periods.",
            "S acceptance does not make planned final-phase beds actual ready beds.",
            "No 2017-2020 pre-December weekly data, staffing levels, on-duty clinician-hours or facility census verified.",
            "Unresolved symbols preserved; never recoded as zero.",
            "No data joins, imputations, trends, rates or statistical analyses executed.",
            "Formal 109-item total must not be auto-incremented; this is bounded evidence."
        ],
    }


def main() -> int:
    report = run()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "originals_sha256_verified", "two_independent_xml_reader_cell_comparisons",
        "prior_2024_03_27_independent_cell_exact_matches", "numeric", "dash",
        "other_non_numeric", "error_count", "S_qa")}, ensure_ascii=False))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
