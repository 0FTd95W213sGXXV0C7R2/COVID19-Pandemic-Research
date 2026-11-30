#!/usr/bin/env python3
"""A01 original Excel -> normalized weekly source-cell verification. No ratios or analysis."""
import csv, hashlib, json, math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/raw/fdma/emergency_transport/coronavirus_data.xlsx"
NORMAL=ROOT/"data/processed/fdma/emergency_transport/weekly_long.csv"
MANIFEST=ROOT/"data/metadata/fdma/emergency_transport/manifest.json"
OUT=ROOT/"data/metadata/a01/fdma_weekly_source_cell_integrity.json"
def num(v):
    if isinstance(v,bool):return None
    if isinstance(v,(int,float)):return float(v)
    if v is None or str(v).strip()=="":return None
    try:return float(str(v).replace(",","").strip())
    except ValueError:return None
def utc_jst():return datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Tokyo")).isoformat()
def main():
    meta=json.loads(MANIFEST.read_text(encoding="utf-8"))
    original=SOURCE.read_bytes()
    source_sha=hashlib.sha256(original).hexdigest()
    assert source_sha==meta["source"]["sha256"],"Original workbook SHA256 differs from manifest"
    assert SOURCE.stat().st_size==meta["source"]["bytes"]
    wb=load_workbook(SOURCE,read_only=False,data_only=True)
    wb_formula=load_workbook(SOURCE,read_only=False,data_only=False)
    totals=Counter()
    issue_rows=[]
    groups=defaultdict(set)
    per_sheet=defaultdict(Counter)
    with NORMAL.open(encoding="utf-8-sig",newline="") as handle:
        for idx,row in enumerate(csv.DictReader(handle),start=2):
            totals["rows"]+=1
            sn=row["source_sheet"];ref=row["source_cell"].strip()
            groups[sn].add(row["week_index"])
            per_sheet[sn]["rows"]+=1
            if sn not in wb.sheetnames or sn not in wb_formula.sheetnames:
                issue_rows.append({"row":idx,"issue":"missing_sheet","sheet":sn})
                continue
            if not ref:
                issue_rows.append({"row":idx,"issue":"missing_source_cell","sheet":sn})
                continue
            val=wb[sn][ref].value
            fn=wb_formula[sn][ref].value
            want=row["value"].strip()
            a=num(val);b=num(want)
            if row["source_file_sha256"]!=source_sha:
                issue_rows.append({"row":idx,"issue":"source_sha_mismatch"})
            if a is None and b is None:
                totals["blank_comparisons"]+=1
            elif a is not None and b is not None and math.isclose(a,b,abs_tol=1e-9,rel_tol=0):
                totals["equal_numeric_cells"]+=1
                per_sheet[sn]["numeric_equal"]+=1
            else:
                issue_rows.append({"row":idx,"issue":"original_value_discrepancy","sheet":sn,"cell":ref,"source_value":str(val)[:100],"normalized_value":want,"status":row["observation_status"]})
            expected_formula=row["source_formula"].strip()
            if expected_formula:
                totals["rows_with_formula_recorded"]+=1
                if str(fn).strip()!=expected_formula:
                    issue_rows.append({"row":idx,"issue":"formula_discrepancy","sheet":sn,"cell":ref,"recorded_formula":expected_formula[:100],"source_formula":str(fn)[:100]})
            if row["aggregation_level"]=="52_fire_department_total":
                totals["aggregate_rows"]+=1
            elif row["aggregation_level"]=="fire_department":
                totals["department_rows"]+=1
            else:
                issue_rows.append({"row":idx,"issue":"unknown_aggregation_level"})
            if row["date_header_status"]!="matched":
                totals["source_date_header_issue_rows"]+=1
            if row["observation_status"]=="blank_in_source":
                totals["recorded_missing_rows"]+=1
    wb.close();wb_formula.close()
    if totals["rows"]!=meta["output"]["rows"]:
        issue_rows.append({"issue":"total_row_count_mismatch","observed":totals["rows"],"expected":meta["output"]["rows"]})
    if totals["rows"]!=totals["equal_numeric_cells"]+totals["blank_comparisons"]:
        issue_rows.append({"issue":"cell_category_coverage_mismatch"})
    if totals["aggregate_rows"]!=836 or totals["department_rows"]!=43472:
        issue_rows.append({"issue":"aggregate_or_department_count_mismatch"})
    output={
      "recorded_jst":utc_jst(),
      "scope":"independent original-cell reread of preserved FDMA workbook and normalized long file; no national extrapolation, rates, interpolation, imputation or statistical analysis",
      "source":{"path":str(SOURCE.relative_to(ROOT)),"sha256":source_sha,"bytes":len(original),"official_url":meta["source"]["source_file_url"]},
      "normalized":{"path":str(NORMAL.relative_to(ROOT)),"declared_sha256":meta["output"]["sha256"],"current_sha256":hashlib.sha256(NORMAL.read_bytes()).hexdigest()},
      "counts":dict(totals),
      "per_sheet":{k:dict(v) for k,v in per_sheet.items()},
      "weeks_per_sheet":{k:len(v) for k,v in groups.items()},
      "mismatches_total":len(issue_rows),
      "mismatch_examples":issue_rows[:40],
      "existing_issues_not_resolved":["Original blank for Akita City FD on week starting 2022-03-07","A source header prints 2024-04-01 to 2024-04-08, a non-seven-day interval","First four weeks' data predate stated formal-survey start; provenance unknown","52 fire departments are a selected survey group, not all departments in Japan","Matching dispatch denominator by department and week is not established"],
      "acceptance":"hold_until_source_definition_denominator_and_exception_gates"
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"audit":str(OUT),"totals":dict(totals),"mismatches":len(issue_rows),"recorded_jst":output["recorded_jst"]},ensure_ascii=False))
    if issue_rows:raise AssertionError(f"{len(issue_rows)} source-cell audit mismatches; see {OUT}")
if __name__=="__main__":main()
