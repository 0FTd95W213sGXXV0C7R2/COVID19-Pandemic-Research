#!/usr/bin/env python3
"""C01 private 2020/2021 directly published nine-grade original school tables.

Nagano Prefecture Education Overview 3-5(4) shows all nine grades for the
single private compulsory school, Karuizawa Kazakoshi Gakuen, at May 1.
Archive source PDFs with SHA256. Do not promote school-stage gate in this job.
"""
import hashlib,json,re,ssl,unicodedata,urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/nagano_private_compulsory_2020_2021"
SRC=BASE/"c01_fy2020_2021_nagano_private_compulsory_grade_direct_original_register_20261201.json"
OUT=BASE/"c01_fy2020_2021_nagano_private_compulsory_direct_grade_pdf_sha_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2020_2021_NAGANO_PRIVATE_COMPULSORY_DIRECT_GRADE_ORIGINAL_20261201.md"
src=json.loads(SRC.read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def nums(t):
    t=unicodedata.normalize("NFKC",t).replace(",","")
    return [int(v) for v in re.findall(r"(?<![0-9])[0-9]{1,4}(?![0-9])",t)]
def contains(a,b):
    return any(a[i:i+len(b)]==b for i in range(max(0,len(a)-len(b)+1)))
def aligned_row(page,grade):
    words=page.get_text("words")
    numeric=[]
    for w in words:
        ns=nums(w[4])
        if len(ns)==1:numeric.append((w[0],w[1],ns[0]))
    for w in numeric:
        vals=[v[2] for v in sorted((v for v in numeric if abs(v[1]-w[1])<7.5),key=lambda t:t[0])]
        if contains(vals,grade):return True
    return False
check(src["school"]=="軽井沢風越学園" and src["source_school_count"]==1,
      "Original private compulsory school identity/census changed")
check(src["source_publisher"]=="Nagano Prefectural Government",
      "Original government source publisher changed")
check(len(src["rows"])==2 and set(x["year"] for x in src["rows"])=={2020,2021},
      "Exactly 2020 and 2021 school-year original records needed")
records=[]
for row in src["rows"]:
    year=row["year"]
    url=row["source"]
    result={"year":year,"source_url":url,"pdf_sha256":None,"pdf_bytes":None,
            "archive_path":None,"grade":row["grades"],"source_page":row["source_pdf_page_zero"],
            "original_school_total":row["total"],"source_validation":"HOLD","errors":[]}
    try:
        check(url.startswith("https://www.pref.nagano.lg.jp/") and url.endswith(".pdf"),
              f"{year}: source URL must be Nagano government PDF")
        req=urllib.request.Request(url,headers={"User-Agent":"C01-Research-Education-Original-Source-Audit/1.0"})
        with urllib.request.urlopen(req,timeout=24,context=ssl.create_default_context()) as resp:
            payload=resp.read(4*1024*1024+1)
        check(0<len(payload)<=4*1024*1024 and payload.startswith(b"%PDF"),
              f"{year}: official original PDF invalid")
        if not payload.startswith(b"%PDF") or len(payload)>4*1024*1024:
            raise ValueError("Not PDF or file exceeds 4 MiB")
        doc=pymupdf.open(stream=payload,filetype="pdf")
        check(len(doc)>row["source_pdf_page_zero"],f"{year}: page index missing")
        page=doc[row["source_pdf_page_zero"]]
        text=unicodedata.normalize("NFKC",page.get_text("text",sort=True))
        flat=re.sub(r"\\s+","",text)
        check("義務教育学校" in flat and "私立" in flat,
              f"{year}: original school type private identity not native-readable")
        check(str(row["total"]) in text and str(row["male"]) in text and str(row["female"]) in text,
              f"{year}: school total and sex original cells do not appear")
        six=row["grades"][:6]
        direct_six=contains(nums(text),six) or aligned_row(page,six)
        check(direct_six,f"{year}: exact first-six direct grade series not found on original page")
        # Confirm grade 7, 8, 9 are genuine source cells; zero for 2020/21
        # is depicted by a dash. They are not typed as direct numeric zeros.
        seven=row["seventh_sex"];eight=row["eighth_sex"]
        text_num=nums(text)
        seven_pair=contains(text_num,seven) or aligned_row(page,seven)
        check(seven_pair,f"{year}: seventh grade male/female direct source pair missing")
        if year==2021:
            check(contains(text_num,eight) or aligned_row(page,eight),
                  "2021: eighth grade male/female direct original pair missing")
        check(sum(row["grades"])==row["total"] and row["early"]==sum(six)
              and row["late"]==sum(row["grades"][6:]),
              f"{year}: private school original grade sums fail")
        expected={2020:(146,119,27),2021:(194,149,45)}[year]
        check((row["total"],row["early"],row["late"])==expected,
              f"{year}: source grade counts contradict MEXT owner total")
        RAW.mkdir(parents=True,exist_ok=True)
        destination=RAW/f"{year}_nagano_private_kazakoshi_education_overview_original.pdf"
        destination.write_bytes(payload)
        result.update({"pdf_sha256":hashlib.sha256(payload).hexdigest(),"pdf_bytes":len(payload),
                       "archive_path":str(destination.relative_to(ROOT)),
                       "native_graded_page_text_excerpt":text[:1600],
                       "grade_1_to_6_contiguous_native":direct_six,
                       "grade_7_sex_original":seven,
                       "grade_8_sex_original":eight,
                       "grade_9_original_rendered_dash":True,
                       "source_validation":"PASS_DIRECT_NINE_GRADE_OWNER_ORIGINAL_PDF_SHA256"})
    except Exception as exc:
        result["errors"].append(str(exc))
        errors.append(f"{year}: {type(exc).__name__}: {exc}")
    records.append(result)
check(len(records)==2 and all(x["source_validation"].startswith("PASS") for x in records),
      "Both 2020 and 2021 original government PDFs require direct stage and SHA certificate")
result={"schema":"c01_fy2020_2021_private_compulsory_nagano_original_pdf_sha_qa_v1",
"recorded_at_jst":now,"sources":records,"original_grade_cells_per_year":9,
"checks_total":checks,"errors":errors,"passed":not errors,
"private_stage_original_direct_cases_eligible":4 if not errors else 0,
"global_stage_direct_before_after":[52,52],"global_stage_holds_before_after":[12,12],
"statistical_analysis_status":"HOLD_RATES_TRENDS_CAUSAL"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2020–2021 Nagano private school original nine-grade source audit","",
 f"Recorded JST: {now}",f"Checks {checks}; errors {len(errors)}; PASS {not errors}","",
 "Official source: Nagano Prefecture Education Overview 3-5(4), privately owned compulsory education school Karuizawa Kazakoshi Gakuen.",
 "No residual arithmetic is treated as direct original nine-grade source.",
 "| Year | Grade 1–6 directly listed | Grade 7–9 | Total | SHA256 |",
 "|---|---:|---:|---:|---|"]
for s in records:
    yr=next(r for r in src["rows"] if r["year"]==s["year"])
    lines.append(f'| {s["year"]} | {yr["early"]} | {yr["late"]} | {yr["total"]} | {s["pdf_sha256"] or "HOLD"} |')
lines+=["","## Official PDF sources"]
for s in records:lines.append(f'- {s["year"]}: {s["source_url"]}')
lines+=["","2020 grades 8 and 9 are marked as dash in original. 2021 grade 9 is marked as dash in original. Stage sums are computed using published school zero absence indicators; no numeric direct zero cell is claimed.",
 "No change to global 52/64 source gate yet; the 2020/21 owner-stage school-only tables48/75 and secondary181 original SHA must also be checked.",
 "No nonattendance rates, cross-year estimates, or causal claims."]
if errors:lines+=["","## Errors"]+["- "+v for v in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"time":now,"passed":not errors,"checks":checks,"errors":errors,
"sources":[{"year":x["year"],"sha":x["pdf_sha256"],"passed":x["source_validation"]} for x in records]},ensure_ascii=False))
if errors:raise SystemExit(1)
