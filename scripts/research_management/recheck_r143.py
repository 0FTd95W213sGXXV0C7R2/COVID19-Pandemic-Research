"""Repeat R143 original-source comparisons against the captured input files."""
import argparse
import csv
import io
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from acquisition_qa import AUDITS, JST, ROOT, acquisition_dates, digest, parse_csv, write_json
from audit_a02_1_monthly import normalize

sys.path.insert(0, str(ROOT / "scripts"))
from a02_g4_2019_audit import PREFECTURES, normalize_pref


CURATED = ROOT / "data/curated/public_source_transcriptions"


def repo_bytes(path):
    local = ROOT / path
    return local.read_bytes() if local.exists() else subprocess.check_output(
        ["git", "show", f"HEAD:{path}"], cwd=ROOT
    )


def dict_rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def compare(expected, observed):
    keys = expected.keys() & observed.keys()
    differences = [{"key": str(k), "saved": expected[k], "official": observed[k]}
                   for k in sorted(keys) if expected[k] != observed[k]]
    return {"compared": len(keys), "matched": len(keys) - len(differences),
            "missing_original": len(expected.keys() - observed.keys()),
            "additional_original": len(observed.keys() - expected.keys()), "differences": differences}


def unique_map(pairs):
    rows = list(pairs)
    values = dict(rows)
    if len(values) != len(rows):
        raise ValueError("Duplicate observation coordinates")
    return values


