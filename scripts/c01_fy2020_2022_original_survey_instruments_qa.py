#!/usr/bin/env python3
"""Collect original FY2020-22 public survey instruments; verify originals and scope."""
import hashlib,json,re,time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin,urlparse
from zoneinfo import ZoneInfo
import requests,fitz
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
RAWDIR=ROOT/"data/raw/education/c01/original_survey_instruments_2020_2022"
META=ROOT/"data/metadata/c01"
DOC=ROOT/"docs/C01_FY2020_2022_ORIGINAL_SURVEY_INSTRUMENTS_20261202.md"
OUT=META/"c01_fy2020_2022_original_instrument_source_audit_20261202.json"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
RAWDIR.mkdir(parents=True,exist_ok=True)
S=requests.Session()
S.headers.update({"User-Agent":"Mozilla/5.0 (C01 educational source audit)","Accept":"application/pdf,text/html,*/*"})
errors=[];checks=0;records=[];failures=[]
def check(p,msg):
 global checks
 checks+=1
 if not p:errors.append(msg)
def retrieve(url):
 for a in range(2):
  try:
   r=S.get(url,timeout=20);r.raise_for_status()
   if len(r.content)>16000000:raise ValueError("source too large")
   return r.content,r.url
  except Exception as e:
   last=str(e)
   if a==0:time.sleep(1)
 raise RuntimeError(last)
def download(y,key,url,landing,terms=()):
 try:
  raw,real=retrieve(url)
  if not raw.startswith(b"%PDF"):raise ValueError("not PDF")
  file=RAWDIR/("FY"+str(y)+"_"+key+".pdf")
  file.write_bytes(raw)
  pdf=fitz.open(stream=raw,filetype="pdf")
  pages=[re.sub(r"\s+","",p.get_text("text",sort=True)) for p in pdf]
  joined="".join(pages)
  for t in terms:check(t in joined,str(y)+"/"+key+" missing "+t)
  item={"fiscal_year":y,"key":key,"url":url,"resolved_url":real,
        "landing_page":landing,"archive_path":str(file.relative_to(ROOT)),
        "sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"pages":len(pages),
        "matching_page_zero_index":[i for i,p in enumerate(pages) if "長期欠席者の状況" in p or "長期欠席の理由" in p][:12]}
  records.append(item)
  if key=="mie_school_form_2022":
   choices=[(i,p) for i,p in enumerate(pages) if "調査Ⅳ" in p and "長期欠席の状況" in p]
   check(len(choices)>0,"Mie 2022 original high-school long-absence form present")
   if choices:
    ix,pg=choices[0]
    check("全日制" in pg and "定時制" in pg,"Mie high school form full-time and part-time")
    check("通信制" not in pg,"Mie high school long absence has no correspondence panel")
    item["high_school_long_absence_page_zero_index"]=ix
    item["course_scope"]="FY2022_FORM_ONLY_FULL_TIME_AND_PART_TIME_NOT_CORRESPONDENCE"
  return item
 except Exception as e:
  failures.append({"year":y,"key":key,"url":url,"error":str(e)})
  return None
A="https://www.pref.kanagawa.jp/documents/12550/r2shiryou1_1.pdf"
B="https://www.pref.osaka.lg.jp/documents/25823/03_bessi3_02_3757_1.pdf"
C="https://www.pref.mie.lg.jp/common/content/001088739.pdf"
L="https://www.pref.osaka.lg.jp/o180160/shigaku/syoutyuukou/kakotyousa0304-0406.html"
k=download(2020,"kanagawa_reason_selection",A,"https://www.pref.kanagawa.jp/",("長期欠席者","新型コロナウイルスの感染回避","主な理由"))
o=download(2020,"osaka_2019_2020_form_change",B,"https://www.pref.osaka.lg.jp/o180160/shigaku/syoutyuukou/kakotyousa0110-0303.html",("調査票新旧対照表","全日制","定時制"))
m=download(2022,"mie_school_form_2022",C,"https://www.pref.mie.lg.jp/",("令和４年度","調査Ⅲ","調査Ⅳ"))
check(k is not None,"FY2020 Kanagawa original reason rule obtained")
check(o is not None,"FY2020 Osaka historic original questionnaire new-old obtained")
check(m is not None,"FY2022 Mie original school form obtained")
try:
 html,redirect=retrieve(L)
 soup=BeautifulSoup(html,"html.parser")
 matches=[tr for tr in soup.select("tr") if "令和3年度児童生徒の問題行動・不登校等生徒指導上の諸課題に関する調査について" in tr.get_text(" ",strip=True)]
 check(len(matches)==1,"FY2021 official Osaka school distribution row")
 if matches:
  links=[(a.get_text(" ",strip=True),urljoin(redirect,a.get("href",""))) for a in matches[0].find_all("a",href=True)]
  chosen=[(n,u) for n,u in links if any(t in n for t in ("実施要項","回答項目","留意事項","解説資料","新旧対照表")) and urlparse(u).path.lower().endswith(".pdf")]
  check(len(chosen)>=3,"FY2021 at least three official original school-distribution links")
  for i,(name,url) in enumerate(chosen):
   x=download(2021,"osaka_instruction_"+str(i+1).zfill(2),url,L)
   if x:x["official_attachment_label"]=name
