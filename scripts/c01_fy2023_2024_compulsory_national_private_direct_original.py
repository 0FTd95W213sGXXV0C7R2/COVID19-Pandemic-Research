#!/usr/bin/env python3
"""FY2023–2024 original e-Stat national/private compulsory 9-grade source audit.

The first '全国' sheet is an all-owner summary. The genuine national/private
ownership total is formed from the 47 *prefecture* worksheets of the separately
labelled 7 or 9 government XLSX, using original row-5 grade TOTAL cells.
All source identifiers are checked against the exact 2023/24 official listing,
workbook title and SHA256. No time series analysis is performed.
"""
import csv,hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01";RAW=ROOT/"data/raw/education/c01/school_basic_2023_2024"
REG=META/"c01_fy2023_2024_compulsory_national_private_7_9_official_source_register_20261201.json"
OLD=META/"c01_fy2023_2024_elementary_junior_ownership_school_stage_source_reconciliation_20261201.json"
OUT=META/"c01_fy2023_2024_compulsory_national_private_direct_47pref_original_reconciliation_20261201.json"
ROW=META/"c01_fy2023_2024_compulsory_national_private_47pref_grade_original_cells_20261201.csv"
idx=json.loads(REG.read_text(encoding="utf-8"))
previous=json.loads(OLD.read_text(encoding="utf-8"))
source={(int(r["fiscal_year"]),r["school_type"],r["school_ownership"]):r for r in previous["owner_rows"]}
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
OWNER={"national":"国立","private":"私立"}
GRADES=["F","I","L","O","R","U","X","AA","AD"]
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
errors=[];checks=0;files=[];prefrows=[];cases=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
check(previous["passed"] is True and previous["direct_owner_school_cases"]==8,
      "Existing FY2023/24 public and all-owner original source gate not PASS")
for request in idx["entries"]:
    year=int(request["fiscal_year"]);owner=request["school_ownership"];table=request["table_number"]
    ident=request["e_stat_candidate_id"];expected_title=request["exact_table_title"]
    rec={"fiscal_year":year,"school_ownership":owner,"table_number":table,"statInfId":ident,
         "source_listing":request["listing_url"],"official_original_url":f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ident}&fileKind=0",
         "source_sha256":None,"original_archive_path":None,"source_verified":False,
         "grade_totals":None,"grades_1_6":None,"grades_7_9":None,"original_prefecture_rows":0,
         "errors":[]}
    try:
        response=s.get(request["listing_url"],timeout=30)
        check(response.status_code==200,f"{year}/{owner}: official listing http {response.status_code}")
        response.raise_for_status()
        soup=BeautifulSoup(response.text,"html.parser")
        exact=[a for a in soup.select("a[data-value]")
               if a.get("data-value")==ident and
               re.sub(r"\s|　","",a.get_text(" ",strip=True))==re.sub(r"\s|　","",expected_title)]
        check(len(exact)==1,f"{year}/{owner}: ID/title mismatch in official e-Stat listing")
        if len(exact)!=1:raise ValueError("Official exact title and statInfId did not match")
        r=s.get(rec["official_original_url"],timeout=45)
        check(r.status_code==200,f"{year}/{owner}: e-Stat source download {r.status_code}")
        r.raise_for_status()
        blob=r.content
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            check(z.testzip() is None,f"{year}/{owner}: corrupted original Excel")
            workbook=ET.fromstring(z.read("xl/workbook.xml"))
            names=[t.get("name") for t in workbook.findall(NS+"sheets/"+NS+"sheet")]
            check(len(names)==48 and names[0]=="全国",
                  f"{year}/{owner}: expected 全国(all owners) + 47 prefecture original sheets")
            if len(names)!=48 or names[0]!="全国":raise ValueError("Unexpected school grade source workbook layout")
            shared=[]
            if "xl/sharedStrings.xml" in z.namelist():
                rt=ET.fromstring(z.read("xl/sharedStrings.xml"))
                shared=["".join(t.text or "" for t in si.iter(NS+"t")) for si in rt.findall(NS+"si")]
            first=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
            heading=""
            for c in first.iter(NS+"c"):
                if c.get("r")=="A1":
                    inline=c.find(NS+"is")
                    if inline is not None:heading="".join(t.text or "" for t in inline.iter(NS+"t"))
                    if not heading:
                        v=c.find(NS+"v")
                        if v is not None:
                            heading=v.text or ""
                            if c.get("t")=="s" and heading.isdecimal() and int(heading)<len(shared):
                                heading=shared[int(heading)]
                    break
            check("義務教育学校" in heading and OWNER[owner] in heading,
                  f"{year}/{owner}: original workbook A1 incorrect: {heading[:90]}")
            if not ("義務教育学校" in heading and OWNER[owner] in heading):
                raise ValueError("Official workbook internal title mismatches source school owner")
            total=[0]*9
            count=0
            for n,province in enumerate(names[1:],2):
                page=f"xl/worksheets/sheet{n}.xml"
                if page not in z.namelist():raise ValueError(province+": source worksheet absent")
                xml=ET.fromstring(z.read(page))
                cells={}
                for c in xml.iter(NS+"c"):
                    ref=c.get("r")
                    if ref in ("C5","D5","E5") or ref in [x+"5" for x in GRADES]:
                        v=c.find(NS+"v")
                        if v is not None and v.text is not None:cells[ref]=v.text
                required=["C5","D5","E5"]+[x+"5" for x in GRADES]
                check(all(k in cells and cells[k].isdecimal() for k in required),
                      f"{year}/{owner}/{province}: missing numeric row-5 source grade")
                if not all(k in cells and cells[k].isdecimal() for k in required):continue
                grades=[int(cells[x+"5"]) for x in GRADES]
                school_total=int(cells["C5"])
                check(sum(grades)==school_total and int(cells["D5"])+int(cells["E5"])==school_total,
                      f"{year}/{owner}/{province}: original sex or grade count sum differs")
                total=[a+b for a,b in zip(total,grades)]
                count+=1
                prefrows.append({"fiscal_year":year,"school_ownership":owner,
                    "source_stat_inf_id":ident,"original_xlsx_sha256":hashlib.sha256(blob).hexdigest(),
                    "prefecture":province,"original_sheet":province,"original_row":5,
                    "original_total_C5":school_total,
                    "early_1_to_6":sum(grades[:6]),"late_7_to_9":sum(grades[6:]),
                    **{f"grade_{i+1}":g for i,g in enumerate(grades)}})
            check(count==47,f"{year}/{owner}: expected 47 prefecture worksheets, got {count}")
            check(sum(total)>0,f"{year}/{owner}: all owner-specific school grades were zero")
            rec["source_sha256"]=hashlib.sha256(blob).hexdigest()
            rec["original_prefecture_rows"]=count
            rec["grade_totals"]=total;rec["grades_1_6"]=sum(total[:6]);rec["grades_7_9"]=sum(total[6:])
            for school,group in (("elementary","grades_1_6"),("junior_high","grades_7_9")):
                key=(year,school,owner)
                expected=source[key]["compulsory_stage_implied_from_C01_not_independent"]
                actual=rec[group]
                valid=expected==actual
                check(valid,f"{year}/{school}/{owner}: direct 47pref original stage does not match C01 denominator inferred component")
                cases.append({"fiscal_year":year,"school_type":school,"school_ownership":owner,
                              "compulsory_stage_direct_original_count":actual,
                              "previously_implied_compulsory_stage_count":expected,
                              "independent_original_source_match":valid,"original_sha256":rec["source_sha256"],
                              "source_prefecture_count":count,"source_semantics":"47_prefecture_original_row_5_grade_totals"})
            RAW.mkdir(parents=True,exist_ok=True)
            path=RAW/f"{year}_compulsory_school_table_{table}_{owner}_statInfId_{ident}.xlsx"
            path.write_bytes(blob)
            rec["original_archive_path"]=str(path.relative_to(ROOT))
            rec["source_verified"]=count==47 and all(c["independent_original_source_match"] for c in cases if c["fiscal_year"]==year and c["school_ownership"]==owner)
    except Exception as e:
        rec["errors"].append(type(e).__name__+": "+str(e)[:450])
        errors.append(f"{year}/{owner}: {rec['errors'][-1]}")
    files.append(rec)
    print(json.dumps({"year":year,"owner":owner,"id":ident,"count":rec["original_prefecture_rows"],"early":rec["grades_1_6"],"late":rec["grades_7_9"],"verified":rec["source_verified"],"errors":rec["errors"]},ensure_ascii=False))
