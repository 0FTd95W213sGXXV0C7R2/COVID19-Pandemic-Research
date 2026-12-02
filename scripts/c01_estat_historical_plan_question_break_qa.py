#!/usr/bin/env python3
"""C01 independently archive e-Stat historically versioned MEXT survey plans.

No retrospective backporting of mutable latest version. Plans and item lists
are NOT a completed or blank school response questionnaire. SHA256 and native
text are independently checked, mismatch between pre-FY2023 listed survey
item and FY2023 actual published questionnaire explicitly recorded without
assuming the plan was in force during fieldwork.
"""
import hashlib,json,re,time,unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz,requests
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/education/c01/estat_historic_nonattendance_survey_plans"
META=ROOT/"data/metadata/c01"
OUT=META/"c01_estat_historic_survey_plan_item_name_break_fy2023_2024_20261202.json"
DOC=ROOT/"docs/C01_ESTAT_FY2023_2024_HISTORICAL_SURVEY_PLAN_ITEM_CHANGE_20261202.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
BASE="https://www.e-stat.go.jp/surveyplan/p00400304001"
OLD=json.loads((META/"c01_fy2023_2024_nonattendance_factor_question_change_qa_20261202.json").read_text(encoding="utf-8"))
YEAR=json.loads((META/"c01_fy2017_2024_source_version_and_factor_comparability_gate_v2_20261202.json").read_text(encoding="utf-8"))
RAW.mkdir(parents=True,exist_ok=True)
session=requests.Session();session.headers.update({"User-Agent":"Mozilla/5.0 C01 source-historical-audit","Accept":"application/pdf,application/octet-stream,*/*"})
checks=[];errors=[];docs=[]
def qa(ok,name):
 checks.append({"check":name,"ok":bool(ok)})
 if not ok:errors.append(name)
def clean(v):return re.sub(r"\s+","",unicodedata.normalize("NFKC",v))
plans=[
 {"id":"sp001_mm003","document_url":BASE+"/download/sp001/mm003",
  "revision_page":BASE+"/rev/sp001/mm003",
  "revision_date_description":"2023-02 minor change, listed 2023-07",
  "expected_question_phrase":"不登校の要因",
  "expected_count_year":"令和4年度"},
 {"id":"sp002","document_url":BASE+"/download/sp002",
  "revision_page":BASE+"/rev/sp002",
  "revision_date_description":"approved 2024-02-14 effective 2024-03-01, listed 2024-06",
  "expected_question_phrase":"不登校児童生徒について把握した事実",
  "expected_count_year":"令和5年度"},
]
for item in plans:
 error=None
 for retry in range(2):
  try:
   r=session.get(item["document_url"],timeout=18)
   r.raise_for_status()
   data=r.content
   if not data.startswith(b"%PDF") or not 10000<len(data)<5000000:
    raise RuntimeError("official URL did not return bounded PDF magic")
   pdf=fitz.open(stream=data,filetype="pdf")
   pages=[clean(page.get_text("text",sort=True)) for page in pdf]
   qa(len(pages)==7,item["id"]+" survey plan seven-page PDF")
   blob="".join(pages)
   qa(clean(item["expected_question_phrase"]) in blob,item["id"]+" original survey item label")
   qa(clean(item["expected_count_year"]) in blob,item["id"]+" preceding year response census reported")
   qa("調査III" in blob and "調査IV" in blob,item["id"]+" both lower/upper school long absence survey sections")
   qa("報告者数" in blob,item["id"]+" survey population table")
   archived=RAW/(item["id"]+"_original_e_stat_survey_plan.pdf")
   archived.write_bytes(data)
   count_phrases=["不登校の要因","不登校児童生徒について把握した事実","不登校生徒について把握した事実"]
   spans=[]
   for idx,p in enumerate(pages):
    for phrase in count_phrases:
     q=clean(phrase);i=p.find(q)
     if i>=0:spans.append({"page_number_1based":idx+1,"term":phrase,"excerpt":p[max(0,i-75):i+180]})
   docs.append({"id":item["id"],"document_kind":"OFFICIAL_HISTORICAL_SURVEY_PLAN_AND_ITEM_INVENTORY_NOT_SCHOOL_RESPONDENT_QUESTIONNAIRE",
    "url":item["document_url"],"revision_page":item["revision_page"],
    "revision_date_description":item["revision_date_description"],
    "resolved_url":r.url,"sha256":hashlib.sha256(data).hexdigest(),
    "bytes":len(data),"page_count":len(pages),
    "local_original":str(archived.relative_to(ROOT)),
    "item_name_original_occurrences":spans,
    "questionnaire_actual_distributed_date":"NOT_PROVEN_BY_PLAN_PUBLICATION",
    "questionnaire_actual_year_of_use":"NOT_PROVEN_BY_PLAN_ALONE"})
   error=None
   break
  except Exception as ex:
   error=f"{type(ex).__name__}: {ex}"
   if retry==0:time.sleep(1)
 if error:errors.append(item["id"]+" download "+error)
