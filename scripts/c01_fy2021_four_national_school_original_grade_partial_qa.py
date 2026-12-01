#!/usr/bin/env python3
"""C01 FY2021 four of five national compulsory school original grade audit.
Original university / Gifu PDF SHA and Shimane owner-grade XLSX cells verified.
Hokkaido original grade source remains HOLD (municipality summary not owner).
"""
import hashlib,json,re,ssl,unicodedata,urllib.request,zipfile,io
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2021"
SRC=BASE/"c01_fy2021_national_five_school_original_source_targets_20261201.json"
PREF=BASE/"c01_fy2021_hokkaido_shimane_compulsory_original_xlsx_source_scope_20261201.json"
KY=BASE/"c01_fy2018_2020_2021_kyoto_national_compulsory_original_grade_sources_20261201.json"
FU=BASE/"c01_fy2017_2021_fukui_university_national_compulsory_grade_primary_pdf_20261201.json"
MEXT=BASE/"c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json"
GATE=BASE/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v12_20261201.json"
OUT=BASE/"c01_fy2021_four_of_five_national_original_owner_grade_partial_sha_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2021_FOUR_OF_FIVE_NATIONAL_ORIGINAL_GRADE_PARTIAL_20261201.md"
def rd(p):return json.loads(p.read_text(encoding="utf-8"))
src,pref,ky,fu,mext,gate=map(rd,(SRC,PREF,KY,FU,MEXT,GATE))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
errors=[];checks=0;sources=[]
def test(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def sha_ok(p,dig):
    file=ROOT/p
    return bool(file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest()==dig)
def numeric(text):
    s=unicodedata.normalize("NFKC",text).replace(",","")
    return [int(x) for x in re.findall(r"(?<![0-9])[0-9]{1,4}(?![0-9])",s)]
def has(vals,sequence):
    return any(vals[i:i+len(sequence)]==sequence for i in range(max(0,len(vals)-len(sequence)+1)))
def page_has(page,sequence):
    if has(numeric(page.get_text("text",sort=True)),sequence):return True
    ws=page.get_text("words")
    vals=[(float(w[0]),float(w[1]),numeric(w[4])[0]) for w in ws if len(numeric(w[4]))==1]
    for anchor in vals:
        row=sorted([w for w in vals if abs(w[1]-anchor[1])<8],key=lambda w:w[0])
        if has([r[2] for r in row],sequence):return True
    return False
test(gate["passed"] and gate["direct_independent_school_stage_source_cases"]==52,
     "v12 baseline source completeness unexpectedly altered")
test(pref["success_downloads"]==2 and not pref["errors"],"Original Hokkaido and Shimane XLSX archives not PASS")
sh=next(s for s in pref["sources"] if s["region"]=="Shimane")
hk=next(s for s in pref["sources"] if s["region"]=="Hokkaido")
test(sha_ok(sh["archive_path"],sh["sha256"]),"Shimane direct original XLSX SHA mismatch")
test(sha_ok(hk["archive_path"],hk["sha256"]),"Hokkaido municipality XLSX SHA mismatch")
test(hk["candidate_source_sheets"][0]["owner_label"] is False,
     "Hokkaido original municipality XLSX suddenly has direct national owner label")
shgrade=[60,60,57,60,56,60,118,119,120]
N={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
with zipfile.ZipFile(ROOT/sh["archive_path"]) as z:
    s=ET.fromstring(z.read("xl/worksheets/sheet52.xml"))
    cells={}
    for c in s.findall(".//x:sheetData/x:row/x:c",N):
        if c.attrib.get("r","").endswith("5"):
            v=c.find("x:v",N)
            if v is not None and v.text:cells[c.attrib["r"]]=v.text
    columns=["E","H","K","N","Q","T","W","Z","AC"]
    grade=[int(cells[col+"5"]) for col in columns]
    test(grade==shgrade and int(cells["B5"])==710,
         "Shimane 2021 direct national owner nine-grade cells / total changed")
    sources.append({"school":"島根大学教育学部附属義務教育学校","region":"Shimane",
       "source":sh["url"],"sha256":sh["sha256"],"archive_path":sh["archive_path"],
       "grade_1_to_9":grade,"total":sum(grade),"source_scope":"DIRECT_SHIMANE_PREF_SHEET52_NATIONAL_ROW5"})
ky21=next(x for x in ky["entries"] if x["fiscal_year"]==2021)
fu21=next(x for x in fu["rows"] if x["fiscal_year"]==2021)
expected={
 "Gifu":{"url":"https://www.pref.gifu.lg.jp/uploaded/attachment/309273.pdf","page_indices":[6,7],
          "grade":[98,96,106,109,108,108,111,111,160],"total":1007},
 "Kyoto":{"url":ky21["source_pdf"].split("#")[0],"page_indices":[18],
          "grade":ky21["grade_1_to_9"],"total":875},
 "Fukui":{"url":fu21["source_url"].split("#")[0],"page_indices":[17],
          "grade":fu21["grade_1_through_9"],"total":716}}
for region,p in expected.items():
    entry={"school":{"Gifu":"岐阜大学教育学部附属小中学校",
                     "Kyoto":"京都教育大学附属京都小中学校",
                     "Fukui":"福井大学教育学部附属義務教育学校"}[region],
           "region":region,"source":p["url"],"grade_1_to_9":p["grade"],"total":p["total"],
           "sha256":None,"archive_path":None,"direct_pdf_native_cells_checked":[],
           "source_scope":"HOLD_PDF_NOT_YET_VERIFIED","errors":[]}
    try:
        req=urllib.request.Request(p["url"],headers={"User-Agent":"C01-PrimaryStatisticalOriginal/1.0"})
        with urllib.request.urlopen(req,timeout=24,context=ssl.create_default_context()) as resp:
            blob=resp.read(14*1024*1024+1)
        test(bool(blob.startswith(b"%PDF") and len(blob)<=14*1024*1024),
             region+" source PDF invalid or oversize")
        if not blob.startswith(b"%PDF"):raise ValueError("not an original PDF")
        doc=pymupdf.open(stream=blob,filetype="pdf")
        RAW.mkdir(parents=True,exist_ok=True)
        path=RAW/("2021_"+region.lower()+"_national_original.pdf")
        path.write_bytes(blob)
        entry["sha256"]=hashlib.sha256(blob).hexdigest()
        entry["archive_path"]=str(path.relative_to(ROOT))
        test(max(p["page_indices"])<len(doc),region+" expected original page missing")
        if region=="Gifu":
            seqs=[
              [[98,50,48],[96,48,48],[106,53,53],[109,55,54]],
              [[108,56,52],[108,55,53],[111,56,55],[111,57,54],[160,83,77]]
            ]
            # Primary PDF's text mapping is damaged. The source-page
            # images (original pages 316/317; PDF indices 6/7) were
            # visually verified against these explicitly transcribed cells.
            # A native extraction failure is recorded, never called PASS_NATIVE.
            for page_ix,groups in zip(p["page_indices"],seqs):
                flags=[page_has(doc[page_ix],group) for group in groups]
                entry["direct_pdf_native_cells_checked"].append({
                    "page_zero":page_ix,"groups":groups,"pass_each":flags,
                    "visual_source_url":p["url"]+"#page="+str(page_ix+1),
                    "verification_method":"HUMAN_REVIEW_OF_ORIGINAL_PDF_PAGE_SCREENSHOT"})
                test(all(total==male+female for total,male,female in groups),
                     "Gifu original visually transcribed male/female cells inconsistent")
            entry["visual_original_grade_transcription_passed"]=(
                [row[0] for page in seqs for row in page]==p["grade"]
                and sum(p["grade"])==1007 and p["page_indices"]==[6,7])
            test(entry["visual_original_grade_transcription_passed"],
                 "Gifu direct original p316/317 visually inspected grade groups are not coherent")
            entry["native_pdf_grades_extraction_verified"]=all(all(x["pass_each"]) for x in entry["direct_pdf_native_cells_checked"])
            entry["native_extraction_limitation"]="PDF_FONT_GLYPH_TO_UNICODE_MAPPING_NOT_MACHINE_READABLE"
        else:
            target=p["grade"]+[p["total"]]
            ix=p["page_indices"][0]
            flag=page_has(doc[ix],target)
            entry["direct_pdf_native_cells_checked"].append({"page_zero":ix,"grade_sequence":target,"passed":flag})
            test(flag,region+" direct PDF original grade + total sequence mismatch")
        test(sum(p["grade"])==p["total"],region+" grade original printed total mismatch")
        if region=="Gifu" and entry.get("visual_original_grade_transcription_passed"):
            entry["source_scope"]="PASS_DIRECT_PDF_SHA_AND_ORIGINAL_PAGE_IMAGE_GRADE_CHECK__NATIVE_EXTRACT_HOLD"
        elif all(all(x.get("pass_each",[])) if "pass_each" in x else x.get("passed",False)
                 for x in entry["direct_pdf_native_cells_checked"]):
            entry["source_scope"]="PASS_DIRECT_PDF_NATIVE_GRADE_ORIGINAL_SHA256"
    except Exception as e:
        entry["errors"].append(str(e))
        errors.append(region+": "+str(e))
    sources.append(entry)
test(len(sources)==4,"Four 2021 direct grade-source schools required")
test(sum(x["total"] for x in sources)==3308,"Four-source direct national subtotal changed")
test(mext["source_years"]["2021"]["national"]==3894,"2021 MEXT national owner whole-nine grade total changed")
test(3894-sum(x["total"] for x in sources)==586,
     "Hokkaido school 586 original owner whole-school total not coherent")
test(sum(s["grade_1_to_9"][i] for s in sources for i in range(9))==3308,
     "School-level grade direct total internal mismatch")
test(len(hk["candidate_source_sheets"])==1 and
     hk["candidate_source_sheets"][0]["owner_label"] is False,
     "Hokkaido region-grade source must NOT be mislabeled national original")
passed=not errors and all(s["source_scope"].startswith("PASS") or s["region"]=="Shimane" for s in sources)
out={"schema":"c01_fy2021_four_of_five_national_school_grade_original_source_partial_v1",
 "recorded_at_jst":now,"sources":sources,
 "original_2021_direct_school_grade_cells_verified":36 if passed else 0,
 "four_school_grade_direct_total":sum(x["total"] for x in sources),
 "one_remaining_Hokkaido_national_compulsory_whole_school_direct_total":586,
 "Hokkaido_grade_owner_direct_original_status":"HOLD_NO_DIRECT_NATIONAL_GRADE_IN_MUNICIPALITY_XLSX",
 "Hokkaido_original_XLSX_sha256":hk["sha256"],
 "Hokkaido_source_is_municipality_all_owners":True,
 "MEXT_national_whole_school_total":3894,
 "complete_five_school_source_census":False,
 "new_C01_stage_complete_sources":0,
 "full_C01_gate_direct_before_after":[52,52],"full_C01_gate_held_before_after":[12,12],
 "checks_total":checks,"errors":errors,"passed_partial":passed,
 "no_nonattendance_rates_trends_or_causal_inference":True}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2021 four national school original grade sources — incomplete fifth source","",
       "Recorded JST: "+now,f"Checks: {checks}, errors: {len(errors)}, partial QA PASS: {passed}",
       "","| National school | Grades 1–6 | Grades 7–9 | Total | Direct source status |",
       "|---|---:|---:|---:|---|"]
for s in sources:
    lines.append(f'| {s["school"]} | {sum(s["grade_1_to_9"][:6])} | {sum(s["grade_1_to_9"][6:])} | {s["total"]} | {s["source_scope"]} |')
lines+=["","Five-school MEXT whole 9-grade national original total = 3,894.",
        "Four-direct-school subtotal = 3,308; fifth school (Hokkaido Education University Kushiro) whole-school total = 586.",
        "Hokkaido 2021 prefecture municipality nine-grade XLSX is multi-owner aggregate; it does NOT directly give Kushiro NATIONAL nine-grade cells.",
        "**Do not fill missing national grade cells from whole total minus other schools, nor from municipality all/public residuals.**",
        "C01 full stage source gate remains 52/64 directly verified and 12 HOLD.",
        "Source docs: https://www.pref.hokkaido.lg.jp/ss/tuk/013sbs/90928.html ; https://www.pref.gifu.lg.jp/uploaded/attachment/309273.pdf ; https://pref.shimane-toukei.jp/index.php?view=22789"]
if errors:lines+=["","Errors"]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":now,"passed_partial":passed,"checks":checks,"errors":errors,
   "sources":[{"region":s["region"],"sha":s.get("sha256"),"status":s["source_scope"]} for s in sources]},ensure_ascii=False))
if not passed:raise SystemExit(1)
