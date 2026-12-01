#!/usr/bin/env python3
"""Investigate exact source sheet positions of FY2018/19/22 factor 4-7 errata.
Produces diagnostics rather than certifying a semantic match. Public official data only.
"""
import csv, json, hashlib
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
from decimal import Decimal, ROUND_HALF_UP
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
with (META/"c01_fy2018_2019_2022_factor_errata_all_highlighted_cell_pairs_20261201.csv").open(encoding="utf-8",newline="") as f:
    patches=list(csv.DictReader(f))
archive=json.loads((META/"c01_fy2018_2019_2022_factor47_original_xlsx_integrity_20261201.json").read_text(encoding="utf-8"))
date=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
all_records=[]
for entry in archive["sources"]:
    year=entry["fiscal_year"]
    path=ROOT/entry["raw_path"]
    assert hashlib.sha256(path.read_bytes()).hexdigest()==entry["sha256"]
    wb=load_workbook(path,data_only=True,read_only=True)
    items=[x for x in patches if int(x["fiscal_year"])==year]
    records={i:{"year":year,"errata_row_no":i+2,"population":q["population_label"],"row_category":q["row_category"],
                 "column_category":q["column_category"],"ratio_context":q["ratio_context"],"unit":q["cell_unit"],
                 "official_correct_value":q["value_after_correct"],"candidates":[]} for i,q in enumerate(items)}
    for sh in wb:
        section=""
        prev_text=[]
        for row in sh.iter_rows():
            values=[c.value for c in row]
            if values and isinstance(values[0],str) and len(values[0])<95:
                v=values[0].strip().replace("\n"," ")
                if any(x in v for x in ("国公私立","国立","公立","私立","中学校","小・中","合計")):
                    section=v[:95]
            context=[str(c.value).replace("\n"," ")[:75] if c.value is not None else "" for c in row[:5]]
            for c in row:
                if isinstance(c.value,bool) or not isinstance(c.value,(int,float)):continue
                for i,q in enumerate(items):
                    goal=Decimal(q["value_after_correct"])
                    val=Decimal(str(c.value))
                    mode=None
                    if q["cell_unit"]=="人" and val==goal:mode="headcount_exact"
                    if q["cell_unit"]=="%" and ((val*100).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)==goal):
                        mode="xlsx_ratio_to_printed_percent_one_decimal"
                    if mode:
                        records[i]["candidates"].append({"cell":c.coordinate,"sheet":sh.title,"value":str(c.value),
                           "match_kind":mode,"section":section,"row_context_first_five":context})
    wb.close()
    all_records.extend(records.values())
output={"schema":"c01_factor47_three_years_source_coordinate_diagnostics_v1","recorded_at_jst":date,
        "source_archival_shas":{str(z["fiscal_year"]):z["sha256"] for z in archive["sources"]},
        "no_semantic_claim":True,"records":all_records,
        "candidate_count_by_year":{str(y):sum(bool(v["candidates"]) for v in all_records if v["year"]==y)
             for y in [2018,2019,2022]}}
dest=META/"c01_fy2018_2019_2022_factor47_source_coordinate_diagnostics_20261201.json"
dest.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"date":date,"by_year":output["candidate_count_by_year"],
  "no_candidate":[{"year":z["year"],"category":z["column_category"],"scope":z["population"],
    "value":z["official_correct_value"],"unit":z["unit"]} for z in all_records if not z["candidates"]]},
  ensure_ascii=False))
