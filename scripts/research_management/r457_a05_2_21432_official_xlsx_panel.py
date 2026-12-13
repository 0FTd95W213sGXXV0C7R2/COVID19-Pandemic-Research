#!/usr/bin/env python3
"""R457: source-first official XLSX panel for A05-2; fail closed on absent/changed cells.

Reuses exactly five archived e-Stat publisher workbooks; independently reads
47 prefectures x 8 years x 3 sex codes x 19 published age codes. The output is
a published-rounded thousand-person panel; it never infers day-level exposure.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data/processed/R457_A05_2_47PREF_2017_2024_T10_ORIGINAL_21432.csv"
AUDIT=ROOT/"data/audits/R457_A05_2_21432_DIRECT_XLSX_SOURCE_BRIDGE.json"
BRIDGE=ROOT/"data/audits/DOT-AUD-20261210-34_A05_2_TABLE10_SERIES_BRIDGE.json"
QA=ROOT/"data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
RAW=ROOT/"data/raw/a05/estat"
YEARS={
    2017:"000032166848",2018:"000032166848",2019:"000032166848",2020:"000032166848",
    2021:"000032191051",2022:"000040045496",2023:"000040166082",2024:"000040268918"}
AGE=[f"010{i:02d}" for i in range(18)]+["04018"]
SEX={"男女計":"000","総数":"000","男女":"000","合計":"000","男":"001","男性":"001","女":"002","女性":"002",
     "000":"000","001":"001","002":"002"}
A05_PAT=re.compile(r"data/provisional/R(?:\d+)_A05_2_(\d{5})\.jsonl$")
FIELDS=["year","prefecture_code","prefecture","sex_code","age_code","value_thousand","raw_published_value","source_xlsx","source_sheet","source_cell","source_sha256","statistical_regime","population","reference_date","unit"]


def stamp():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")


def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda:f.read(1<<20),b""): h.update(c)
    return h.hexdigest()


def string(v):
    return str(v).strip() if v is not None else ""


def population_ok(v):
    s=string(v).replace(" ","").replace("　","")
    return s in ("総人口","001","1") or "総人口" in s


def read_year(v):
    m=re.search(r"(?:^|\D)(20(?:17|18|19|20|21|22|23|24))(?:\D|$)",string(v))
    return int(m.group(1)) if m else None


def normalize_sex(v):
    s=string(v).replace("　","").replace(" ","")
    if s in SEX: return SEX[s]
    if s.startswith("男女計"): return "000"
    return None


def normalize_region(v):
    s=string(v)
    if re.fullmatch(r"\d{1,5}(?:\.0)?",s):
        code=f"{int(float(s)):05d}"
        return code if code.endswith("000") and 1000<=int(code)<=47000 else None
    return None


def int_or_marker(v):
    if isinstance(v,int): return str(v)
    if isinstance(v,float) and v.is_integer(): return str(int(v))
    return string(v)


def parse_workbook(path,sha,years,edition):
    wb=load_workbook(path,read_only=True,data_only=True)
    old=edition=="2016-2020"
    start=0 if old else 7
    seen={}
    row_stats=Counter()
    rejects=Counter()
    regions=set()
    yearset=set()
    for sheet in wb.worksheets:
        for row_num,cells in enumerate(sheet.iter_rows(values_only=True),start=1):
            if len(cells)<start+27: continue
            prefix=list(cells[start:start+8])
            timecode,datetime_label,pop,code,region,sex,group,unit=prefix
            prefecture=normalize_region(code)
            if prefecture is None:
                continue
            sexcode=normalize_sex(sex)
            if sexcode is None:
                rejects["unknown_sex"]+=1
                continue
            if not population_ok(pop):
                rejects["non_total_population"]+=1
                continue
            if string(unit) not in ("千人","千人単位"):
                rejects["wrong_unit"]+=1
                continue
            year=read_year(timecode) or read_year(datetime_label)
            if old:
                if year not in years:
                    rejects["outside_years"]+=1
                    continue
            else:
                # Single-year workbook, identify by its official immutable edition.
                if year is not None and year not in years:
                    rejects["wrong_single_year"]+=1
                    continue
                year=years[0]
            row_stats[year]+=1
            regions.add(prefecture)
            yearset.add(year)
            for idx,age in enumerate(AGE):
                value=cells[start+8+idx]
                raw=int_or_marker(value)
                if not re.fullmatch(r"-?\d+",raw):
                    raise ValueError(f"non-numeric official age cell at {path.name} {sheet.title} row={row_num}, age={age}: {raw!r}")
                key=(year,prefecture,sexcode,age)
                if key in seen:
                    raise ValueError(f"duplicate original XLSX coordinate {key}")
                col_num=start+9+idx
                n=col_num
                letters=""
                while n:
                    n, rem=divmod(n-1,26)
                    letters=chr(65+rem)+letters
                seen[key]={
                    "year":str(year),"prefecture_code":prefecture,
                    "prefecture":string(region),"sex_code":sexcode,"age_code":age,
                    "value_thousand":str(int(raw)),"raw_published_value":raw,
                    "source_xlsx":str(path.relative_to(ROOT)),
                    "source_sheet":sheet.title,"source_cell":f"{letters}{row_num}",
                    "source_sha256":sha,
                    "statistical_regime":("2015-2020 census bridged/revised for 2017-2019; 2020 census basis" if year<=2020 else "2020 census based annual population estimate"),
                    "population":"総人口","reference_date":f"{year}-10-01","unit":"千人"
                }
    wb.close()
    return seen,dict(row_stats),dict(rejects),sorted(regions)


def existing_candidate():
    result={}
    paths=[]
    for path in sorted((ROOT/"data/provisional").glob("R*_A05_2_*.jsonl")):
        m=A05_PAT.search(str(path.relative_to(ROOT)))
        if not m: continue
        src_codes=set()
        with path.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():continue
                x=json.loads(line)
                if x.get("table")!="0004021109": continue
                k=x["codes"]
                year=int(x["period"])
                if year not in (2017,2018,2019,2020): continue
                key=(year,k["@area"],k["@cat01"],k["@cat03"])
                if key in result:raise ValueError(f"duplicate existing 2017-20 candidate {key}")
                if x["unit"]!="千人" or k["@cat02"]!="001":raise ValueError(f"invalid candidate unit/class {path}")
                result[key]=string(x["raw"])
                src_codes.add(k["@area"])
        if src_codes:paths.append({"path":str(path.relative_to(ROOT)),"sha256":digest(path),"areas":sorted(src_codes)})
    return result,paths


def kanto_candidate():
    result={}
    for path in sorted((ROOT/"data/provisional").glob("R262_A05_2_*.jsonl")):
        with path.open(encoding="utf-8") as f:
            for line in f:
                x=json.loads(line)
                k=x["codes"]
                key=(int(x["period"]),k["@area"],k["@cat01"],k["@cat02"])
                if key in result:raise ValueError(f"duplicate R262 Kanto candidate {key}")
                if x.get("population")!="総人口" or x["unit"]!="千人" or k["@cat03"]!="001":raise ValueError("unexpected Kanto candidate class/unit")
                result[key]=string(x["raw"])
    return result


def run():
    bridge=json.loads(BRIDGE.read_text(encoding="utf-8"))
    verified={}
    files=[]
    rows_per_year={}
    for yr,pin in sorted(YEARS.items()):
        if pin in verified:continue
        key="2016-2020" if yr<=2020 else str(yr)
        b=bridge["editions"][key]
        assert b["id"]==pin
        path=RAW/f"{pin}_fileKind0.xlsx"
        assert path.exists(),path
        sha=digest(path)
        assert sha==b["sha256"],f"Official XLSX SHA mismatch: {pin}"
        yrs=list(range(2017,2021)) if yr<=2020 else [yr]
        original, counts, rejected, regions=parse_workbook(path,sha,yrs,key)
        assert len(original)==len(yrs)*47*3*19,(pin,len(original),counts,rejected)
        assert len(regions)==47,(pin,regions)
        for year in yrs:
            assert counts.get(year)==47*3,(pin,year,counts)
        files.append({"source":str(path.relative_to(ROOT)),"sha256":sha,"years":yrs,"coordinates":len(original),"source_rows_per_year":counts,"skipped_non_target_rows":rejected})
        verified[pin]=original
        rows_per_year.update(counts)
    all_rows={}
    for original in verified.values():
        for k,v in original.items():
            if k in all_rows:raise ValueError(f"duplicate full-panel coordinate {k}")
            all_rows[k]=v
    assert len(all_rows)==21432
    assert sorted(set(k[0] for k in all_rows))==list(range(2017,2025))
    prev, prevfiles=existing_candidate()
    kanto=kanto_candidate()
    comparisons={"2017_2020_saved":0,"2017_2020_mismatch":0,"2021_2024_kanto_saved":0,"2021_2024_kanto_mismatch":0}
    mismatch_examples=[]
    for key,raw in prev.items():
        expect=all_rows.get(key)
        if expect is None:raise ValueError(f"2017-20 candidate coordinate outside original {key}")
        comparisons["2017_2020_saved"]+=1
        if raw!=expect["raw_published_value"]:
            comparisons["2017_2020_mismatch"]+=1
            if len(mismatch_examples)<20:mismatch_examples.append({"key":key,"raw_candidate":raw,"official":expect["raw_published_value"]})
    for key,raw in kanto.items():
        expect=all_rows.get(key)
        if expect is None:raise ValueError(f"2021-24 candidate coordinate outside original {key}")
        comparisons["2021_2024_kanto_saved"]+=1
        if raw!=expect["raw_published_value"]:
            comparisons["2021_2024_kanto_mismatch"]+=1
            if len(mismatch_examples)<20:mismatch_examples.append({"key":key,"raw_candidate":raw,"official":expect["raw_published_value"]})
    assert len(kanto)==912 and comparisons["2021_2024_kanto_mismatch"]==0,(comparisons,mismatch_examples)
    assert comparisons["2017_2020_mismatch"]==0,(comparisons,mismatch_examples)
    # Stored 2017-20 candidates may lack seven non-listed area JSONL (R237/R238);
    # source-first full panel is independently reconstructed from official workbooks.
    first_year_total=10716
    coverage_saved=first_year_total-len(prev)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator="\n")
        w.writeheader()
        w.writerows(all_rows[key] for key in sorted(all_rows))
    # Read back without accepting duplicates or silently dropping hidden/malformed data.
    second={}
    with OUT.open(encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):
            k=(int(row["year"]),row["prefecture_code"],row["sex_code"],row["age_code"])
            assert k not in second
            second[k]=row
    assert second==all_rows
    qa=json.loads(QA.read_text(encoding="utf-8"))
    assert qa["item_qa_counts"]["PASS"]>=20
    audit={
        "recorded_at_jst":stamp(),"id":"R457","item":"A05-2",
        "decision":"SOURCE_FIRST_ORIGINAL_21432_COMPLETE; RESEARCH_ITEM_HOLD",
        "official_archived_workbooks":files,
        "source_first_panel":str(OUT.relative_to(ROOT)),
        "source_first_panel_sha256":digest(OUT),
        "expected_original_cells":21432,"extracted_original_cells":len(all_rows),
        "temporal_coverage_years":list(range(2017,2025)),
        "prefectures":47,"sex_groups":3,"published_age_categories":19,
        "yearly_worksheet_original_rows":rows_per_year,
        "candidate_source_comparisons":comparisons,
        "existing_provisional_2017_2020_coverage":len(prev),
        "existing_provisional_2017_2020_coverage_gap_filled_source_first":coverage_saved,
        "newly_source_first_originals_2021_2024_outside_kanto":10716-len(kanto),
        "mismatch_examples":mismatch_examples,
        "notes":[
            "All 2017-2024 prefecture total-population published thousand-person values preserved from immutable original official XLSX; nationality-specific Japanese population is a separate series.",
            "The 2017-2019 intercensal revised editions, 2020 census pivot and 2021-2024 post-census estimate vintages must be preserved, not treated as an unqualified single-as-issued series.",
            "19 source columns include all-age total and 18 exclusive age groups; all-age is not an extra additive age group.",
            "Rounded five-year bands must not be summed to infer broad age band denominators; Table 11 direct age values remain separate.",
            "This prefecture source panel excludes the national total; item QA needs full scope, statistical revision, source reproducibility and denominator mapping checks.",
            "No model-based interpolation, zero filling or analysis."
        ],
        "item_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN",
    }
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"R457":"OK","source_cells":len(all_rows),"existing_2017_20":len(prev),"kanto_2021_24":len(kanto),"new_2021_24_outside_kanto":10716-len(kanto),"errors":mismatch_examples,"JST":audit["recorded_at_jst"]},ensure_ascii=False))


if __name__=="__main__":
    run()
