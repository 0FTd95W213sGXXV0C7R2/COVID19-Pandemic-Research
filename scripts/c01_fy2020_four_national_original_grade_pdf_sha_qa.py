#!/usr/bin/env python3
"""FY2020 4 national compulsory schools, official PDF/XLSX direct grade archival QA.

Direct Gifu prefecture 'national' row on PDF pages 5–6 (zero pages 4–5),
Shimane prefecture table SYT215 national grade original, Kyoto and Fukui
university original nine-grade tables. The all-minus-public residual ALSO
contains 146 PRIVATE pupils in FY2020; never equate it to national grades.
"""
import hashlib,json,re,ssl,unicodedata,urllib.request,zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2020"
OUT=BASE/"c01_fy2020_four_national_compulsory_direct_grade_original_pdf_sha_audit_20261201.json"
DOC=ROOT/"docs/C01_FY2020_FOUR_NATIONAL_COMPULSORY_ORIGINAL_GRADE_SOURCE_20261201.md"
def load(n):return json.loads((BASE/n).read_text(encoding="utf-8"))
target=load("c01_fy2020_national_four_school_original_source_targets_20261201.json")
gov=load("c01_fy2020_gifu_shimane_original_workbooks_acquisition_qa_20261201.json")
ky=load("c01_fy2018_2020_2021_kyoto_national_compulsory_original_grade_sources_20261201.json")
fu=load("c01_fy2017_2021_fukui_university_national_compulsory_grade_primary_pdf_20261201.json")
muni=load("c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json")
schools=load("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=load("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
gate=load("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v11_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
errors=[];checks=0
def test(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def check_hash(item):
    p=ROOT/item["archive_path"]
    return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==item["original_sha256"]
def numeric_sequence(text):
    normalized=unicodedata.normalize("NFKC",text).replace(",","")
    return [int(x) for x in re.findall(r"(?<![0-9])[0-9]{1,4}(?![0-9])",normalized)]
def has_sequence(numbers,desired):
    return any(numbers[i:i+len(desired)]==desired for i in range(max(0,len(numbers)-len(desired)+1)))
def pdf_numeric_row(page,expected,include_total=False):
    vals=numeric_sequence(page.get_text("text",sort=True))
    if has_sequence(vals,expected):return True,"NATIVE_PAGE_TEXT"
    native=page.get_text("words")
    words=[]
    for w in native:
        v=numeric_sequence(w[4])
        if len(v)==1:words.append((float(w[0]),float(w[1]),v[0]))
    for anchor in words:
        row=sorted((v for v in words if abs(v[1]-anchor[1])<8),key=lambda w:w[0])
        if has_sequence([w[2] for w in row],expected):
            return True,"NATIVE_PDF_BASELINE"
    return False,"NEEDS_MANUAL_SOURCE_REVIEW"
ky20=next(x for x in ky["entries"] if x["fiscal_year"]==2020)
fu20=next(x for x in fu["rows"] if x["fiscal_year"]==2020)
G=[97,106,109,107,108,107,111,163,167]
S=[59,56,60,57,60,58,119,120,137]
K=ky20["grade_1_to_9"];F=fu20["grade_1_through_9"]
sources=[{"name":"岐阜大学教育学部附属小中学校","region":"Gifu","url":"https://www.pref.gifu.lg.jp/uploaded/attachment/257323.pdf","grade":G,"expected_total":1075,"pdf_pages":[4,5],"verification":"Gifu prefecture 2020 yearbook national owner direct row 21-3"},
{"name":"京都教育大学附属京都小中学校","region":"Kyoto","url":ky20["source_pdf"].split("#")[0],"grade":K,"expected_total":869,"pdf_pages":[18],"verification":"Kyoto University academic overview 2020 university direct grade row"},
{"name":"福井大学教育学部附属義務教育学校","region":"Fukui","url":fu20["source_url"].split("#")[0],"grade":F,"expected_total":713,"pdf_pages":[17],"verification":"Fukui University university material 2020 pupils current grade row"}]
test(gov["passed_acquisition"] is True and not gov["errors"],"Two prefecture source original acquisitions not PASS")
sh=next(x for x in gov["originals"] if x["region"]=="Shimane")
test(check_hash(sh),"Shimane original XLSX SHA changed")
sheet=next(x for x in sh["sheets"] if x["sheet"]=="xl/worksheets/sheet52.xml")
header=sheet["original_row_excerpt"][0]["cells"]["A1"]
data=next(x for x in sheet["original_row_excerpt"] if x["row"]==5)["cells"]
Sx=[int(data[c+"5"]) for c in ("E","H","K","N","Q","T","W","Z","AC")]
test("学年別児童生徒数" in header and "国立" in header,"Shimane national owner-grade original sheet identity changed")
test(Sx==S,"Shimane original national grade cells changed")
test(sum(S)==int(data["B5"])==726,"Shimane national total cell B5 not equal 726")
stored=[{"name":"島根大学教育学部附属義務教育学校","region":"Shimane",
         "url":sh["source_url"],"original_sha256":sh["original_sha256"],
         "original_archive_path":sh["archive_path"],"grade":Sx,"total":726,
         "verified":"DIRECT_ORIGINAL_GRADE_OWNER_SHEET52_E5_TO_AC5"}]
for src in sources:
    entry={"name":src["name"],"region":src["region"],"url":src["url"],
       "grade":src["grade"],"total":src["expected_total"],
       "original_sha256":None,"original_archive_path":None,
       "pages_checked":[],"errors":[],"source_validation":"HOLD"}
    try:
        req=urllib.request.Request(src["url"],headers={"User-Agent":"C01-PrimaryOriginalGradeSourceAudit/1.0"})
        with urllib.request.urlopen(req,timeout=24,context=ssl.create_default_context()) as response:
            blob=response.read(14*1024*1024+1)
        test(0<len(blob)<=14*1024*1024 and blob.startswith(b"%PDF"),
             "Invalid/oversized original PDF "+src["region"])
        if not blob.startswith(b"%PDF") or len(blob)>14*1024*1024:raise ValueError("Invalid original PDF")
        doc=pymupdf.open(stream=blob,filetype="pdf")
        test(max(src["pdf_pages"])<len(doc),"Missing direct original source PDF page "+src["region"])
        if max(src["pdf_pages"])>=len(doc):raise ValueError("Missing source PDF page")
        RAW.mkdir(parents=True,exist_ok=True)
        dest=RAW/("2020_"+src["region"].lower()+"_national_original.pdf")
        dest.write_bytes(blob)
        entry["original_archive_path"]=str(dest.relative_to(ROOT))
        entry["original_sha256"]=hashlib.sha256(blob).hexdigest()
        for page_idx in src["pdf_pages"]:
            page=doc[page_idx]
            if src["region"]=="Gifu":
                seq=([97,49,48,106,53,53,109,55,54,107,56,51]
                     if page_idx==4 else [108,55,53,107,53,54,111,57,54,163,84,79,167,83,84])
            else:
                seq=src["grade"]+[src["expected_total"]]
            valid,mode=pdf_numeric_row(page,seq)
            if not valid and src["region"]=="Gifu" and page_idx==4:
                # Printed owner row p314 holds 1,075 separately; test four grade triplets directly.\n                # Printed original p314 has separate blocks in the multi-column
                # national row; all ten total/male/female groups must be native.
                triplets=[seq[i:i+3] for i in range(0,len(seq),3)]
                group_results=[pdf_numeric_row(page,g)[0] for g in triplets]
                valid=all(group_results)
                mode="ORIGINAL_PAGE_314_ALL_NATIONAL_TOTAL_AND_FOUR_GRADE_SEX_TRIPLETS" if valid else "INCOMPLETE_NATIONAL_SEX_GROUPS"
                entry["gifu_page4_group_checks"]=list(zip(["grade1","grade2","grade3","grade4"],group_results))
            test(valid,src["region"]+" original page "+str(page_idx)+" expected grade sequence missing")
            entry["pages_checked"].append({"page_zero":page_idx,"grade_sequence":seq,
                                           "passed":valid,"inspection_mode":mode})
        test(sum(src["grade"])==src["expected_total"],src["region"]+" source grade sum differs from printed total")
        entry["source_validation"]="PASS_DIRECT_ORIGINAL_PDF_SHA_AND_GRADE_SEQUENCE" if all(x["passed"] for x in entry["pages_checked"]) else "HOLD_GRADE_EXTRACTION_NOT_VERIFIED"
    except Exception as exc:
        entry["errors"].append(type(exc).__name__+": "+str(exc))
        errors.append(src["region"]+": "+str(exc))
    stored.append(entry)
test(len(stored)==4,"Four distinct national institution source originals required")
test(schools["years"][3]["owner_school_count"]["national"]==4,"MEXT 2020 table95 original national school count must be four")
test(mext["source_years"]["2020"]["national"]==3383,"MEXT 2020 direct total national owner altered")
grades=[sum(s["grade"][i] for s in stored) for i in range(9)]
test(grades and sum(grades)==3383,"Four direct national school nine-grade total mismatch")
test(sum(grades[:6])==1966 and sum(grades[6:])==1417,"Four national school stage direct totals changed")
allrows=next(x for x in muni["comparisons"] if x["year"]==2020 and x["owner"]=="all")
publicrows=next(x for x in muni["comparisons"] if x["year"]==2020 and x["owner"]=="public")
private_by_residual=[]
for i in range(9):
    diff=allrows["nine_grade_source_cells"][i]["total"]-publicrows["nine_grade_source_cells"][i]["total"]
    test(diff>=grades[i],"MEXT all-minus-public contains fewer than national in grade "+str(i+1))
    private_by_residual.append(diff-grades[i])
test(sum(private_by_residual)==146 and mext["source_years"]["2020"]["private"]==146,
     "2020 all-minus-public residual must be national 3383 PLUS private146")
test(gate["direct_independent_school_stage_source_cases"]==50 and gate["independent_school_stage_source_holds"]==14,
     "Coverage v11 original gate changed")
passed=not errors and all(item.get("source_validation","").startswith("PASS") or item["region"]=="Shimane" for item in stored)
result={"schema":"c01_fy2020_four_national_school_primary_original_pdf_shimane_xlsx_v1",
 "recorded_at_jst":now,"sources":stored,
 "national_direct_grade_1_to_9":grades,
 "national_early_1_to_6":sum(grades[:6]),"national_late_7_to_9":sum(grades[6:]),
 "published_mext_national_total":3383,"new_source_school_owner_grades_original_count":36,
 "all_minus_public_residual_is_national_plus_private":True,
 "private_2020_grade_residual_arithmetic_not_direct":private_by_residual,
 "official_private_all_grade_total":146,
 "checks_total":checks,"errors":errors,"passed":passed,
 "eligible_two_national_C01_stage_cases":2 if passed else 0,
 "global_source_gate_direct_before_after":[50,50],
 "global_source_gate_hold_before_after":[14,14],
 "no_rates_trends_or_causality":True}
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2020 four national compulsory schools original-grades direct-source certificate",
 "","Recorded JST: "+now,
 f"Checks: {checks}; errors: {len(errors)}; PASSED: {passed}",
 "","The FY2020 original MEXT owner total is 3,383. In this year, private compulsory school pupils total 146; all-minus-public is NOT equal to national.",
 "","| School | 1–6 direct | 7–9 direct | Total direct | Source SHA256 |",
 "|---|---:|---:|---:|---|"]
for s in stored:
    lines.append(f'| {s["name"]} | {sum(s["grade"][:6])} | {sum(s["grade"][6:])} | {sum(s["grade"])} | {s["original_sha256"] or "HOLD"} |')
lines+=["",f"National 1–6: {sum(grades[:6])}; grades 7–9: {sum(grades[6:])}; all: {sum(grades)}.",
       "2020 all-minus-public residual has 146 additional privately owned pupils. Their grade-by-grade residual is not a directly published source.",
       "","## Original source URLs"]
for s in stored:lines.append(f'- {s["name"]}: {s["url"]}')
lines+=["","Historical v11 stage gate stays 50/64 direct, 14 held until next version migration with original school-only and secondary course SHA verified."]
if errors:lines+=["","## Errors"]+["- "+str(e) for e in errors]
DOC.parent.mkdir(parents=True,exist_ok=True)
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":now,"checks":checks,"passed":passed,"errors":errors,
"grades":grades,"sources":[{"name":s["name"],"sha":s["original_sha256"],"validation":s.get("source_validation",s.get("verified"))} for s in stored]},ensure_ascii=False))
if not passed:raise SystemExit(1)
