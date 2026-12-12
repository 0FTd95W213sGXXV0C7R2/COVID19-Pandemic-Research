#!/usr/bin/env python3
"""Reproduce bounded Issue 21 checks from saved publisher originals."""
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from itertools import product

from audit_r327_gmis_direct import METRICS, col, header, reader

import openpyxl

RAW = Path("data/raw/research/issue21")
AUDIT = Path("data/audits")
POP_YEARS = {2022: "000040045496", 2023: "000040166082"}
AGE_BINS = [range(0, 1), range(1, 4), range(4, 14), range(14, 19), range(14, 16), range(16, 19)]


def audit_population():
    destination = AUDIT / "CODEX_BATCH_20261213_A05_2_CROSSWALK.jsonl"
    summaries = {}
    with destination.open("w") as stream:
        for year, id_ in POP_YEARS.items():
            paths = [Path(f"data/raw/a05/estat/{id_}_fileKind0.xlsx"), RAW / f"pop-{year}-table11.xlsx"]
            original, broad = [openpyxl.load_workbook(path, data_only=True).active for path in paths]
            assert [original.title, broad.title] == ["第10表", "第11表"]
            narrow = {}
            for row in original.iter_rows(min_row=8, max_col=34):
                cells = [cell.value for cell in row]
                if cells[7] != year * 1000000 + 1010 or cells[13:15] != ["人口", "千人"]:
                    continue
                key = cells[9], cells[10], cells[12]
                assert key not in narrow
                narrow[key] = row[15:34]
            counts = Counter()
            seen = set()
            for row in broad.iter_rows(min_row=9, max_col=32):
                cells = [cell.value for cell in row]
                if cells[7] != year * 1000000 + 1010 or cells[12:14] != ["人口", "千人"]:
                    continue
                for idx, cell in enumerate(row[14:32]):
                    sex, age = broad.cell(7, cell.column).value, broad.cell(8, cell.column).value
                    key = cells[9], cells[10], sex
                    coordinate = (*key, age)
                    assert coordinate not in seen
                    seen.add(coordinate)
                    group = idx % 6
                    source = [narrow[key][pos] for pos in AGE_BINS[group]]
                    assert all(isinstance(c.value, int) for c in [cell, *source])
                    delta = sum(c.value for c in source) - cell.value
                    record = dict(year=year, population=key[0], area=key[1], sex=sex, age=age,
                                  table10_path=str(paths[0]), table10_cells=[c.coordinate for c in source],
                                  table10_original_values=[c.value for c in source], table11_path=str(paths[1]),
                                  table11_cell=cell.coordinate, table11_original_value=cell.value,
                                  delta_thousand_people=delta, direct=group == 0)
                    stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                    counts[("direct" if group == 0 else "sum") + ("_equal" if delta == 0 else "_different")] += 1
            assert len(seen) == 48 * 2 * 3 * 6 and len(narrow) == 48 * 2 * 3
            summaries[year] = dict(counts)
    return {"scope": "2022/2023年10月1日、全国・47都道府県、総人口・日本人人口、男女計・男女別、表11の6表示列。千人。",
            "counts_by_year": summaries, "coordinates": str(destination),
            "interpretation": "総数のみ原表同士の直接比較。残りは公表丸め済みの5歳階級の和と直接掲載値との差。掲載値を修正しない。"}


def pdf_pages(path):
    return subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True).split("\f")


def audit_checkups():
    path = RAW / "h05-fy2018-overview.pdf"
    lines = [(page_num, line_num, line) for page_num, page in enumerate(pdf_pages(path), 1)
             for line_num, line in enumerate(page.splitlines(), 1)]
    subgroup = ["1_2_months", "3_5_months", "6_8_months", "9_12_months", "18_months", "3_years", "4_6_years"]
    counts, rates = [], []
    for page, line, content in lines:
        parts = re.split(r"\s{2,}", content.strip())
        if len(parts) < 6:
            continue
        label, *values = parts
        tail = values[-5:]
        if re.fullmatch(r"[１２３４５６７８９0-9～]+か月児", label):
            if all(re.fullmatch(r"[\d ]+", v) for v in tail):
                counts.append((page, line, tail))
            elif all(re.fullmatch(r"\d+\.\d", v) for v in tail):
                rates.append((page, line, tail))
        elif "一般健康診査受診実人員" in content and all(re.fullmatch(r"[\d ]+", v) for v in tail):
            if page == 2 and line > 30:
                counts.append((page, line, tail))
        elif "受 診 率 (%)" in content and all(re.fullmatch(r"\d+\.\d", v) for v in tail):
            rates.append((page, line, tail))
    assert len(counts) == 8 and len(rates) == 7, (counts, rates)
    comparison = []
    candidate = Path("data/curated/public_source_transcriptions/h05_mhlw_mch_health_checkups_fy2017_2019_pre_covid_baseline_table1_4_20261203.csv")
    with candidate.open(newline="") as stream:
        saved = {(int(r["fiscal_year"]), r["target_group"], r["original_measure"]): r["original_value"]
                 for r in csv.DictReader(stream)}
    for measure, source_rows in (("general_attending_unique", counts[:7]), ("agency_published_attendance_rate", rates)):
        for group, (page, line, values) in zip(subgroup, source_rows, strict=True):
            for year, value in zip((2017, 2018), values[-2:], strict=True):
                original = value.replace(" ", "")
                comparison.append(dict(year=year, group=group, measure=measure, page=page,
                                       text_line=line, original=original, saved=saved[year, group, measure]))
    return dict(source=str(path), candidate=str(candidate), compared=len(comparison),
                differences=[r for r in comparison if r["original"] != r["saved"]], coordinates=comparison,
                scope="全国、2017・2018年度、表3/4、7年齢区分、一般健診受診実人員と公表率。")


