#!/usr/bin/env python3
"""C01 original pre/post COVID-era school-survey instructions discovery and archive.

Uses FY2019 Osaka official school-input manual and any verifiable public FY2023/24
official questionnaires; uses FY2020 original Osaka old/new as direct historical
comparison. Distinguishes respondent rules from published aggregate overview.
"""
import json,hashlib,re,time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urljoin,urlparse
import requests,fitz
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/education/c01/original_survey_instruments_prepost_2017_2024"
META=ROOT/"data/metadata/c01"
DOC=ROOT/"docs/C01_FY2017_2019_2023_2024_SURVEY_FORM_ORIGINAL_SOURCE_GATE_20261202.md"
OUT=META/"c01_fy2017_2019_2023_2024_survey_form_original_source_gate_20261202.json"
RAW.mkdir(parents=True,exist_ok=True)
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
S=requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0 academic-source-audit","Accept":"application/pdf,text/html,*/*"})
records=[];failures=[];checks=0;errors=[]
def check(p,msg):
 global checks
 checks+=1
 if not p:errors.append(msg)
def acquire(y,k,url,landing,need=()):
 try:
  response=S.get(url,timeout=20);response.raise_for_status()
  data=response.content
  if not data.startswith(b"%PDF") or len(data)>10000000:raise ValueError("invalid/or oversized PDF")
  pages=fitz.open(stream=data,filetype="pdf")
  words=[re.sub(r"\s+","",p.get_text("text",sort=True)) for p in pages]
  joined="".join(words)
  digest=hashlib.sha256(data).hexdigest()
  path=RAW/("FY"+str(y)+"_"+k+".pdf")
  path.write_bytes(data)
  found={t:t in joined for t in need}
  for t,v in found.items():check(v,str(y)+"/"+k+" "+t)
  r={"fiscal_year":y,"key":k,"official_pdf_url":url,"official_landing_url":landing,
   "sha256":digest,"source_path":str(path.relative_to(ROOT)),
   "size":len(data),"page_count":len(words),"verified_terms":found,
   "relevant_pages_zero_based":[i for i,t in enumerate(words) if any(x in t for x in ("長期欠席","不登校","課程"))][:20]}
  records.append(r)
  return r
 except Exception as e:
  failures.append({"year":y,"key":k,"official_url":url,"error":str(e)})
  return None
manual="https://www.pref.osaka.lg.jp/documents/25823/monka_manual_31_3825_1.pdf"
a=acquire(2019,"osaka_school_entry_manual",manual,
 "https://www.pref.osaka.lg.jp/o180160/shigaku/syoutyuukou/kakotyousa0110-0303.html",
 ("令和元年度","不登校","基本情報"))
check(a is not None,"FY2019 source-level school input original archived")
if a:
 # The 2019 manual shows 2019/4/1 supplemental basic information; distinguish
 # from original annual long-absence denominator's May1 source.
 a["2019_high_school_2019_04_01_student_count_input"]="MANUAL_BASIC_INFO_FIELD_ONLY_NOT_LONG_ABSENCE_MAY1_DENOMINATOR"
 a["school_grade_long_absence_scope"]="NOT_DETERMINED_FROM_BASIC_INFORMATION_FIELDS"
 a["original_page_3_visual_screenshot_note"]="FY2019 input manual visual page 3 has full-time, part-time, correspondence panels in basic information; these are rasterized and not detectable by native PDF text. Source page was visually reviewed; do not present these as native-text checks."
# Compare exact pre/post change with existing FY2020 form-change source.
old=json.loads((META/"c01_fy2020_2022_original_instrument_source_audit_20261202.json").read_text(encoding="utf-8"))
h=next((z for z in old["records"] if z["key"]=="osaka_2019_2020_form_change"),None)
check(bool(h),"FY2020 official old-to-new comparison exists")
if h:
 p=ROOT/h["archive_path"]
 check(hashlib.sha256(p.read_bytes()).hexdigest()==h["sha256"],"FY2020 old/new original SHA unchanged")
 # Preserve FY2019 direct survey change contrast with FY2020.
# Discover Osaka later-year distribution pages with narrow official requests,
# but never mark survey PDFs verified based on search snippets alone.
landing=[
 "https://www.pref.osaka.lg.jp/o180160/shigaku/syoutyuukou/kakotyousa_.html",
 "https://www.pref.osaka.lg.jp/o180160/shigaku/syoutyuukou/kakotyousa0304-0406.html",
]
discovery=[]
for url in landing:
 try:
  r=S.get(url,timeout=20);r.raise_for_status()
  soup=BeautifulSoup(r.content,"html.parser")
  for tr in soup.select("tr"):
   t=tr.get_text(" ",strip=True)
   if "児童生徒の問題行動・不登校" not in t:continue
   year=2023 if "令和5年度" in t else 2024 if "令和6年度" in t else None
   if year is None:continue
   linkrows=[{"label":a.get_text(" ",strip=True),"url":urljoin(r.url,a.get("href",""))}
             for a in tr.find_all("a",href=True)]
   discovery.append({"year":year,"landing":url,"row_excerpt":t[:400],"linked_files":linkrows})
 except Exception as e:failures.append({"year":None,"key":"later_year_osaka_page","official_url":url,"error":str(e)})
# Alternative FY2023-24 original statistical year-report source footnotes, which
# independently corroborate published reason labels (but are NOT original school form).
official=json.loads((META/"c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").read_text(encoding="utf-8"))
for y in (2017,2018,2019,2023,2024):
 s=next(x for x in official["documents"] if x["fiscal_year"]==y)
 discovery.append({"year":y,"kind":"MEXT_PUBLISHED_RESULT_NOT_SCHOOL_FORM","official_url":s["official_url"],
   "official_pdf_sha256":s["sha256"]})
result={
 "schema":"c01_2017_2019_2023_2024_original_school_survey_provenance_gate_v1",
 "recorded_at_jst":NOW,
 "checks":checks,"errors":errors,"passed_baseline_2019":not errors,
 "archived_original_documents":records,"failed_downloads":failures,
 "survey_landing_discovery":discovery,
 "FY2019_school_form_input_reference":"2019-04-01 high-school enrollment basic information in operator manual; NOT direct long-absence May 1 census",
 "FY2019_2020_source_crossover":"FY2020 official form old/new comparison original SHA verified",
 "FY2017_2018_school_forms":"NOT_VERIFIED_HERE",
 "FY2023_2024_school_forms":"NOT_VERIFIED_HERE",
 "FY2023_2024_published_official_results":"REFERENCE_ONLY_NO_FORM_SUBSTITUTION",
 "FY2017_2024_rates_or_causality":"HOLD"
}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 pre/post FY2017–2019 / FY2023–2024 survey questionnaire source boundaries","",
"Recorded JST: "+NOW,"Checks: "+str(checks)+"; failed: "+str(len(errors)),"",
"## Original form-level documents archived"]
for d in records:lines.append("- "+str(d["fiscal_year"])+": "+d["official_pdf_url"]+" SHA256 "+d["sha256"]+" "+d["source_path"])
lines+=["",
"Important: the FY2019 school INPUT MANUAL's high-school 2019/4/1 enrollment entry is not the annual published long-absence May1 denominator. These fields must never be conflated.",
"FY2020 old/new original questionnaire comparison (already archived) directly documents the 2019-to-2020 wording revision.",
"FY2017–18 historical original respondent forms are not certified; FY2023–24 school original questionnaire is not automatically certified from aggregate year-report footnotes.",
"",
"## Official landing discovery (unverified new forms)"]
for d in discovery:
 if "landing" in d:lines.append("- "+str(d["year"])+": "+d["landing"]+"; "+str(d["linked_files"]))
lines+=["","## Rate and causal hold","No longitudinal rates, regression or causal interpretation authorized.","","## Failed downloads"]+list(map(str,failures))+["","## QA errors"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"checks":checks,"errors":errors,"archived_count":len(records),"discovery_count":len(discovery)},ensure_ascii=False))
if errors:raise SystemExit(1)
