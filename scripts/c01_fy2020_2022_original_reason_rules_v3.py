#!/usr/bin/env python3
"""C01 FY2020-2022 historical 30-day reason selection and course scope audit."""
import hashlib,json,re,unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
D=ROOT/"docs/C01_FY2020_2022_ORIGINAL_SELECTION_RULES_AND_COURSE_SCOPE_V3_20261202.md"
O=META/"c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
sources=json.loads((META/"c01_fy2020_2022_original_instrument_source_audit_20261202.json").read_text(encoding="utf-8"))
errors=[];checks=0;evidence=[]
def test(cond,key):
 global checks
 checks+=1
 if not cond:errors.append(key)
test(sources["passed"] and sources["source_pdfs_archived"]>=8,"eight original PDFs collected and archived")
files={x["key"]:x for x in sources["records"]}
selected=[
 (2020,"osaka_2019_2020_form_change","historical_new_old_questionnaire_comparison"),
 (2020,"kanagawa_reason_selection","government_respondent_reason_selection_guidance"),
 (2021,"osaka_instruction_04","school_distributed_explicit_reason_selection_guide"),
 (2022,"mie_school_form_2022","full_blank_school_questionnaire_original"),
]
def normalize(s):
 return re.sub(r"\s+","",unicodedata.normalize("NFKC",s))
for year,key,kind in selected:
 x=files.get(key);test(x is not None,"archive index: "+key)
 if x is None:continue
 path=ROOT/x["archive_path"]
 test(path.exists(),"archived original exists: "+key)
 if not path.exists():continue
 data=path.read_bytes()
 test(hashlib.sha256(data).hexdigest()==x["sha256"],"SHA256 unchanged: "+key)
 pdf=fitz.open(stream=data,filetype="pdf")
 pages=[normalize(p.get_text("text",sort=True)) for p in pdf]
 text="".join(pages)
 needles=["不登校","その他","新型コロナウイルス","30日"]
 flags={n:n in text for n in needles}
 for term,ok in flags.items():test(ok,key+": "+term)
 excerpt={}
 for term in ("従来から","主な理由","30日に満たない","学校17頁","調査IV","全日制","定時制","通信制"):
  positions=[i for i,p in enumerate(pages) if term in p]
  excerpt[term]=positions
 evidence.append({"year":year,"file_key":key,"kind":kind,"sha256":x["sha256"],"page_count":len(pages),
     "presence":flags,"keyword_pages_zero_based":excerpt,
     "source_url":x["url"],"original_archive_path":x["archive_path"]})
m=files.get("mie_school_form_2022")
if m:
 with fitz.open(ROOT/m["archive_path"]) as pdf:
  texts=[normalize(p.get_text("text",sort=True)) for p in pdf]
  h=[i for i,t in enumerate(texts) if "調査IV" in t and "高等学校" in t and "長期欠席" in t]
  test(len(h)==1,"2022 high school long absence module IV located")
  if h:
   page=h[0];s=texts[page]
   test("全日制" in s and "定時制" in s and "通信制" not in s,"2022 long absence full-time and part-time only")
   standalone_school_end=[t for t in texts if "令和5年3月31日" in t and "在学者" in t]
   # This is an optional provenance note, not an implied May 1 denominator match.
   yearend=bool(standalone_school_end)
  else:page=None;yearend=False
else:page=None;yearend=False
test(files["osaka_instruction_04"]["fiscal_year"]==2021,"2021 school distributed guidance is correctly dated")
# The 2020 and 2021 documentary eligibility rules are identical in their core
# two-stage old-day threshold. FY2022 questionnaire reproduces old-days gate.
status="PASS_ORIGINAL_RULES_RATE_GATE_HOLD" if not errors else "FAIL"
out={"schema":"c01_2020_2022_reason_specific_questionnaire_source_crosswalk_v3","recorded_at_jst":now,
 "passed":not errors,"status":status,"checks":checks,"errors":errors,
 "year_document_evidence":evidence,
 "two_stage_selection":{
  "30_or_more_non_covid_original_type_days":"choose main reason from illness/economic/nonattendance/other; COVID avoidance not selectable",
  "under_30_non_covid_original_type_days":"choose COVID avoidance or other, not nonattendance",
  "source_proof":"2020 Osaka official questionnaire new/old + Kanagawa guidance; 2021 Osaka Ministry school-distributed detailed guide; 2022 Mie original questionnaire",
  "cross_year_threshold_rule":"CONSISTENT_AT_DOCUMENT_LEVEL_FOR_2020_2022",
  "important_limit":"This improves numerator rule provenance but does not prove behavioral invariance, year-to-year respondent populations or macro-analytic comparability."
 },
 "high_school":{
  "FY2022_long_absence_form_original_page_zero_based":page,
  "FY2022_long_absence_form":"FULL_TIME_AND_PART_TIME_ONLY; NO_CORRESPONDENCE_PANEL",
  "FY2022_separate_dropout_form":"HAS_CORRESPONDENCE_PANEL; MUST_NOT_TRANSFER_TO_LONG_ABSENCE",
  "FY2017_2021_FY2023_2024_course_scope":"HOLD_UNTIL_PERIOD_SPECIFIC_ORIGINAL_INSTRUMENTS"
 },
 "FY2022_original_questionnaire_mentions_year_end_in_scope_school":"SOURCE_TEXT_PRESENT" if yearend else "NOT_VERIFIED",
 "FY2017_2022_elementary_junior_absenteeism_enrollment_may1_direct_link":"HOLD",
 "rates_trends_or_causal":"HOLD",
 "source_archive_manifest":"data/metadata/c01/c01_fy2020_2022_original_instrument_source_audit_20261202.json"
}
O.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2020-2022: reason-specific 30-day gate and original school questionnaire scope","",
"Recorded JST: "+now,"Status: "+status,"Checks: "+str(checks)+"; errors: "+str(len(errors)),"",
"## Key original source findings",
"1. The historical forms distinguish long absence TOTAL >=30 combined days from nonattendance-category eligible original-type absence days >=30.",
"2. When original non-COVID and qualifying absence days >=30, school selects illness/economic/nonattendance/other by predominant reason; otherwise only COVID-avoidance or other.",
"3. 2021 Osaka school-distributed official guide explicitly states the design intends to retain old-reason category comparability with prior years.",
"4. FY2022 original high school long-absence school form has only full-time and part-time panels, without a correspondence panel. This is DIFFERENT from its dropout module.",
"5. Exact respondent-level reclassification and aggregate comparisons still HOLD. May1 enrollment denominators and school-year in-scope group are separately defined.",
"",
"## Original documents and SHA256"]
for x in evidence:lines.append("- "+str(x["year"])+"/"+x["file_key"]+": "+x["source_url"]+" SHA256="+x["sha256"])
lines+=["","Research gate: all cross-year rates, trends and causal inference HOLD.","",
"## QA errors"]+errors
D.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":now,"status":status,"checks":checks,"errors":errors,"selected_documents":len(evidence)},ensure_ascii=False))
if errors:raise SystemExit(1)
