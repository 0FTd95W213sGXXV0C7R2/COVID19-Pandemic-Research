#!/usr/bin/env python3
"""FY2018 Kyoto/Fukui university primary-PDF acquisition and original-grade verification.

Fail closed: only mark integrity PASS if BOTH official PDFs are downloaded,
SHA256 hashed, and their native PDF text (without OCR) independently includes
the nine published grade enrolments and school totals. No C01 64-case promotion.
"""
import hashlib
import json
import re
import ssl
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
SRC=META/"c01_fy2018_national_two_university_grade_direct_source_reconciliation_20261201.json"
OUT=META/"c01_fy2018_two_university_original_pdf_sha256_archive_20261201.json"
DOC=ROOT/"docs/C01_FY2018_TWO_UNIVERSITY_ORIGINAL_PDF_SHA256_ARCHIVE_20261201.md"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2018"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
reg=json.loads(SRC.read_text(encoding="utf-8"))
sources=reg["school_census"]["school_sources"]
RESULT={"schema":"c01_fy2018_two_university_original_pdf_sha256_integrity_v1","recorded_at_jst":now,
        "fiscal_year":2018,"original_school_sources":[],
        "checks_total":0,"errors":[],"passed":False,"coverage_promotion":False,
        "full_stage_direct_before_after":[44,44],"full_stage_holds_before_after":[20,20],
        "analysis_status":"HOLD_NONATTENDANCE_RATE_CROSSYEAR_CAUSAL"}

def test(ok,msg):
    RESULT["checks_total"]+=1
    if not ok:RESULT["errors"].append(msg)

def native_text(data):
    try:
        import fitz
        doc=fitz.open(stream=data,filetype="pdf")
        pages=[p.get_text("text",sort=True) for p in doc]
        return pages,len(doc)
    except Exception as exc:
        raise ValueError("Native PDF text extraction failed: "+str(exc)) from exc

for index,source in enumerate(sources):
    url=source["source"].split("#",1)[0]
    name="2018_kyoto_education_university_original.pdf" if "kyokyo" in url else "2018_fukui_university_original.pdf"
    entry={"institution":source["name"],"url":url,"grade_source":source["grade_cells"],
           "school_total":source["total"],"archive_path":str((RAW/name).relative_to(ROOT)),
           "sha256":None,"bytes":None,"pages":None,"source_text_grade_verification":"NOT_VERIFIED",
           "status":"HOLD","errors":[]}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"C01-SourceAudit/1.0 (research provenance)"})
        with urllib.request.urlopen(req,timeout=25,context=ssl.create_default_context()) as response:
            data=response.read(15*1024*1024+1)
        test(0 < len(data) <= 15*1024*1024 and data[:4]==b"%PDF","Invalid/oversized official PDF "+name)
        if not 0 < len(data) <= 15*1024*1024 or data[:4]!=b"%PDF":
            raise ValueError("Original PDF header or byte-size guard failed")
        pages,pagecount=native_text(data)
        entry["pages"]=pagecount
        # Find native page containing grade values with a deterministic local scan;
        # only text matching the exact grade series is accepted, without OCR.
        expected=source["grade_cells"]
        def has_sequence(text):
            numbers=[int(x.replace(",","")) for x in re.findall(r"(?<![0-9])[0-9][0-9,]*(?![0-9])",text)]
            return any(numbers[i:i+9]==expected for i in range(max(0,len(numbers)-8)))
        candidates=[i for i,txt in enumerate(pages) if has_sequence(txt)]
        entry["candidate_pages_zero_index"]=candidates
        entry["native_page18_numeric_excerpt"] = re.findall(r"[0-9][0-9,]*", pages[18] if len(pages)>18 else pages[-1])[:180]
        entry["native_page17_numeric_excerpt"] = re.findall(r"[0-9][0-9,]*", pages[17] if len(pages)>17 else pages[-1])[:180]
        verify=(len(candidates)>0)
        test(verify,"Exact nine-grade ordered native PDF cells not located: "+name)
        if not verify:raise ValueError("Unable to certify exact grade sequence in native PDF text; needs manual visual source audit")
        RAW.mkdir(parents=True,exist_ok=True)
        (RAW/name).write_bytes(data)
        entry["sha256"]=hashlib.sha256(data).hexdigest()
        entry["bytes"]=len(data)
        entry["source_text_grade_verification"]="EXACT_NINE_GRADE_SEQUENCE_IN_NATIVE_TEXT"
        entry["status"]="PASS_SOURCE_PDF_SHA256_AND_NATIVE_TEXT_9GRADE"
    except Exception as exc:
        entry["errors"].append(str(exc))
        RESULT["errors"].append(entry["institution"]+": "+str(exc))
    RESULT["original_school_sources"].append(entry)

test(len(RESULT["original_school_sources"])==2,"Expected two university original source registrations")
test(all(e["status"]=="PASS_SOURCE_PDF_SHA256_AND_NATIVE_TEXT_9GRADE" for e in RESULT["original_school_sources"]),
     "Both university PDFs must have SHA256 and exact native grade sequence")
test(sum(x["total"] for x in sources)==1602,"Official 2018 national school totals mismatch")
test(reg["passed"] is True and reg["grades_1_to_6_direct"]==983 and reg["grades_7_to_9_direct"]==619,
     "Earlier nine-grade source comparison no longer PASS")
RESULT["passed"]=not RESULT["errors"]
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(RESULT,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# FY2018 national compulsory two official university PDF integrity QA","",
       f"Recorded: {now} JST",f"Checks: {RESULT['checks_total']}; pass: {RESULT['passed']}; errors: {len(RESULT['errors'])}",
       "", "The original PDF files must have both a verified SHA256 and exact nine-grade native-text sequence.",
       "This script intentionally performs no OCR. A native extraction failure leaves source unverified.",
       "The original PDF acquisition result is strictly distinct from the previously verified publication-level arithmetic.",
       ""]
for item in RESULT["original_school_sources"]:
    lines.extend([f"## {item['institution']}",f"- Official original: {item['url']}",
                  f"- Result: {item['status']}",f"- SHA256: {item['sha256'] or 'HOLD'}",
                  f"- Native sequence pages: {item.get('candidate_pages_zero_index',[])}",
                  f"- Archive path: {item['archive_path']}",""])
lines+=["**The 64-case C01 coverage gate remains 44 direct / 20 HOLD.**",
        "Any promotion requires separate national-school identity, source date and all dependent gates audit.",
        "No rates, cross-year estimates or causal analysis."]
if RESULT["errors"]:lines+=["","## Errors"]+["- "+e for e in RESULT["errors"]]
DOC.parent.mkdir(parents=True,exist_ok=True)
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps(RESULT,ensure_ascii=False))
if not RESULT["passed"]:raise SystemExit(1)
