#!/usr/bin/env python3
"""2019 national compulsory school source-census: 3 direct school grade originals.
Shimane owner-specific original XLSX; Kyoto and Fukui university original PDFs.
Fail-closed until all 3 sources, nine grades, original SHA256, national
source scope, and stage arithmetic are confirmed.
"""
import hashlib
import io
import json
import re
import ssl
import unicodedata
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2019"
OUT=META/"c01_fy2019_three_national_school_direct_original_grade_sha_audit_20261201.json"
DOC=ROOT/"docs/C01_FY2019_THREE_NATIONAL_SCHOOL_DIRECT_GRADE_20261201.md"
def read(name):return json.loads((META/name).read_text(encoding="utf-8"))
shima=read("c01_fy2019_shimane_prefecture_compulsory_original_xlsx_discovery_20261201.json")
kyoto=read("c01_fy2018_2020_2021_kyoto_national_compulsory_original_grade_sources_20261201.json")
fukui=read("c01_fy2017_2021_fukui_university_national_compulsory_grade_primary_pdf_20261201.json")
comparisons=read("c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json")
counts=read("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=read("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
table2019=read("c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json")
baseline=read("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v10_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0
errors=[]
def verify(flag,msg):
    global checks
    checks+=1
    if not flag:errors.append(msg)
def sha_ok(path,expected):
    f=ROOT/path
    return bool(expected and f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==expected)
def parse_sheet(path, sheet_name):
    ns={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as archive:
        strings=[]
        if "xl/sharedStrings.xml" in archive.namelist():
            root=ET.fromstring(archive.read("xl/sharedStrings.xml"))
            strings=["".join(q.text or "" for q in entry.findall(".//x:t",ns)) for entry in root.findall("x:si",ns)]
        root=ET.fromstring(archive.read(sheet_name))
        records={}
        for row in root.findall(".//x:sheetData/x:row",ns):
            for c in row.findall("x:c",ns):
                v=c.find("x:v",ns); typ=c.attrib.get("t")
                if typ=="inlineStr":value="".join(i.text or "" for i in c.findall(".//x:is/x:t",ns))
                elif v is not None and v.text is not None:value=strings[int(v.text)] if typ=="s" else v.text
                else:continue
                records[c.attrib["r"]]=unicodedata.normalize("NFKC",str(value)).strip()
        return records
verify(shima["passed_archive"] and not shima["errors"],"Shimane archived original workbook discovery not passed")
verify(sha_ok(shima["archive_path"],shima["sha256"]),"Shimane prefecture original XLSX SHA mismatch")
orig={}
if (ROOT/shima["archive_path"]).is_file():
    orig=parse_sheet(ROOT/shima["archive_path"],"xl/worksheets/sheet52.xml")
verify("学年別児童生徒数 国立" in orig.get("A1",""),"Shimane source sheet52 national owner label missing")
verify(orig.get("A5")=="計" and orig.get("B5")=="747","Shimane owner total original B5 not 747")
verify(orig.get("B6")=="747" and "松江市" in orig.get("A6",""),"Shimane source Matsue one-school row absent")
columns=["E","H","K","N","Q","T","W","Z","AC"]
male=["F","I","L","O","R","U","X","AA","AD"]
female=["G","J","M","P","S","V","Y","AB","AE"]
shima_original=[]
for i in range(9):
    n=int(orig.get(columns[i]+"5","-99999"))
    m=int(orig.get(male[i]+"5","-99999"))
    f=int(orig.get(female[i]+"5","-99999"))
    verify(n==m+f,f"Shimane original grade {i+1} sex sum mismatch")
    verify(n==int(orig.get(columns[i]+"6","-99999")),f"Shimane grade {i+1} Matsue-original agreement failed")
    shima_original.append(n)
verify(shima_original==[58,60,59,60,57,59,120,138,136],"Shimane original grade vector changed")
verify(sum(shima_original)==747,"Shimane original grade total not 747")
k=next(x for x in kyoto["entries"] if x["fiscal_year"]==2019)
f=next(x for x in fukui["rows"] if x["fiscal_year"]==2019)
university=[]
for name,url,expected,total,page_index in [
    ("京都教育大学附属京都小中学校",k["source_pdf"].split("#")[0],k["grade_1_to_9"],k["total"],18),
    ("福井大学教育学部附属義務教育学校",f["source_url"].split("#")[0],f["grade_1_through_9"],f["printed_total"],17)]:
    entry={"school":name,"official_pdf":url,"sha256":None,"bytes":None,"archive_path":None,
           "page_index":page_index,"grade":expected,"published_total":total,
           "grade_native_original_verified":False,"status":"HOLD","error":None}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"COVID19-C01-PrimarySourceResearch/1.0"})
        with urllib.request.urlopen(req,timeout=27,context=ssl.create_default_context()) as res:
            data=res.read(17*1024*1024+1)
        verify(0<len(data)<=17*1024*1024 and data.startswith(b"%PDF"),"Invalid official PDF "+name)
        if not(0<len(data)<=17*1024*1024 and data.startswith(b"%PDF")):raise ValueError("Invalid PDF header/size")
        pdf=pymupdf.open(stream=data,filetype="pdf")
        verify(len(pdf)>page_index,"Source PDF lacks target page: "+name)
        if len(pdf)<=page_index:raise ValueError("Target original grade page missing")
        text=unicodedata.normalize("NFKC",pdf[page_index].get_text("text",sort=True))
        numeric=[int(x) for x in re.findall(r"(?<![0-9])[0-9]{1,4}(?![0-9])",text)]
        expected_sequence=expected+[total]
        found=any(numeric[i:i+10]==expected_sequence for i in range(max(0,len(numeric)-9)))
        verify(found,"Original PDF 9-grade and total native sequence not found: "+name)
        if not found:raise ValueError("Native source text did not demonstrate grade cells")
        RAW.mkdir(parents=True,exist_ok=True)
        filename="2019_kyoto_education_university_original.pdf" if "kyokyo" in url else "2019_fukui_university_original.pdf"
        dest=RAW/filename
        dest.write_bytes(data)
        entry.update({"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),
                      "archive_path":str(dest.relative_to(ROOT)),
                      "grade_native_original_verified":True,"status":"PASS_PDF_SHA_AND_NINE_GRADE_TOTAL_NATIVE"})
    except Exception as ex:
        errors.append(name+" original: "+type(ex).__name__+": "+str(ex))
        entry["error"]=str(ex)
    university.append(entry)
verify(len(university)==2 and all(x["grade_native_original_verified"] for x in university),
       "Both university original source PDFs must be verified and SHA archived")
all2019=next(x for x in comparisons["comparisons"] if x["year"]==2019 and x["owner"]=="all")
pub2019=next(x for x in comparisons["comparisons"] if x["year"]==2019 and x["owner"]=="public")
grades=[]
for i in range(9):
    total=k["grade_1_to_9"][i]+f["grade_1_through_9"][i]+shima_original[i]
    residual=all2019["nine_grade_source_cells"][i]["total"]-pub2019["nine_grade_source_cells"][i]["total"]
    verify(total==residual,f"2019 direct original 3-school grade {i+1} != table102 original all minus public")
    grades.append({"grade":i+1,"Kyoto_direct":k["grade_1_to_9"][i],
                   "Fukui_direct":f["grade_1_through_9"][i],
                   "Shimane_national_owner_direct":shima_original[i],
                   "three_school_direct_total":total,"all_public_residual_corroboration_only":residual})
early=sum(q["three_school_direct_total"] for q in grades[:6])
late=sum(q["three_school_direct_total"] for q in grades[6:])
verify(early==1335 and late==1000 and early+late==2335,"Original national compulsory grades 1-6/7-9 totals invalid")
verify(counts["years"][2]["owner_school_count"]["national"]==3,"2019 national compulsory school population !=3")
verify(mext["source_years"]["2019"]["national"]==2335,"MEXT original national total not 2335")
verify(k["total"]==864 and f["printed_total"]==724 and sum(shima_original)==747,"Three printed owner total mismatch")
verify(early+37347==38682 and late+28700+1445==31145,"2019 national complete stage denominators mismatch")
verify(table2019["passed"] is True and not table2019["errors"],"2019 school basic direct source archive not passed")
for kind,count in (("elementary",37347),("junior_high",28700)):
    e=next(x for x in table2019["originals"] if x["school"]==kind)
    verify(sha_ok(e["archive_path"],e["original_sha256"]),"2019 "+kind+" original table48/75 SHA mismatch")
    sheet=("48(4-2)" if kind=="elementary" else "75(3-2)")
    sheet_record=next(q for q in e["sheets"] if q["name"]==sheet)
    verify(str(sheet_record["first_10_rows"].get("F9"))==str(count),kind+" directly published national school-only source cell F9 changed")
sec=table2019["table181"]
verify(sha_ok(sec["archive_path"],sec.get("sha256",sec.get("original_sha256"))),
       "2019 national original secondary181 SHA missing or invalid")
verify(baseline["direct_independent_school_stage_source_cases"]==48 and baseline["independent_school_stage_source_holds"]==16,
       "Baseline gate v10 changed")
passed=not errors and all(e["grade_native_original_verified"] for e in university)
obj={"schema":"c01_fy2019_national_three_school_original_owner_grade_sha_audit_v1",
     "recorded_at_jst":now,"source_2019_shimane_original":{"path":shima["archive_path"],"sha256":shima["sha256"],
     "owner_row5":"xl/worksheets/sheet52.xml","school_count_in_shimane":1,
     "original_9_grade_total_cells":["E5","H5","K5","N5","Q5","T5","W5","Z5","AC5"],
     "male_female_source_checked":True,"school_total":747},
     "university_originals":university,"direct_2019_three_school_grade_rows":grades,
     "national_school_count":3,"national_all_grades":early+late,
     "national_early_1_6":early,"national_late_7_9":late,
     "original_school_only_early":37347,"original_school_only_late":28700,
     "original_national_secondary_181":1445,
     "published_C01_elementary_national":38682,"published_C01_junior_national":31145,
     "checks_total":checks,"errors":errors,"passed":passed,
     "promotion_eligible_national_stages":2 if passed else 0,
     "global_gate_migration":"NOT_DONE_IN_THIS_SOURCE_ARCHIVE",
     "analysis_status":"HOLD_NONATTENDANCE_RATE_YEARLY_CAUSAL"}
OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2019 exhaustive three national compulsory school original source QA","",
       "Recorded JST: "+now,f"Checks {checks}, errors {len(errors)}, PASS {passed}","",
       "| Grade | Kyoto university original | Fukui university original | Shimane prefecture original national | Full source sum | all-public corroboration |",
       "|---:|---:|---:|---:|---:|---:|"]
for r in grades:
    lines.append(f'| {r["grade"]} | {r["Kyoto_direct"]} | {r["Fukui_direct"]} | {r["Shimane_national_owner_direct"]} | {r["three_school_direct_total"]} | {r["all_public_residual_corroboration_only"]} |')
lines+=["",f"National elementary equivalent 1–6: {early}; national junior-high equivalent 7–9: {late}.",
        "2019 original source national school count is 3; three direct original school enrollment sources total 2335.",
        "Shimane prefecture national row is directly printed. All-public residual is only a separate consistency check.",
        "Shimane original XLSX SHA256: "+shima["sha256"]]
for v in university:
    lines.append(f'- {v["school"]}: original PDF SHA256 {v["sha256"] or "HOLD"} — {v["official_pdf"]}')
lines+=["","C01 national elementary denominator 38682; national junior denominator 31145.",
        "Global C01 source gate remains 48/64 direct and 16 held until versioned integration.",
        "No rate or causal analysis."]
if errors:lines+=["","Errors:"]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"checks":checks,"passed":passed,"errors":errors,
                  "national_grade_1_6":early,"national_grade_7_9":late,
                  "original_PDFs":university},ensure_ascii=False))
if not passed:raise SystemExit(1)
