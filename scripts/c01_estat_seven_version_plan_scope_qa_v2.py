#!/usr/bin/env python3
"""Archive and audit the seven date-versioned e-Stat MEXT original plans.

Plan documents are not the blank school questionnaires. Do not infer exact
fiscal-year inclusion or form distribution dates from plan approval dates.
"""
import csv,hashlib,itertools,json,re,time,unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import requests,fitz
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/estat_historic_nonattendance_survey_plans"
RAW.mkdir(parents=True,exist_ok=True)
BASE="https://www.e-stat.go.jp/surveyplan/p00400304001"
OUT=META/"c01_estat_2021_2026_survey_plan_original_version_inventory_v2_20261202.json"
CSV=META/"c01_estat_2021_2026_question_scope_pairwise_v2_20261202.csv"
REPORT=ROOT/"docs/C01_ESTAT_2021_2026_HISTORIC_SURVEY_PLANS_AND_SCHOOL_SCOPE_V2_20261202.md"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OLD=json.loads((META/"c01_estat_historic_survey_plan_item_name_break_fy2023_2024_20261202.json").read_text(encoding="utf-8"))
FACTOR=json.loads((META/"c01_fy2023_2024_nonattendance_factor_question_change_qa_20261202.json").read_text(encoding="utf-8"))
PRIOR={v["id"]:v for v in OLD["originals"]}
VERSIONS=[
 ("sp001","sp001","OLD","REGULAR","2021-02-25","UNKNOWN"),
 ("sp001_mm001","sp001/mm001","OLD","REGULAR","2022-02-01_MINOR","UNKNOWN"),
 ("sp001_mm002","sp001/mm002","OLD","REGULAR","2022-02-22_MINOR","UNKNOWN"),
 ("sp001_mm003","sp001/mm003","OLD","REGULAR","2023-02_MINOR","2023-03"),
 ("sp002","sp002","NEW","REGULAR","2024-02-14","2024-03-01"),
 ("sp003","sp003","NEW","REGULAR","2025-02-18","2025-02-18"),
 ("sp004","sp004","NEW","SPECIAL_INCLUDED","2026-03-12","2026-03-12")
]
checks=[];errors=[];records=[];fail=[]
def qa(ok,name):
 checks.append({"test":name,"passed":bool(ok)})
 if not ok:errors.append(name)
def normalized(text):
 return re.sub(r"\s+","",unicodedata.normalize("NFKC",text))
def sha(buf):return hashlib.sha256(buf).hexdigest()
client=requests.Session()
client.headers.update({"User-Agent":"Mozilla/5.0 academic-source-audit","Accept":"application/pdf,*/*"})
for name,part,question,scope,approved,effective in VERSIONS:
 url=BASE+"/download/"+part
 if name in PRIOR:
  prior=PRIOR[name]
  path=ROOT/prior["local_original"]
  qa(path.is_file(),name+" prior original exists")
  if not path.is_file():continue
  data=path.read_bytes()
  qa(sha(data)==prior["sha256"],name+" prior SHA256 matches")
  retrieval="PRIOR_ORIGINAL_SHA_RECHECKED"
 else:
  data=None;error=None
  for attempt in range(2):
   try:
    response=client.get(url,timeout=17);response.raise_for_status()
    if not response.content.startswith(b"%PDF") or not 10000<len(response.content)<6000000:
     raise ValueError("not a bounded PDF original")
    data=response.content;break
   except Exception as exc:
    error=str(exc)
    if attempt==0:time.sleep(1)
  if data is None:
   fail.append({"version":name,"url":url,"error":error})
   errors.append(name+" download failed: "+str(error))
   continue
  path=RAW/(name+"_original_survey_plan.pdf")
  path.write_bytes(data)
  retrieval="OFFICIAL_ESTAT_DIRECT_PDF_DOWNLOAD"
 qa(data.startswith(b"%PDF"),name+" original PDF signature")
 pdf=fitz.open(stream=data,filetype="pdf")
 pages=[normalized(p.get_text("text",sort=True)) for p in pdf]
 full="".join(pages)
 qa(len(pages)==7,name+" full seven-page original")
 qa("調査III" in full and "調査IV" in full,name+" long absence survey III and IV present")
 old="不登校の要因"
 new="不登校児童生徒について把握した事実"
 qa((old in full)==(question=="OLD"),name+" old question label matches version")
 qa((new in full)==(question=="NEW"),name+" known-facts question label matches version")
 lower="特別支援学校小・中学部"
 upper="特別支援学校高等部"
 qa((lower in full)==(scope=="SPECIAL_INCLUDED"),name+" special school lower stage scope")
 qa((upper in full)==(scope=="SPECIAL_INCLUDED"),name+" special school upper stage scope")
 snippets=[]
 for phrase in (old,new,lower,upper):
  for i,page in enumerate(pages):
   at=page.find(phrase)
   if at>=0:
    snippets.append({"page":i+1,"term":phrase,"text":page[max(0,at-100):at+160]})
    break
 qa(len(snippets)>=1,name+" original text location saved")
 records.append({"version":name,"official_url":url,"official_revision_page":BASE+"/rev/"+part,
  "approved_or_minor_change":approved,"effective_date_if_verified":effective,
  "sha256":sha(data),"pages":len(pages),"archive_path":str(path.relative_to(ROOT)),
  "source_retrieval":retrieval,"question_type":question,"school_scope":scope,
  "native_text_evidence":snippets,
  "document_role":"OFFICIAL_SURVEY_PLAN_NOT_ORIGINAL_BLANK_SCHOOL_QUESTIONNAIRE"})
