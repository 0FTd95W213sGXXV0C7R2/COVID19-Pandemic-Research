#!/usr/bin/env python3
"""FY2017 national compulsory school primary source exhaustiveness and SHA audit.

Direct Kyoto Prefecture owner-grade original 2017 table 19-21 plus Fukui
University school grade original. All 9 direct grade sums are checked against
separately published MEXT school census all/public rows as corroboration.
"""
import hashlib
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
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2017"
OUT=BASE/"c01_fy2017_national_two_school_direct_original_grade_sha_audit_20261201.json"
DOC=ROOT/"docs/C01_FY2017_NATIONAL_TWO_SCHOOL_DIRECT_ORIGINAL_GRADES_20261201.md"
def read(name):
    return json.loads((BASE/name).read_text(encoding="utf-8"))
kyoto=read("c01_fy2017_kyoto_prefecture_yearbook_19_21_original_xlsx_discovery_20261201.json")
fukui=read("c01_fy2017_2021_fukui_university_national_compulsory_grade_primary_pdf_20261201.json")
census=read("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
scope=read("c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json")
mext=read("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
source_ids=read("c01_fy2017_2021_school_basic_exact_individual_source_ids_20261201.json")
secondary=read("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
gate=read("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v9_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def test(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def verified_sha(path,sha):
    p=ROOT/path
    return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==sha
def parsed_cells(path):
    ns={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    records=[]
    with zipfile.ZipFile(path) as z:
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            t=ET.fromstring(z.read("xl/sharedStrings.xml"))
            for item in t.findall("x:si",ns):
                strings.append("".join(w.text or "" for w in item.findall(".//x:t",ns)))
        for filename in sorted(x for x in z.namelist() if re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml",x)):
            root=ET.fromstring(z.read(filename));cells={}
            for c in root.findall(".//x:sheetData/x:row/x:c",ns):
                ref=c.attrib.get("r");celltype=c.attrib.get("t");v=c.find("x:v",ns)
                if celltype=="inlineStr":
                    value="".join(w.text or "" for w in c.findall(".//x:is/x:t",ns))
                elif v is not None and v.text is not None:
                    value=strings[int(v.text)] if celltype=="s" else v.text
                else:continue
                cells[ref]=value
            records.append({"sheet_xml":filename,"cells":cells})
    return records

kyoto_path=ROOT/kyoto["archive_path"]
test(kyoto["passed_archive"] is True and kyoto["sha256"] is not None,
     "Kyoto 2017 statistical yearbook original archive is not verified")
test(verified_sha(kyoto["archive_path"],kyoto["sha256"]),
     "Kyoto original XLSX SHA changed")
kyoto_row={}
if kyoto_path.is_file():
    sheets=parsed_cells(kyoto_path)
    test(len(sheets)==1,"Kyoto original expected one worksheet")
    if sheets:
        cells=sheets[0]["cells"]
        test("国立" in str(cells.get("C9","")) and "862"==cells.get("E9"),"Kyoto original owner label or school total altered")
        for grade in range(9):
            first=chr(ord("H")+grade*2)
            # H,I; J,K; L,M... up to X,Y
            cols=("H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y")
            male,female=cols[grade*2:grade*2+2]
            kyoto_row[str(grade+1)]={"male_cell":male+"9","female_cell":female+"9",
                                  "male":int(cells[male+"9"]),"female":int(cells[female+"9"]),
                                  "total":int(cells[male+"9"])+int(cells[female+"9"])}
        test(sum(x["total"] for x in kyoto_row.values())==862,"Kyoto 9 direct grade total mismatch")
else:test(False,"Kyoto XLSX missing")

f=next(r for r in fukui["rows"] if r["fiscal_year"]==2017)
original_url=f["source_url"].split("#",1)[0]
fukui_entry={"source":original_url,"school":"福井大学教育学部附属義務教育学校",
             "pdf_sha256":None,"pdf_bytes":None,"pdf_page_index":17,"grade_cells":f["grade_1_through_9"],
             "verification_status":"HOLD","error":None}
try:
    req=urllib.request.Request(original_url,headers={"User-Agent":"C01-PrimaryOriginalAudit/1.0"})
    with urllib.request.urlopen(req,timeout=24,context=ssl.create_default_context()) as resp:
        data=resp.read(17*1024*1024+1)
    test(0<len(data)<=17*1024*1024 and data.startswith(b"%PDF"),"Fukui PDF invalid or oversized")
    doc=pymupdf.open(stream=data,filetype="pdf")
    test(len(doc)>17,"Fukui official PDF missing source page")
    text=unicodedata.normalize("NFKC",doc[17].get_text("text",sort=True))
    test("教育学部附属義務教育学校" in text or "附属義務教育学校" in text,
         "Fukui institutional source title not native readable")
    values=[int(s) for s in re.findall(r"(?<![0-9])[0-9]{1,4}(?![0-9])",text)]
    expected=f["grade_1_through_9"]+[f["printed_total"]]
    found=any(values[i:i+len(expected)]==expected for i in range(max(0,len(values)-len(expected)+1)))
    test(found,"Fukui 2017 native printed direct grades and total did not match")
    if not found:raise ValueError("Fukui source native grade sequence could not be independently verified")
    RAW.mkdir(parents=True,exist_ok=True)
    raw_path=RAW/"2017_fukui_university_original.pdf"
    raw_path.write_bytes(data)
    fukui_entry.update({"pdf_sha256":hashlib.sha256(data).hexdigest(),"pdf_bytes":len(data),
                        "archive_path":str(raw_path.relative_to(ROOT)),
                        "verification_status":"PASS_SHA256_NATIVE_NINE_GRADE_AND_TOTAL"})
except Exception as exc:
    fukui_entry["error"]=str(exc)
    errors.append("Fukui original archive: "+str(exc))

all2017=next(x for x in scope["comparisons"] if x["year"]==2017 and x["owner"]=="all")
public2017=next(x for x in scope["comparisons"] if x["year"]==2017 and x["owner"]=="public")
nine=[]
if len(kyoto_row)==9:
    for i in range(9):
        fval=f["grade_1_through_9"][i]
        kyval=kyoto_row[str(i+1)]["total"]
        resid=all2017["nine_grade_source_cells"][i]["total"]-public2017["nine_grade_source_cells"][i]["total"]
        test(fval+kyval==resid,f"2017 national directly published two school grade {i+1} differs from school basic survey")
        nine.append({"grade":i+1,"Kyoto_prefecture_owner_direct":kyval,"Fukui_university_owner_direct":fval,
                     "national_two_school_sum":kyval+fval,"published_all_minus_public_arithmetic_corrob":resid,
                     "Kyoto_original_row9_cells":kyoto_row[str(i+1)]})
test(sum(x["national_two_school_sum"] for x in nine)==1620,"2017 national census total 1620")
test(mext["source_years"]["2017"]["national"]==1620,"MEXT 2017 national owner total changed")
test(census["years"][0]["owner_school_count"]["national"]==2,
     "2017 total national compulsory schools should equal two")

for typ,count in (("elementary",37916),("junior_high",30101)):
    entry=next(x for x in source_ids["entries"] if x["fiscal_year"]==2017 and x["school"]==typ)
    test(verified_sha(entry["archive_path"],entry["original_sha256"]),
         "2017 original table48/75 archived file changed: "+typ)
    if (ROOT/entry["archive_path"]).is_file():
        original=parsed_cells(ROOT/entry["archive_path"])
        test(any(s["cells"].get("F9")==str(count) for s in original),
             "2017 national school-only original F9 value missing: "+typ)

entry=next(x for x in secondary["sources"] if x["year"]==2017)
test(verified_sha(entry["archive_path"],entry["original_sha256"]),"2017 original table181 SHA changed")
test(entry["sheets"][0]["first12"]["W9"]=="1458","2017 national table181 original W9 1458 changed")
early=sum(x["national_two_school_sum"] for x in nine[:6])
late=sum(x["national_two_school_sum"] for x in nine[6:])
test(early==981 and late==639,"2017 national original stages should be 981 and 639")
test(37916+early==38897,"2017 national elementary C01 denominator mismatch")
test(30101+late+1458==32198,"2017 national junior C01 denominator mismatch")
test(gate["direct_independent_school_stage_source_cases"]==46 and gate["independent_school_stage_source_holds"]==18,
     "v9 source gate baseline changed")
passed=not errors and fukui_entry["verification_status"].startswith("PASS")
obj={"schema":"c01_fy2017_complete_two_national_school_9grade_original_sha_reconciliation_v1",
     "recorded_at_jst":now,"source_kyoto_xlsx":{"path":kyoto["archive_path"],"sha256":kyoto["sha256"],
     "direct_owner_grade_sheet_xml":"xl/worksheets/sheet1.xml","owner_row":"C9:E9",
     "all_nine_grades_source_cells":"H9:Y9"},
     "source_fukui_pdf":fukui_entry,"grade_comparisons":nine,
     "national_all_nine_grade_total":sum(x["national_two_school_sum"] for x in nine),
     "national_early_stage_original":early,"national_late_stage_original":late,
     "national_school_count_direct_original":2,"original_national_school_type_48_75":True,
     "original_secondary_school_table181_W9":1458,
     "checks_total":checks,"errors":errors,"passed":passed,
     "global_coverage_new_direct_eligible":2 if passed else 0,
     "global_coverage_migration": "NOT_CHANGED_IN_THIS_SOURCE_ARCHIVE_WORKFLOW",
     "analysis_status":"HOLD_NONATTENDANCE_RATE_TRENDS_AND_CAUSAL"}
OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2017 national two compulsory schools original source reconciliation","",
       "Recorded JST: "+now,f"Checks: {checks}; errors: {len(errors)}; PASSED: {passed}",
       "","Kyoto Prefecture 2017 school basic statistics yearbook table19-21 publishes national ownership row9, each grade male/female.",
       "Fukui University 2017 original PDF directly publishes each 1-9 grade and whole-school total.",
       "Two source schools exhaust FY2017 national compulsory schools according to original table95.",
       "","| Grade | Kyoto Pref direct | Fukui University direct | Two-school source sum | All - Public corroboration |",
       "|---|---:|---:|---:|---:|"]
for row in nine:
    lines.append(f'| {row["grade"]} | {row["Kyoto_prefecture_owner_direct"]} | {row["Fukui_university_owner_direct"]} | {row["national_two_school_sum"]} | {row["published_all_minus_public_arithmetic_corrob"]} |')
lines+=["",f"Stages: elementary {early}; junior {late}; whole school {early+late}.",
        "Kyoto original XLSX SHA256: "+str(kyoto["sha256"]),
        "Fukui original PDF SHA256: "+str(fukui_entry["pdf_sha256"]),
        "Full 2017 national C01 stage denominators: elementary 38,897; junior high 32,198.",
        "Existing global gate v9 remains 46/64 direct and 18 HOLD until separately validated migration.",
        "No rates, cross-year comparison, causal analysis permitted."]
if errors:lines+=["","Errors"]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"passed":passed,"checks":checks,"errors":errors,
                  "early":early,"late":late,"sha":fukui_entry["pdf_sha256"]},ensure_ascii=False))
if not passed:raise SystemExit(1)
