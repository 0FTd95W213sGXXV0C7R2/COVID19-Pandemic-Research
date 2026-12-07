#!/usr/bin/env python3
"""Validate and archive all 2017-2024 sex-by-cause official MHLW 2024 Table 5-13 source cells.

This extracts published death counts and published crude rates, without statistical estimation.
Missing symbols are retained; no cross-category aggregation and no formal research adoption.
"""
from __future__ import annotations
import csv
import datetime
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

RAW = Path("data/raw/mortality/h01/h01_estat_513_2024_statInfId_000040316506_original.csv")
CSV = Path("data/curated/public_source_transcriptions/h01_estat_2024_table_5_13_cause_sex_2017_2024_source_cells_20261207.csv")
AUDIT = Path("data/audits/H01_CAUSE_513_2017_2024_FULL_CELL_AUDIT_20261207.json")
OFFICIAL = "https://www.e-stat.go.jp/stat-search/files?stat_infid=000040316506"
EXPECTED_SHA = "a0185a550d27e9e170d33b8acd1c81f6c27a10f5800217b9b03d72567739ebf2"
EXPECTED_ANNUAL = {2017:1340567,2018:1362470,2019:1381093,2020:1372755,2021:1439856,2022:1569050,2023:1576016,2024:1605378}
EXPECTED_COVID = {2020:3466,2021:16766,2022:47638,2023:38086,2024:35865}
SELECTED = {"02100":"malignant_neoplasms","09000":"circulatory_diseases","10200":"pneumonia","10601":"aspiration_pneumonia","22201":"covid19_underlying_cause"}
NUM = re.compile(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z")
CODE = re.compile(r"^\s*([0-9]{5})\s*(.*?)\s*$")
YEAR_BEGIN = 2017
YEAR_END = 2024


def now_jst():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()


def check_year_headers(rows):
    assert len(rows[14])==31, "Missing 31-column annual header"
    counts={int(v):i for i,v in enumerate(rows[14][:16]) if re.fullmatch(r"20[0-9]{2}",v.strip())}
    rates={int(v):i for i,v in enumerate(rows[14][16:],16) if re.fullmatch(r"20[0-9]{2}",v.strip())}
    years=set(range(YEAR_BEGIN,YEAR_END+1))
    assert years.issubset(counts) and years.issubset(rates), "Expected all annual axes"
    assert all(rates[y]==counts[y]+15 for y in years), "Year alignment between count and rate is not 15 columns"
    return counts,rates


def published(raw, integer):
    x=raw.strip()
    if x in ("","…","-","・",".","..","...","—"):
        return "", "MISSING_SOURCE_SYMBOL"
    if not NUM.fullmatch(x):
        raise ValueError("Invalid unexpected numeric source cell: "+repr(x))
    if integer and "." in x:
        raise ValueError("Noninteger death count: "+repr(x))
    return x, "PUBLISHED_NUMERIC"


def main():
    raw=RAW.read_bytes()
    assert len(raw)==79876 and hashlib.sha256(raw).hexdigest()==EXPECTED_SHA
    with RAW.open(encoding="cp932",newline="") as f:
        rows=list(csv.reader(f,strict=True))
    assert len(rows)==438, "Original number of rows has changed"
    counts,rates=check_year_headers(rows)
    sex=None
    index=[]
    death_totals={}
    cause_sets=defaultdict(set)
    for i,row in enumerate(rows,1):
        if len(row)==1 and row[0].strip() in ("総数","男","女"):
            sex={"総数":"total","男":"male","女":"female"}[row[0].strip()]
            continue
        if len(row)!=31 or sex is None:
            continue
        m=CODE.match(row[0])
        if not m:
            if "死亡総数" in row[0]:
                for y in EXPECTED_ANNUAL:
                    key=(sex,y)
                    assert key not in death_totals
                    val,_=published(row[counts[y]],integer=True)
                    death_totals[key]=int(val)
            continue
        code,label=m.groups()
        if code in cause_sets[sex]:
            raise ValueError("Repeated cause code in sex block: "+sex+"/"+code)
        cause_sets[sex].add(code)
        for y in EXPECTED_ANNUAL:
            dv,ds=published(row[counts[y]],integer=True)
            rv,rs=published(row[rates[y]],integer=False)
            index.append({
                "calendar_year":y, "sex":sex,"cause_code":code,"cause_label_original":label,
                "deaths_persons":dv,"deaths_source_literal":row[counts[y]],"deaths_cell_status":ds,
                "crude_death_rate_per_100000_published":rv,"rate_source_literal":row[rates[y]],"rate_cell_status":rs,
                "original_csv_line":i,"original_death_column":counts[y]+1,
                "original_rate_column":rates[y]+1,"publisher":"MHLW/e-Stat",
                "source_table":"2024 annual confirmed vital statistics upper volume table 5-13",
                "source_dataset_id":"000040316506","official_url":OFFICIAL,"original_sha256":EXPECTED_SHA,
            })
    assert set(cause_sets)=={"total","male","female"}, "Missing sex block"
    assert all(len(v)>=120 for v in cause_sets.values()), "Cause classification seems incomplete"
    assert cause_sets["total"]==cause_sets["male"]==cause_sets["female"], "Cause code set not stable by sex"
    assert len(index)==len(cause_sets["total"])*3*8, "Wrong source extraction size"
    assert len(set((z["calendar_year"],z["sex"],z["cause_code"]) for z in index))==len(index)
    for y,value in EXPECTED_ANNUAL.items():
        assert death_totals["total",y]==value, ("Annual total mismatch",y)
        assert death_totals["male",y]+death_totals["female",y]==value, ("Sex split total mismatch",y)
    bykey={(x["sex"],x["cause_code"],x["calendar_year"]):x for x in index}
    additive_checks=0
    for code in sorted(cause_sets["total"]):
        for y in EXPECTED_ANNUAL:
            a,b,c=[bykey[s,code,y]["deaths_persons"] for s in ("total","male","female")]
            if a and b and c:
                if int(a)!=int(b)+int(c):
                    raise ValueError("Sex additivity differs for "+str((code,y,a,b,c)))
                additive_checks+=1
    for y,value in EXPECTED_COVID.items():
        assert int(bykey["total","22201",y]["deaths_persons"])==value, ("COVID confirmed annual mismatch",y)
    target_summary={}
    for code,name in SELECTED.items():
        assert code in cause_sets["total"], "Missing required cause code: "+code
        target_summary[code]={"source_cause_label":bykey["total",code,2024]["cause_label_original"],"scope":name,
                              "annual_total_counts":{str(y):bykey["total",code,y]["deaths_persons"] for y in EXPECTED_ANNUAL},
                              "male_and_female_2024":[bykey[s,code,2024]["deaths_persons"] for s in ("male","female")],
                              "source_rows":[bykey[s,code,2024]["original_csv_line"] for s in ("total","male","female")]}
    CSV.parent.mkdir(parents=True,exist_ok=True)
    with CSV.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(index[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(index)
    # Independent re-read of resulting UTF-8 CSV: no reclassification in this script.
    with CSV.open(encoding="utf-8",newline="") as f:
        readback=list(csv.DictReader(f,strict=True))
    assert len(readback)==len(index)
    assert all({k:str(v) for k,v in a.items()}==b for a,b in zip(index,readback)), "Output CSV readback mismatch"
    report={
        "recorded_at_jst":now_jst(),
        "original_path":str(RAW),"source_sha256":EXPECTED_SHA,"source_bytes":len(raw),
        "source_dataset_id":"000040316506","source_url":OFFICIAL,
        "source_publication":"2024 year official final; released 2025-09-16 14:00 JST",
        "output_path":str(CSV),"output_sha256":hashlib.sha256(CSV.read_bytes()).hexdigest(),
        "year_columns_death_counts":{str(y):counts[y]+1 for y in EXPECTED_ANNUAL},
        "year_columns_published_rates":{str(y):rates[y]+1 for y in EXPECTED_ANNUAL},
        "sex_blocks":list(cause_sets),"cause_codes_per_sex":len(cause_sets["total"]),
        "total_extracted_rows":len(index),"death_numeric_cells":sum(bool(x["deaths_persons"]) for x in index),
        "rate_numeric_cells":sum(bool(x["crude_death_rate_per_100000_published"]) for x in index),
        "symbol_or_missing_count_cells":sum(not x["deaths_persons"] for x in index),
        "symbol_or_missing_rate_cells":sum(not x["crude_death_rate_per_100000_published"] for x in index),
        "annual_total_checks":{str(y):{s:death_totals[s,y] for s in ("total","male","female")} for y in EXPECTED_ANNUAL},
        "annual_total_checks_passed":8,"annual_sex_total_checks_passed":8,
        "cause_sex_additivity_checks_passed":additive_checks,"cause_sex_additivity_mismatches":0,
        "covid_underlying_cause_checks_passed":len(EXPECTED_COVID),
        "selected_cause_summaries":target_summary,
        "definitions":["02000 neoplasms includes nonmalignant tumors; 02100 is malignant neoplasms",
                       "09000 circulatory disease family, 10200 pneumonia, 10601 aspiration pneumonia; do not sum overlapping families or assume pulmonary classification identical",
                       "2022-and-earlier COVID cause and pre-2017 aspiration footnotes preserved in original; classification changes need review",
                       "sex-specific cause rates sometimes use sex-specific denominator; do not recompute from a different population",
                       "published crude mortality rate per 100k is preserved, not independently recomputed"],
        "formal_research_adoption":"HOLD","statistical_analysis":"STOPPED",
        "status":"SOURCE_CELL_EXTRACTION_VERIFIED__PERIOD_AND_CAUSE_SCOPE_RESTRICTED"
    }
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"rows":len(index),"cause_codes":len(cause_sets["total"]),"additivity_checks":additive_checks,"selected":target_summary},ensure_ascii=False))


if __name__=="__main__":
    main()