check(len(files)==4 and len(prefrows)==188,f"Expected 4 sources and 188 original prefecture rows, got {len(files)}/{len(prefrows)}")
check(len(cases)==8 and all(c["independent_original_source_match"] for c in cases),
      "FY2023/24 eight national/private stage ownership cases not all independently matched")
for year in (2023,2024):
    for grade_key,school,key in (("grades_1_6","elementary","early_1_to_6"),("grades_7_9","junior_high","late_7_to_9")):
        allval=next(x for x in source.values() if x["fiscal_year"]==year and x["school_type"]==school and x["school_ownership"]=="all")["compulsory_stage_direct_original"]
        pubval=next(x for x in source.values() if x["fiscal_year"]==year and x["school_type"]==school and x["school_ownership"]=="public")["compulsory_stage_direct_original"]
        nat=next(x for x in files if x["fiscal_year"]==year and x["school_ownership"]=="national")[grade_key]
        priv=next(x for x in files if x["fiscal_year"]==year and x["school_ownership"]=="private")[grade_key]
        check(allval==pubval+nat+priv,f"{year}/{school}: original full/owner grade totals not additive")
passed=not errors and all(x["source_verified"] for x in files)
out={"schema":"c01_fy2023_2024_compulsory_national_private_original_prefecture_grade_qa_v1",
"recorded_at_jst":STAMP,"source_workbooks":files,"source_original_prefecture_rows":len(prefrows),
"new_direct_owner_school_cases":cases,"new_direct_count":len(cases),"total_direct_owner_school_after_closure":8+len(cases),
"checks_total":checks,"errors":errors,"passed":passed,
"first_workbook_nationwide_sheet_scope":"ALL_SCHOOL_OWNERS__MUST_NOT_BE_USED_AS_OWNER_SPECIFIC",
"analysis_gate":"HOLD_CROSS_YEAR_LONG_ABSENCE_CRITERION_AND_SCOPE"}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if prefrows:
    with ROW.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(prefrows[0]))
        writer.writeheader();writer.writerows(prefrows)
if passed:
    for entry in idx["entries"]:
        item=next(x for x in files if x["fiscal_year"]==int(entry["fiscal_year"]) and x["school_ownership"]==entry["school_ownership"])
        entry.update({"source_status":"ORIGINAL_47_PREFECTURE_GRADES_DIRECT_VERIFIED",
                      "stat_inf_id":item["statInfId"],"original_archive_path":item["original_archive_path"],
                      "original_sha256":item["source_sha256"],"original_prefecture_rows":47})
    idx["recorded_at_jst"]=STAMP
    REG.write_text(json.dumps(idx,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if not passed:raise SystemExit(f"FY2023/24 original national/private school-stage QA failed, see {OUT}")