def audit_mortality():
    path = RAW / "h01-icd10-2013-cause-list.pdf"
    rows = []
    for page_num, page in enumerate(pdf_pages(path), 1):
        for line_num, line in enumerate(page.splitlines(), 1):
            match = re.match(r"^\s*(\d{5})\s+(.+?)\s{2,}(.+?)\s*$", line)
            if match:
                code, label, icd = match.groups()
                rows.append(dict(code=code, label_first_line=label, icd_text=icd, page=page_num, text_line=line_num))
    assert rows and len({row["code"] for row in rows}) == len(rows)
    return dict(path=str(path), classified_rows=rows, scope="厚労省ICD-10（2013年版）死因分類表。年次別適用は別途確認。")


def audit_gmis():
    direct = json.loads((AUDIT / "R327_GMIS_ALL_43_DIRECT_COMPARISON.json").read_text())
    scope = json.loads((AUDIT / "R337_GMIS_DEFINITION_COVERAGE.json").read_text())
    by_date = {item["date"]: item for item in scope["results"]}
    exclusions = []
    for item in direct["results"]:
        status = by_date[item["date"]]
        excess = sum(status["counts"].values()) - item["facility_rows"]
        if excess == 0:
            continue
        path = Path(item["source_path"])
        rows, encoding = reader(path)
        hi, heads = header(rows)
        code, status_col, observation, pref = [col(heads, label) for label in
            ("医療機関コード", "報告状況", "実績日", "都道府県")]
        metrics = {key: col(heads, opts) for key, opts in METRICS}
        found = []
        for number, row in enumerate(rows[hi + 1:], hi + 2):
            if not row or not row[0].strip().isdigit():
                continue
            row += [""] * max(0, len(heads) - len(row))
            if row[code].strip():
                continue
            found.append(dict(snapshot=item["date"], raw_path=str(path), logical_csv_row=number,
                              source_encoding=encoding, prefecture=row[pref], raw_facility_code=row[code],
                              raw_report_status=row[status_col], raw_observation_date=row[observation],
                              values={key: row[index] for key, index in metrics.items()}))
        assert len(found) == excess
        exclusions.extend(found)
    return dict(scope="43時点の既存R327/R337の差分のみ。医療機関コード欄が空の行の原表値。",
                rows=len(exclusions), coordinates=exclusions, inherited=direct["totals"])


def audit_mortality_keys():
    directory = Path("data/raw/research/r431")
    ages = "00170,00180,00200,00220,00230,00240,00250,00260,00280,00300,00320,00340,00350,00360,00370,00380,00400,00410,00420,00430,00440,00450".split(",")
    sexes = ["00100", "00110", "00120"]
    months = [f"{100 + i * 10:05d}" for i in range(13)]
    expected = set(product(ages, sexes, months))
    files = []
    markers = Counter()
    for pref in range(1, 48):
        area = f"{pref:02d}000"
        path = directory / f"H01-2-age-month-2017-{area}.json"
        raw = json.loads(path.read_text())
        values = raw["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
        actual = Counter()
        for value in values:
            assert (value["@area"], value["@time"], value["@cat03"], value["@unit"], value["@tab"]) == (area, "2017000000", "00000", "人", "10100")
            actual[value["@cat01"], value["@cat02"], value["@cat04"]] += 1
            if not value["$"].isdigit():
                markers[value["$"]] += 1
        files.append(dict(path=str(path), count=len(values), source_sha_reported=raw["provenance"].get("apiResponseSha256", raw["provenance"].get("sha256")),
                          duplicates=[k for k, count in actual.items() if count > 1],
                          missing=sorted(expected - actual.keys()), extra=sorted(actual.keys() - expected)))
    return dict(scope="R432保存済み2017年の全死因、47都道府県、22年齢コード・男女3コード・年計と12か月。",
                independent_http_sha_verified=0, markers=dict(markers), files=files,
                cells=sum(item["count"] for item in files))


if __name__ == "__main__":
    results = {"A05-2": audit_population(), "H05-5": audit_checkups(), "H01-2": audit_mortality()}
    results["H01-2"]["r432_coordinate_readback"] = audit_mortality_keys()
    results["A04-1_A04-3"] = audit_gmis()
    out = AUDIT / "CODEX_BATCH_20261213_PRIORITY_ORIGINAL_QA.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(results["A05-2"]["counts_by_year"], results["H05-5"]["compared"],
          results["H05-5"]["differences"], len(results["H01-2"]["classified_rows"]))