def api_values(label, fields, select):
    obj = json.loads((AUDITS / f"R143_API_{label}.json").read_text())
    if not obj["pageAudit"]["complete"]:
        raise ValueError(f"Incomplete API response {label}")
    rows = obj["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    return unique_map((tuple(row[field] for field in fields), row["$"]) for row in rows if select(row))


def api_jobs():
    deaths = dict_rows(next(CURATED.glob("H01_1_ESTAT_96*")).read_bytes())
    unemployment = dict_rows(next(CURATED.glob("c02_2_estat_annual_unemployment*")).read_bytes())
    expected = unique_map(((r["time_code"], r["month_code"]), r["saved_deaths_persons"]) for r in deaths)
    actual = api_values("H01", ("@time", "@cat01"),
                        lambda r: r["@tab"] == "10100" and r["@unit"] == "人"
                        and ("2017000000", r["@cat01"]) in expected)
    yield "H01-1", compare(expected, actual)
    expected = unique_map(((r["time_code"], r["sex_code"]), r["unemployment_rate_percent_original"])
                          for r in unemployment)
    actual = api_values("C02", ("@time", "@cat03"),
                        lambda r: (r["@tab"], r["@cat01"], r["@cat02"], r["@unit"]) ==
                        ("02", "000", "08", "％"))
    yield "C02-2", compare(expected, actual)


def admissions(work):
    saved = dict_rows(next(CURATED.glob("A02_2_EIGHT_YEAR_OFFICIAL_MONTHLY*")).read_bytes())
    observed = {}
    for year in range(2017, 2021):
        rows = parse_csv((work / f"ad{year}.csv").read_bytes())
        if "新入院患者数" not in rows[1][0] or "単位：人" not in "".join(rows[0]):
            raise ValueError(f"Unexpected admissions source {year}")
        row, = [r for r in rows if r and r[0] == "総数"]
        observed.update({(str(year), str(m)): value for m, value in enumerate(row[1:])})
    for year, table in enumerate(("0004019961", "0004024130", "0004029010", "0004045391"), 2021):
        values = api_values(table, ("@time",), lambda r: (r["@tab"], r["@cat01"], r["@cat02"],
                                                           r["@area"], r["@unit"]) ==
                            ("120", "100", "100", "00000", "人"))
        observed.update({(str(year), str(m)): values[(f"{year}00{m:02}{m:02}",)] for m in range(13)})
    return compare(unique_map(((r["calendar_year"], r["month_0_annual"]),
                               r["saved_national_new_admissions_persons"]) for r in saved), observed)


def jihs(work):
    from lxml import html
    tables = []
    for table in html.parse(str(work / "jihs.html")).xpath("//table")[:3]:
        rows = [[c.text_content().strip().replace(",", "") for c in row.xpath("./td|./th")]
                for row in table.xpath(".//tr")]
        tables.append(unique_map((r[0].zfill(2), r) for r in rows[1:] if r and r[0].isdigit()))
    saved = dict_rows(next(CURATED.glob("h06_jihs_annual_flu*")).read_bytes())
    groups = {
        "H06-1": [("influenza_covid_sentinel_count", 0, 2), ("influenza_reports", 1, 2),
                  ("influenza_per_sentinel_original", 1, 3)],
        "H06-2": [("pediatric_sentinel_count", 0, 3), ("rsv_reports", 2, 2),
                  ("rsv_per_sentinel_original", 2, 3)],
    }
    return {item: compare({(r["calendar_year"], col): r[col] for r in saved for col, _, _ in cols},
                          {(r["calendar_year"], col): tables[t][r["calendar_year"][-2:]][i]
                           for r in saved for col, t, i in cols}) for item, cols in groups.items()}


def oxford(work):
    observed = dict_rows((work / "ox.csv").read_bytes())
    prior = json.loads((AUDITS / "P01_SEVEN_CONDITION_QA_20261208.json").read_text())["oxcgrt"]
    saved = dict_rows(repo_bytes(prior["source_path"]))
    columns = {"P01-2": "StringencyIndex_Average", "P01-8": "C1M_School closing",
               "P01-12": "C6M_Stay at home requirements"}
    scope = set(r["Date"] for r in saved)
    upstream = [r for r in observed if (r["CountryCode"], r["Jurisdiction"]) == ("JPN", "NAT_TOTAL")
                and r["Date"] in scope]
    result = {item: compare(unique_map((r["Date"], r[col]) for r in saved),
                            unique_map((r["Date"], r[col]) for r in upstream)) for item, col in columns.items()}
    full = compare(unique_map((r["Date"], r) for r in saved), unique_map((r["Date"], r) for r in upstream))
    for entry in result.values():
        entry["full_row_matches"] = full["matched"]
    return result


def pdf_candidates(work):
    original = json.loads((AUDITS / "BATCH_ORIGINAL_R137_20261208.json").read_text())
    pages = {}
    for i, url in enumerate(original["official_citation_files"]):
        path = work / f"pdf{i}.txt"
        if path.is_file():
            pages[url] = path.read_text().split("\f")
    results = {}
    for row in dict_rows(next(CURATED.glob("R137_FOUR*")).read_bytes()):
        item = row["research_id"]
        result = results.setdefault(item, {"comparison_scope": "PDF_PAGE_TOKEN_SCREEN",
                                           "page_token_matches": 0, "manual_cell_review": []})
        idx = int(row["pdf_page_one_based"] or "0") - 1
        document = pages.get(row["source_url"], [])
        value = row["existing_repo_saved_value"]
        page = document[idx] if 0 <= idx < len(document) else ""
        tokens = {v.replace(",", "") for v in re.findall(r"[0-9]+(?:[,.][0-9]+)*", normalize(page))}
        if value.replace(",", "") in tokens:
            result["page_token_matches"] += 1
        result["manual_cell_review"].append({"year": row["year_or_fiscal_year"], "field": row["column_name"],
                                              "url": row["source_url"], "page": idx + 1, "saved": value,
                                              "token_found": value.replace(",", "") in tokens})
    saved = dict_rows(next(CURATED.glob("R137_FOUR*")).read_bytes())
    dispatch = {}
    dv = {}
    child = {}
    for year in range(2017, 2025):
        label = f"平成{year - 1988}" if year < 2019 else ("令和元" if year == 2019 else f"令和{year - 2018}")
        records = [r for r in saved if r["year_or_fiscal_year"] == str(year)]
        base = next(r for r in records if r["research_id"] == "A01-3")
        page = normalize(pages[base["source_url"]][int(base["pdf_page_one_based"]) - 1])
        source_row, = re.findall(rf"(?m)^\s*{label}年[ \t]+([^\n]+)", page)
        numbers = re.findall(r"[0-9][0-9,]*", source_row)
        expected = {r["column_name"]: r["existing_repo_saved_value"] for r in records
                    if r["research_id"] == "A01-3"}
        dispatch[str(year)] = compare(expected, dict(zip(
            ("dispatches", "transported_persons"), (numbers[1].replace(",", ""), numbers[4].replace(",", "")),
            strict=True)))
        child_records = [r for r in records if r["research_id"] == "C06-2"]
        child_pages = pages[child_records[0]["source_url"]]
        type_page = normalize(child_pages[3])
        route_page = normalize(child_pages[4])
        type_row, = re.findall(rf"(?m)^ *{label}年度 +([^\n]+)", type_page)
        counts = re.findall(r"[0-9][0-9,]*", re.sub(r"\([^)]*\)", "", type_row))
        route_label = label.removeprefix("平成").removeprefix("令和")
        route_row, = re.findall(rf"(?m)^ +([0-9,]+(?: +[0-9,]+){{18}}) *\n *{route_label}年度", route_page)
        routes = route_row.split()
        names = ("physical_abuse_cases", "neglect_cases", "sexual_abuse_cases", "psychological_abuse_cases",
                 "child_guidance_centers_handled_abuse_cases", "police_report_channel_cases",
                 "school_report_channel_cases")
        observed = dict(zip(names, (v.replace(",", "") for v in [*counts, routes[12], routes[15]]), strict=True))
        if routes[-1].replace(",", "") != observed[names[4]]:
            raise ValueError(f"Abuse type / route annual totals differ for {year}")
        child[str(year)] = compare({r["column_name"]: r["existing_repo_saved_value"] for r in child_records},
                                   observed)
        dv_path = work / {2020: "pdf4.txt", 2023: "pdf5.txt", 2024: "pdf6.txt"}.get(year, f"dv{year}.txt")
        if dv_path.exists():
            text = normalize(dv_path.read_text())
            table = text.split("都道府県別相談件数", 1)[1]
            expected = {r["column_name"]: r["existing_repo_saved_value"] for r in records
                        if r["research_id"] == "C06-1"}
            fields = ("consultation_events_total", "consultation_events_in_person",
                      "consultation_events_phone", "consultation_events_other")
            for line in table.splitlines():
                if not re.match(r"^\s*(?:総\s*数|全\s*国)\s+[0-9]", line):
                    continue
                values = re.findall(r"[0-9][0-9,]*", line)
                if len(values) >= 5:
                    actual = dict(zip(fields, (v.replace(",", "") for v in values[1:5]), strict=True))
                    dv[str(year)] = compare(expected, actual)
                    if dv[str(year)]["matched"] == 4:
                        break
    # The released summary paragraphs give current and previous year figures.
    timing = {}
    for edition, page_index in ((2021, 0), (2022, 1), (2024, 2)):
        path = work / f"pdf{page_index}.txt"
        text = normalize(path.read_text().split("\f")[0])
        lines = text.splitlines()
        start = next(i for i, line in enumerate(lines) if "現場到着所要時間" in line)
        paragraph = " ".join(lines[start:start + 9])
        values = re.findall(r"約 *([0-9]+\.[0-9]+) *分", paragraph)
        # The 2024 paragraph inserts the change since 2019 between the two pairs.
        handover = 3 if edition == 2024 else 2
        for year, offset in ((edition, 0), (edition - 1, 1)):
            if year in timing:
                continue
            current = {r["column_name"]: r["existing_repo_saved_value"] for r in saved
                       if r["research_id"] == "A01-6" and r["year_or_fiscal_year"] == str(year)}
            timing[year] = compare(current, {"arrival_minutes": values[offset],
                                              "hospital_handover_minutes": values[offset + handover]})
    results["A01-6"]["official_current_and_previous_year_prose"] = timing
    results["A01-3"]["official_year_row_and_ambulance_columns"] = dispatch
    results["C06-1"]["official_annual_national_table"] = dv
    results["C06-2"]["official_type_and_referral_tables"] = child
    return results


def epidemic(work):
    root = "MASTER_01_Epidemiology/data"
    paths = {
        "E00-1": ("01_New_cases/national_new_cases_daily_20200116_20230508.csv", "New_cases"),
        "E00-7": ("03_Severe_cases/national_severe_cases_daily_20200509_20230508_with_7dMA.csv", "Severe_cases"),
        "E00-8": ("04_Deaths/national_deaths_daily_20200509_20230508_with_7dMA.csv", "Deaths_cumulative"),
    }
    results = {}
    for item, (path, field) in paths.items():
        saved = dict_rows(repo_bytes(f"{root}/{path}"))
        official = dict_rows((work / f"{item}.csv").read_bytes())
        result = compare(unique_map((r["Date"], int(r[field])) for r in saved),
                         unique_map((acquisition_dates(r["Date"])[0], int(r["ALL"])) for r in official))
        results[item] = {"saved_path": f"{root}/{path}", "value_field": field, **result}
    return results


def regional(work, output):
    monthly = dict_rows(next(CURATED.glob("A02_1_NATIONAL_OUTPATIENT_VISITS*")).read_bytes())
    expected = {int(r["year"]): int(r["outpatient_visits"]) for r in monthly
                if r["hospital_type"] == "総数" and r["month_0_is_annual"] == "0"}
    records = []
    checks = []
    for year in range(2017, 2021):
        if year <= 2018:
            path = work / f"G4_{year}.csv"
            table = [[normalize(v) for v in r] for r in parse_csv(path.read_bytes())]
            catalog = json.loads((AUDITS / f"R143_A02_REGION_{year}.json").read_text())
            url = catalog["resources"][0]["URL"]
            header = ["", "総数", "精神科病院", "一般病院", "地域医療支援病院(再掲)"]
            start = table.index(header) + 1
            if re.sub(r"\s+", "", table[start][0]) != "全国" or int(table[start][1]) != expected[year]:
                raise ValueError(f"Unexpected national G4 row {year}")
            raw = [(normalize_pref(row[0]), *(int(v) for v in row[1:5]), line)
                   for line, row in enumerate(table[start + 1:start + 48], start + 2)]
            source = url
        else:
            path = f"data/A02_{year}_G4_47_PREFECTURE_VERIFIED_20261205.csv"
            raw = [(r["prefecture"], *(int(r[f]) for f in ("total", "psychiatric", "general",
                   "regional_medical_support_reprint")), r.get("source_row_1_based", ""))
                   for r in dict_rows(repo_bytes(path))]
            source = path
        if [r[0] for r in raw] != PREFECTURES or any(r[1] != r[2] + r[3] for r in raw):
            raise ValueError(f"Unexpected prefectural keys or components {year}")
        total = sum(r[1] for r in raw)
        checks.append({"year": year, "count": len(raw), "summed_total": total,
                       "official_national_total": expected[year], "difference": total - expected[year],
                       "source": source})
        records.extend((year, *r, source) for r in raw)
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["year", "prefecture", "total", "psychiatric", "general",
                         "regional_medical_support_reprint", "source_row_1_based", "source"])
        writer.writerows(records)
    return checks