qa(len(docs)==2,"two historically versioned plan original PDFs retained")
qa(OLD["passed"] and YEAR["passed"],"published FY2023/FY2024 original source audit and comparability gates passed")
qa(OLD["2022_to_2023"]["FY2023"]=="all observed facts multiple selection","FY2023 actual survey results use known-facts multiple response")
qa(OLD["2023_to_2024"]["FY2024_change"]=="Item 15 none-of-the-above added","FY2024 published annual results add none of above")
qa(len({d["sha256"] for d in docs})==2,"distinct eStat source PDFs")
status="PASS_VERSIONED_SURVEY_PLANS_FY2023_PUBLIC_REPORT_ITEM_LAG_FLAGGED__SCHOOL_FORMS_HOLD" if not errors else "FAIL"
data={
 "schema":"c01_estat_historically_versioned_official_survey_plans_and_fy2023_questionnaire_item_break_v1",
 "recorded_at_jst":NOW,"passed":not errors,"status":status,
 "checks":len(checks),"errors":errors,"originals":docs,
 "observations":{
  "2023_02_survey_plan_item":"不登校の要因",
  "2024_02_approved_plan_item":"不登校児童生徒について把握した事実",
  "FY2023_actual_published_results_item":"不登校児童・生徒について把握した事実; multiple selections",
  "FY2024_actual_published_results_item":"不登校児童・生徒について把握した事実; none-of-above added",
  "interpretation":"EXISTENCE_OF_PRIOR_PLAN_VS_LATER_QUESTION_CHANGE_NOT_PROOF_WHICH_PLAN_WAS_EFFECTIVE_WHEN_FY2023_SCHOOLS_SUBMITTED",
  "questionnaire_revision_effective_date":"NOT_VERIFIED_FROM_FORM",
  "claim_2023_SCHOOL_FORM_ORIGINAL_IS_DOWNLOADED":False,
  "claim_2024_SCHOOL_FORM_ORIGINAL_IS_DOWNLOADED":False,
  "FY2023_2024_school_input_form":"HOLD_NOT_FOUND"
 },
 "source_grade":{
  "estat_history_pages":"OFFICIAL_HISTORICAL_METADATA",
  "estat_original_plan_pdfs":"ORIGINAL_SHA256_VERIFIED_PLAN_NOT_SCHOOL_QUESTIONNAIRE",
  "Tokyo_2023_2024":"PUBLISHED_STATISTICAL_REPORT_SHA256_VERIFIED",
  "2023_2024_school_blank_response_sheet":"NOT_ACQUIRED"
 },
 "related":{"estat_revision_index":BASE+"/rev",
 "mext_annual_source_registry":"data/metadata/c01/c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json",
 "tokyo_question_changes":"data/metadata/c01/c01_fy2023_2024_nonattendance_factor_question_change_qa_20261202.json"},
 "rates_annual_comparison_and_causal":"HOLD"
}
OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：e-Stat年度別調査計画の原本取得と不登校調査設問の版管理","",
"記録日時（JST）: "+NOW,"QA: "+status+" / "+str(len(checks))+" checks / "+str(len(errors))+" errors","",
"## 新しい一次資料",
"- 2023年2月軽微変更（2023年7月e-Stat掲載）の調査計画PDFには『不登校の要因』と記載。",
"- 2024年2月14日承認、同年3月1日適用（2024年6月e-Stat掲載）の調査計画PDFでは『不登校児童生徒について把握した事実』と記載。",
"- これに対し2023年度東京都公表結果（学校回答の結果概要）は既に『把握した事実』の複数回答に移行済み。制度上の版差、計画記載と実際の回答表の変更があることを確認。",
"- **過去の計画書PDFを学校に実際に配られた調査票として扱わない。2023年度学校への様式適用日や制度変更日を計画書の掲載日のみから断定しない。**",
"- 2024年度の15番『該当なし』追加は別途東京都公表統計で確認済み。",
"",
"## 原本/出典"]
for rec in docs:
 lines.append("- "+rec["id"]+": "+rec["url"]+" / revision "+rec["revision_page"]+" / PDF SHA256 "+rec["sha256"]+" / "+rec["local_original"])
 for o in rec["item_name_original_occurrences"][:4]:
  lines.append("  - "+str(o["page_number_1based"])+"頁: "+o["term"]+" "+o["excerpt"][:90])
lines+=["",
"## 研究上の制約",
"- 2023/24学校回答用原調査票・実施要領：未取得。原計画・結果概要を代用しない。",
"- 2020～2022年度の30日判定と2023～2024年度の30日判定の定義差は別のゲートで維持。",
"- 分母照合・横断年度の不登校率/要因別割合・因果推定はいずれもHOLD。",
"",
"## Errors"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"status":status,"checks":len(checks),"errors":errors,"originals":len(docs)},ensure_ascii=False))
if errors:raise SystemExit(1)