qa(OLD["passed"] and FACTOR["passed"],"previous source original audit passed")
qa(len(records)==7,"all seven historical versions archived")
qa(len(set(x["sha256"] for x in records))==7,"all seven PDFs are different originals")
if len(records)==7:
 qa(records[5]["school_scope"]=="REGULAR" and records[6]["school_scope"]=="SPECIAL_INCLUDED","2025 versus 2026 survey plan special-school expansion")
 qa(records[3]["question_type"]=="OLD" and records[4]["question_type"]=="NEW","historical original question-name boundary")
pairs=[]
for a,b in itertools.combinations(records,2):
 q=a["question_type"]!=b["question_type"]
 s=a["school_scope"]!=b["school_scope"]
 pairs.append({"earlier_plan":a["version"],"later_plan":b["version"],
  "question_name_break":q,"long_absence_scope_break":s,
  "direct_rate_inference":"HOLD","applies_to_actual_FY_school_form":"UNVERIFIED"})
qa(len(pairs)==21,"twenty one pairwise version checks")
qa(sum(x["question_name_break"] for x in pairs)==12,"four old versus three new item-name comparisons")
qa(sum(x["long_absence_scope_break"] for x in pairs)==6,"one 2026 scope version against six older")
qa(all(x["direct_rate_inference"]=="HOLD" for x in pairs),"no rates released on plan evidence alone")
if pairs:
 with CSV.open("w",encoding="utf-8-sig",newline="") as handle:
  writer=csv.DictWriter(handle,fieldnames=list(pairs[0]));writer.writeheader();writer.writerows(pairs)
status="PASS_SEVEN_ORIGINAL_VERSION_AND_21_PAIR_AUDIT__FY_FORM_MAPPING_HOLD" if not errors else "FAIL"
result={"schema":"C01_eStat_2021_2026_seven_original_survey_plan_qa_v2",
 "recorded_at_jst":JST,"status":status,"passed":not errors,"checks":len(checks),
 "errors":errors,"versions":records,"download_failures":fail,"pairwise_comparison_count":len(pairs),
 "pairs":pairs,"new_original_pdf_count":sum(x["source_retrieval"]=="OFFICIAL_ESTAT_DIRECT_PDF_DOWNLOAD" for x in records),
 "prior_pdf_sha_rechecks":sum(x["source_retrieval"]=="PRIOR_ORIGINAL_SHA_RECHECKED" for x in records),
 "source_discovery":"Firecrawl official e-Stat search, scrape and revision history",
 "findings":{"2023_plan_question":"OLD_FACTOR",
  "2024_plan_question":"NEW_KNOWN_FACTS",
  "FY2023_actual_published_Tokyo_question":"NEW_KNOWN_FACTS_ALREADY",
  "2025_plan_nonattendance_special_school":"NOT_INCLUDED_IN_SURVEY_III_IV",
  "2026_plan_nonattendance_special_school":"INCLUDED_IN_SURVEY_III_IV",
  "which_fiscal_year_new_scope_applied":"NOT_ESTABLISHED_BY_PLAN_ONLY",
  "FY2023_2024_blank_school_forms":"NOT_ACQUIRED",
  "cause_of_plan_vs_actual_report_item_change":"UNVERIFIED"},
 "analysis_rates_trends_causal":"HOLD"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C01：e-Stat長期欠席調査計画 全7版の原本・定義差監査","",
 "記録日時（日本時間）："+JST,"結果："+status+"。検証："+str(len(checks))+"件、不一致："+str(len(errors))+"件。","",
 "## 新規確認事項",
 "- 2021年版～2023年2月変更版（4版）の設問名は「不登校の要因」。",
 "- 2024年2月承認版～2026年3月承認版（3版）の設問名は「不登校児童生徒について把握した事実」。",
 "- 2025年2月版では長期欠席の調査III/IVに特別支援学校の学部は明記されない。",
 "- 2026年3月版では調査IIIに特別支援学校小・中学部、調査IVに同高等部を明記。",
 "- 2023年度の東京都結果概要には既に把握した事実の設問があるが、2023年2月版の計画文は旧設問名。版差を区別し、学校配布用の2023年度原調査票における実施日とは同一視しない。",
 "",
 "## 原本とSHA256"]
for row in records:
 report.append("- "+row["version"]+": "+row["official_url"]+" / SHA256 "+row["sha256"]+" / "+row["archive_path"])
report+=["",
 "## 研究上の制限",
 "e-Stat PDFは年度版の原調査計画・調査事項一覧であり、学校回答用Excel原調査票ではない。",
 "本監査は2025年度からの特別支援学校の導入時点を断定しない。承認日と実際の年度別学校配布日を区別する。",
 "原回答用調査票2023・2024年度、学校基本調査分母の日付・範囲、年度横断率は未検証でHOLD。",
 "",
 "## 検証エラー"]+errors
REPORT.write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":JST,"status":status,"checks":len(checks),
 "errors":errors,"pdf_versions":len(records),"new_pdfs":result["new_original_pdf_count"],
 "pairs":len(pairs)},ensure_ascii=False))
if errors:raise SystemExit(1)