def outpatient_revision_overlap():
    from audit_a02_1_monthly import archive_csv
    specs = json.loads((AUDITS / "A02_1_R142_SOURCES.json").read_text())
    labels = {"29": 2017, "30": 2018, "令和元年": 2019, "2": 2020}
    editions = {}
    for spec in specs:
        if spec.get("series") != "annual_crosscheck":
            continue
        rows, _ = archive_csv(spec)
        header = next(i for i, row in enumerate(rows) if row[1:5] ==
                      ["総数", "精神科病院", "結核療養所", "一般病院"])
        edition = spec["year"]
        editions[edition] = unique_map((labels[row[0]], row[1]) for row in rows[header + 1:]
                                       if row and row[0] in labels and 2017 <= labels[row[0]] <= edition)
    return {str(year): {str(edition): values[year] for edition, values in editions.items() if year in values}
            for year in labels.values()}


def outpatient_2024():
    saved = dict_rows(next(CURATED.glob("A02_1_NATIONAL_OUTPATIENT_VISITS*")).read_bytes())
    expected = {(f'202400{int(r["month_0_is_annual"]):02}' + f'{int(r["month_0_is_annual"]):02}',):
                r["outpatient_visits"] for r in saved if r["year"] == "2024" and r["hospital_type"] == "総数"}
    observed = api_values("0004045393", ("@time",),
                          lambda r: (r["@tab"], r["@cat01"], r["@area"], r["@unit"]) == ("240", "100", "00000", "人"))
    return compare(expected, observed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--regional", type=Path, required=True)
    args = parser.parse_args()
    jobs = {"estat": lambda: dict(api_jobs()), "admissions": lambda: {"A02-2": admissions(args.inputs)},
            "jihs": lambda: jihs(args.inputs), "oxford": lambda: oxford(args.inputs),
            "pdf": lambda: pdf_candidates(args.inputs), "covid": lambda: epidemic(args.inputs),
            "regional": lambda: regional(args.inputs, args.regional), "outpatient_2024": outpatient_2024,
            "outpatient_revision_overlap": outpatient_revision_overlap}
    results = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {key: pool.submit(job) for key, job in jobs.items()}
        for key, future in futures.items():
            try:
                results[key] = future.result()
            except (OSError, ValueError, IndexError, KeyError, subprocess.SubprocessError) as exc:
                results[key] = {"status": "HOLD", "error": str(exc)}
    sources = json.loads((args.inputs / "manifest.json").read_text())
    for source in sources:
        if "sha256" in source and digest((args.inputs / source["file"]).read_bytes()) != source["sha256"]:
            raise ValueError(f"Captured original mismatch {source['file']}")
    write_json(args.report, {"recorded_at_jst": datetime.now(JST).isoformat(), "sources": sources,
                            "results": results, "formal_adoption": "HOLD"})


if __name__ == "__main__":
    main()