except Exception as e:
 failures.append({"year":2021,"key":"osaka_landing_discovery","url":L,"error":str(e)})
check(any(r["fiscal_year"]==2021 for r in records),"FY2021 original implementation document downloaded")
result={"schema":"c01_original_school_survey_forms_fy2020_2022_v1","recorded_at_jst":NOW,
 "passed":not errors,"checks":checks,"errors":errors,"source_pdfs_archived":len(records),
 "records":records,"failed_downloads":failures,
 "FY2020_source_grade":"Osaka historic original form-change plus Kanagawa 2020 exact rule",
 "FY2021_source_grade":"Osaka 2021 distributed survey documents listed in records; no inference beyond PDFs",
 "FY2022_source_grade":"Mie 2022 original school questionnaire",
 "FY2022_high_school_long_absence_scope":"FULL_TIME_PLUS_PART_TIME_ONLY_ON_FORM__CORRESPONDENCE_EXISTS_IN_SEPARATE_DROPOUT_MODULE",
 "FY2017_2024_statistical_rates_and_causal":"HOLD",
 "FY2017_2022_elementary_junior_denominator_date":"HOLD",
 "FY2022_osaka_landing":"https://www.pref.osaka.lg.jp/o180160/shigaku/syoutyuukou/kakotyousa_.html",
 "note":"The FY2022 Osaka landing shows broken original attachment links; independent same-year Mie school form retained."}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2020–2022 original school survey questionnaires and implementation documents","",
 "記録日時（日本時間）："+NOW,
 "原本保存："+str(len(records))+"件、検証："+str(checks)+"件、エラー："+str(len(errors))+"件。","",
 "## Primary source evidence",
 "- FY2020 Kanagawa exact two-tier 30-day reason restriction: "+A,
 "- FY2020 Osaka comparison of FY2019 vs FY2020 school survey questionnaire: "+B,
 "- FY2021 Osaka school-distributed original implementation instructions: "+L,
 "- FY2022 Mie original blank school questionnaire: "+C,
 "",
 "The FY2022 original high-school LONG-ABSENCE form has full-time and part-time fields only. A separate DROPOUT module has correspondence-school fields. Never infer long-absence correspondence coverage from dropout.",
 "COVID-avoidance and eligible absence day accounting require two-stage reason classification, not a blanket inference from the expanded long-absence total.",
 "",
 "## Archived source SHA and locations"]
for r in records:
 lines.append("- "+str(r["fiscal_year"])+"/"+r["key"]+" "+r["url"]+" SHA256="+r["sha256"]+" archive="+r["archive_path"])
lines+=["","## Unverified",
 "- No respondent-level reclassification and no direct link between the independent May1 school-census date and FY2017-22 elementary/junior absenteeism denominator.",
 "- Longitudinal rates and causal estimation remain HOLD.",
 "- FY2022 Osaka school attachments listed but marked broken; independently sourced Mie form used.",
 "",
 "## Failed downloads"]+[str(x) for x in failures]+["","## Validation errors"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"passed":not errors,"checks":checks,"errors":errors,"pdf_count":len(records),"download_failures":failures},ensure_ascii=False))
if errors:raise SystemExit(1)
