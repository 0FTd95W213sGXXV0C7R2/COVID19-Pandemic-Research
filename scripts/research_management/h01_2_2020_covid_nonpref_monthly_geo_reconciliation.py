#!/usr/bin/env python3
"""Bounded independent 2020 legal-infection COVID mortality geographic QA.

Compare 39 official CSV national/foreign/unknown original literals to an
independently obtained e-Stat API page; reconcile each 2020 calendar month with
the prior verified 611 prefecture literal coordinates. No downloads, numerical
rates, or formal 109-item QA promotion.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/"data/raw/research/h01_2_2020_infectious_mortality/estat_jch080000_2020_final.csv"
API=ROOT/"data/raw/research/H01_2_2020_INFECTIOUS_COVID_NONPREF_39_ESTAT_API_20261215.json"
PREF=ROOT/"data/audits/CHATGPT_H01_2_2020_OFFICIAL_CSV_611_CELL_ORIGINAL_QA_20261215.json"
OUT=ROOT/"data/audits/CHATGPT_H01_2_2020_OFFICIAL_CSV_39_NONPREF_MONTHLY_GEO_QA_20261215.json"
ORIGINAL_SHA="3088e828ee8162e5ae399a2f09b3e911e2cb54c55a51f7396e7615bb59f813b1"
MONTHS=["00100"]+[f"{110+i*10:05d}" for i in range(12)]
REGIONS={"00000":"全国","51000":"外国","52000":"不詳"}

def norm(s):
    return re.sub(r"\s+","",str(s or ""))

def addend(literal):
    if literal=="-":return 0
    if isinstance(literal,str) and re.fullmatch(r"(0|[1-9]\d*)",literal):return int(literal)
    raise ValueError("Non-additive source literal, refuse semantic imputation")

def main():
    stamp=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
    sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    prev=json.loads(PREF.read_text(encoding="utf-8"))
    api=json.loads(API.read_text(encoding="utf-8"))
    with SOURCE.open("r",encoding="cp932",newline="") as f:
        csv_rows=list(csv.reader(f))
    source_blocks=[i for i,row in enumerate(csv_rows) if "新型コロナウイルス感染症" in norm(row[0])]
    section=csv_rows[source_blocks[0]+1:] if len(source_blocks)==1 else []
    labeled={code:[] for code in REGIONS}
    supplementary=[]
    for ix,row in enumerate(section,start=source_blocks[0]+2 if source_blocks else 0):
        literal=norm(row[0])
        for code,name in REGIONS.items():
            if literal==name:labeled[code].append({"row":ix,"label":row[0],"cells":row[1:14]})
        m=re.fullmatch(r"(\d{2})\s*(.+)",literal)
        if m and 50<=int(m.group(1))<=70:
            supplementary.append({"row":ix,"display_code":m.group(1),"name":m.group(2)})
    api_vals=api["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    expected={(v["@area"],v["@cat01"]):v["$"] for v in api_vals}
    prev_coords=prev["all_prefecture_cells_full_coordinate_evidence"]
    permonth=defaultdict(list)
    for item in prev_coords:
        permonth[item["month_code"]].append(item["original_literal"])
    comparisons=[]
    failures=[]
    for code in REGIONS:
        if len(labeled[code])!=1:
            failures.append({"code":code,"reason":"original region label nonunique/missing","count":len(labeled[code])})
            continue
        original=labeled[code][0]
        for col,month in enumerate(MONTHS,2):
            observed=original["cells"][col-2]
            api_lit=expected.get((code,month))
            item={"region_code":code,"region_name":REGIONS[code],"year":2020,
                  "source_row_1based":original["row"],"source_col_1based":col,
                  "period_code":month,"original_literal":observed,"api_literal":api_lit,
                  "literal_equal":observed==api_lit}
            comparisons.append(item)
            if observed!=api_lit:failures.append(item)
    monthly=[]
    for idx,month in enumerate(MONTHS):
        p=permonth[month]
        get=lambda code: expected.get((code,month))
        national=get("00000"); foreign=get("51000"); unknown=get("52000")
        try:
            ps=sum(map(addend,p)) if len(p)==47 else None
            n=addend(national);f=addend(foreign);u=addend(unknown)
            same=(ps is not None and n==ps+f+u and foreign=="-")
        except ValueError:
            ps=n=f=u=None;same=False
        row={"period_code":month,"label":"年計" if idx==0 else f"{idx}月",
             "47pref_original_numeric_sum_no_count_neutral":ps,
             "national_literal":national,"foreign_literal":foreign,
             "unknown_literal":unknown,"unknown_numeric_for_sum_only":u,
             "national_numeric_for_sum_only":n,
             "source_47pref_cells":len(p),
             "national_equals_47pref_plus_foreign_unknown":same}
        monthly.append(row)
        if not same:failures.append({"reason":"geographic sum mismatch",**row})
    audit={
        "id":"CHATGPT_H01_2_2020_OFFICIAL_CSV_39_NONPREF_MONTHLY_GEO_QA_20261215",
        "recorded_at_jst":stamp,
        "source_csv_path":str(SOURCE.relative_to(ROOT)),
        "source_csv_sha256":sha,
        "source_csv_expected_sha256":ORIGINAL_SHA,
        "source_csv_sha256_match":sha==ORIGINAL_SHA,
        "source_original_bytes":SOURCE.stat().st_size,
        "source_original_url":"https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032119489&fileKind=1",
        "source_original_release":"2021-09-10",
        "source_csv_last_modified":"2022-02-25",
        "api_raw_path":str(API.relative_to(ROOT)),
        "api_provenance":api.get("provenance"),
        "prior_prefecture_611_verification":str(PREF.relative_to(ROOT)),
        "prior_prefecture_611_status":prev["quality_state"],
        "expected_39_nonpref_coordinates":39,
        "observed_api_rows":len(api_vals),
        "observed_api_unique_keys":len(expected),
        "csv_39_coordinates":len(comparisons),
        "csv_39_literal_matches":sum(x["literal_equal"] for x in comparisons),
        "csv_39_mismatches":failures,
        "csv_region_rows":{k:[{"row":x["row"],"name_literal":x["label"]} for x in v] for k,v in labeled.items()},
        "csv_special_ward_designated_city_reprint_rows":supplementary,
        "reprint_rows_are_nonadditive":True,
        "month_reconciliation":monthly,
        "months_and_year_reconciled":sum(bool(x["national_equals_47pref_plus_foreign_unknown"]) for x in monthly),
        "unallocated_death":1,
        "unallocated_month":"2020-08",
        "unallocated_source_code":"52000",
        "source_note_dash":"計数のない場合",
        "source_dash_never_overwritten":True,
        "normalized_numeric_zero_in_data":False,
        "qa_result":"HOLD",
        "109_item_source_pass_before":92,
        "109_item_source_pass_after":92,
        "C":"PARTIAL_ACQUISITION",
        "I":"HOLD_FOR_NAMED_USE_RATE",
        "A":"NOT_AUTHORIZED",
        "limitations":[
            "Only the 2020 infectious-law COVID cause In60300009990000 is verified. Other years or ICD mortality series are not inferred.",
            "Supplementary city/ward rows overlap prefecture totals and are never added to national sums.",
            "The dash is a source literal for no count; summation treats it as an additive neutral only in a labeled QA arithmetic check, not an unannounced data-value rewrite.",
            "This does not establish deceased Japanese-national cohort or rate-denominator compatibility, and mortality-rate analysis is prohibited.",
            "API wrapper digest is not independent authenticated HTTP original bytes."
        ],
    }
    valid=(sha==ORIGINAL_SHA and len(csv_rows)==8213 and len(source_blocks)==1 and
           prev["quality_state"]=="PASS_BOUNDED_2020_47PREF_611_ORIGINAL_CSV_LITERAL_CELLS" and
           prev["original_sha256_match"] and len(prev_coords)==611 and
           len(api_vals)==39 and len(expected)==39 and
           len(comparisons)==39 and all(x["literal_equal"] for x in comparisons) and
           len(supplementary)==21 and
           len(monthly)==13 and all(x["national_equals_47pref_plus_foreign_unknown"] for x in monthly) and
           next(x for x in monthly if x["period_code"]=="00180")["label"]=="8月" and
           next(x for x in monthly if x["period_code"]=="00180")["unknown_literal"]=="1" and
           all(x["unknown_literal"]=="-" for x in monthly if x["period_code"] not in ("00100","00180")) and
           monthly[0]["national_literal"]=="3466" and
           monthly[0]["47pref_original_numeric_sum_no_count_neutral"]==3465)
    if valid:audit["qa_result"]="PASS_BOUNDED_2020_NONPREF_39_AND_ALL_13_GEO_RECONCILIATIONS"
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"result":audit["qa_result"],"csv39_matches":audit["csv_39_literal_matches"],
                      "months_reconciled":audit["months_and_year_reconciled"],
                      "source_sha_pass":audit["source_csv_sha256_match"],
                      "failures":failures[:5]},ensure_ascii=False))
    if not valid:raise SystemExit(1)
if __name__=="__main__":main()
