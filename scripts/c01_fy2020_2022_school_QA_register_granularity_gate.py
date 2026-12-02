#!/usr/bin/env python3
"""FY2020 MEXT school nonattendance original Q&A: source archive and semantic gate.

Evidence of individual attendance register's separate A and S columns and
school-level report's derived reason counts is not evidence MEXT has linked
student-level days in the historical central survey response microdata.
"""
import json,hashlib,re,time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests,fitz
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/original_survey_instruments_2020_2022"
RAW.mkdir(parents=True,exist_ok=True)
OUT=META/"c01_fy2020_2022_original_QA_register_granularity_bridge_hypothesis_20261202.json"
REPORT=ROOT/"docs/C01_FY2020_2022_ORIGINAL_SCHOOL_QA_ATTENDANCE_DAY_GRANULARITY_20261202.md"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
URL="https://www.pref.osaka.lg.jp/documents/25823/01_tuuti_pa_02_62_1.pdf"
ARCHIVE=RAW/"FY2020_osaka_long_absence_original_school_QA.pdf"
checks=[];errors=[]
def qa(ok,desc):
 checks.append({"name":desc,"passed":bool(ok)})
 if not ok:errors.append(desc)
def normal(s):
 return re.sub(r"\s+","",s)
inputfiles=[
 "c01_fy2020_2022_original_instrument_source_audit_20261202.json",
 "c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json",
 "c01_mext_application_matrix_absence_S_interpretation_gate_20261202.json"]
for n in inputfiles:
 p=META/n
 qa(p.is_file(),n+" already archived original/source validation")
 if p.exists():
  d=json.loads(p.read_text(encoding="utf-8"))
  qa(d.get("passed") is True,n+" prior source QA succeeded")
ses=requests.Session()
ses.headers.update({"User-Agent":"Mozilla/5.0 C01 government survey source reproduction","Accept":"application/pdf,*/*"})
raw=None
for a in range(2):
 try:
  response=ses.get(URL,timeout=(12,25))
  response.raise_for_status()
  if response.content[:4]!=b"%PDF" or not 6000<len(response.content)<4000000:
   raise ValueError("Invalid PDF or original size")
  raw=response.content
  break
 except Exception as ex:
  err=str(ex)
  if a==0:time.sleep(1)
if raw is None:
 errors.append("FY2020 original Osaka PDF Q&A download failed: "+err)
 pages=[]
else:
 sha=hashlib.sha256(raw).hexdigest()
 ARCHIVE.write_bytes(raw)
 qa(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()==sha,
  "FY2020 official FAQ PDF SHA256 re-read same bytes")
 pdf=fitz.open(stream=raw,filetype="pdf")
 pages=[normal(page.get_text("text",sort=True)) for page in pdf]
 qa(len(pages)==5,"FY2020 original Ministry school-QA 5 page document")
 qtexts={
 "separate_school_register_A_S":['「欠席日数」・「出席停止・忌引き等の日数」','「欠席日数」＋「出席停止・忌引き等の日数」'],
 "school_closure_not_A_or_S":["学校全体が休業","いずれにも計上しない"],
 "partial_grade_closure_S":["学年の一部を休業","「出席停止・忌引"],
 "S_based_30day_case_other":["合計が３０日以上","「その他」に計上"],
 "recorded_30day_total_all_cases":["合計が３０日以上","全員長期欠席として計上"],
 "90day_subtype_is_conditional":["90日以上","実質的には不登校によるもの"],
 "attendance_reason_case_judgment":["主な理由を一つ選択","学校において"],
 }
 locations={}
 for k,terms in qtexts.items():
  found=[i for i,t in enumerate(pages) if all(normal(x) in t for x in terms)]
  locations[k]=[i+1 for i in found]
  qa(len(found)>0,k+": original PDF native text found at pages "+str([i+1 for i in found]))
 qa(all("出席停止" in p for p in pages[:3]),"source first three pages refer to suspension/attendance days")
 pdf.close()
year_status={
 "2020":{"public_original":"Osaka school-distributed Q&A + historical survey form comparison",
   "separate_attendance_register_day_columns":"YES_QUESTIONNAIRE_REFERENCES_A_AND_S_IN_INDIVIDUAL_GUIDANCE",
   "school_response": "SCHOOL_FORM_COUNTS_BY_REASON_NOT_PROVEN_INDIVIDUAL_A_S_RETURN",
   "ministerial_individual_A_S_data":"NOT_VERIFIED",
   "bridge_A_lt30_AplusS_ge30":"NOT_IDENTIFIED",
   "official_evidence_url":URL,
   "source_page_1based":locations if raw else {}},
 "2021":{"public_original":"Osaka school-distributed instructions 5 PDFs archived and SHA256 verified",
   "separate_attendance_register_day_columns":"YES_BY_YEAR_INSTRUCTIONS_AND_ORIGINAL_TWO_STAGE_REASON_GATING",
   "school_response":"SCHOOL_AGGREGATES_WITH_REASON_SELECTED; CENTRAL_PERSON_LEVEL_RETURN_UNVERIFIED",
   "ministerial_individual_A_S_data":"NOT_VERIFIED",
   "bridge_A_lt30_AplusS_ge30":"NOT_IDENTIFIED",
   "official_evidence_url":"https://www.pref.osaka.lg.jp/documents/25829/05_bettenn_03_3089.pdf"},
 "2022":{"public_original":"Mie original FY2022 school survey blank form SHA256 verified",
   "separate_attendance_register_day_columns":"SOURCE_FORM_REFERENCES_30DAY_COMBINED_SELECTION_NOT_PUPIL_LEVEL_FIELDS",
   "school_response":"SCHOOL_AGGREGATED_REASON_COUNTS_BY_SCHOOL_TYPE_VERIFIED",
   "ministerial_individual_A_S_data":"NOT_VERIFIED",
   "bridge_A_lt30_AplusS_ge30":"NOT_IDENTIFIED",
   "official_evidence_url":"https://www.pref.mie.lg.jp/common/content/001088739.pdf"}}
qa(all(x["ministerial_individual_A_S_data"]=="NOT_VERIFIED" for x in year_status.values()),
 "no assumption of individual-level central data from individual school attendance register")
qa(all(x["bridge_A_lt30_AplusS_ge30"]=="NOT_IDENTIFIED" for x in year_status.values()),
 "no invented annual bridge population")
sha_value=hashlib.sha256(raw).hexdigest() if raw else None
result={"schema":"C01_FY2020_2022_native_survey_and_school_attendance_record_scope_v1",
 "recorded_at_jst":JST,"passed":not errors,"checks":len(checks),"errors":errors,
 "primary_2020_QA":{"url":URL,"archive":str(ARCHIVE.relative_to(ROOT)),
 "sha256":sha_value,"original_pages":len(pages),"observed_native_text_pages":locations if raw else {}},
 "existing_original_registries":inputfiles,
 "evidence":year_status,
 "strict_statistical_unit_distinction":{
   "student_register_A_and_S_separate_at_school":"CONFIRMED_BY_FY2020_OFFICIAL_SCHOOL_QA",
   "central_survey_school_level_responses":"PUBLISHED_REASON_COUNT_AGGREGATES",
   "government_holding_joint_student_days":"NOT_VERIFIED_BY_SCHOOL_QA",
   "statistical_table_4_1_2_absence_periods":"NONATTENDANCE_SUBGROUP_NOT_FULL_BRIDGE",
   "MEXT_application_section_VII":"DISCIPLINARY_SUSPENSION_MEASURES_NOT_COVID_S_DAYS",
   "classification_other_or_covid_avoidance":"NOT_EXACT_BRIDGE_POPULATION",
   "small_cell_suppression_zero_missing":"NOT_COMPARABLE_WITHOUT_SOURCE_SCHEMA"},
 "next_step":"Ask MEXT whether original school submissions include separate A and S per pupil or only reason-category counts, and whether anonymous on-demand aggregate bridge can be derived without individual release.",
 "contact_path":"https://www.mext.go.jp/b_menu/toukei/mext_00005.html",
 "consultation_sent":False,"private_pupil_records_saved":False,
 "statistical_rates":"HOLD","causal_analysis":"HOLD"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# C01：2020～2022年度・学校原資料での欠席日数Aと出席停止等Sの記録粒度監査","",
 "日本時間記録："+JST,"判定："+("PASS" if not errors else "FAIL")+"、QA "+str(len(checks))+"件、エラー"+str(len(errors))+"件。",
 "","## 新規取得した2020年度の学校配布Q&A一次資料",
 "URL："+URL,"原本SHA256："+str(sha_value),
 "原本："+str(ARCHIVE.relative_to(ROOT)),"文書ページ数："+str(len(pages)),
 "原文により、生徒指導要録の欠席日数Aと出席停止・忌引き等の日数Sが別に記録されることを確認。",
 "全校休業日をA/Sに加えない、学年一部休業日がSとなる、出席停止等で合算30日を超えれば長期欠席・その他理由に計上することが説明される。",
 "不登校90日以上の内数における判定は、学校が実質的な不登校と認めたS日数を含むかに依存する。機械的なA+S>=90ではない。",
 "原文上の所在（1始まり）："]
for k,v in (locations if raw else {}).items():doc.append("- "+k+"："+str(v)+"ページ")
doc+=["","## 国が保有する調査票情報の粒度との区別",
 "学校内の指導要録でAとSを別々に持つ事実は確認できる。しかし学校から中央の調査に提出する項目が別々の個人日数であることは、これらの原資料では確認できない。",
 "2021大阪の配布資料と2022三重の学校回答原票では、理由別人数の学校集計が確認される一方、中央保存の同一生徒A/S同時分布は未確認。",
 "年度別・校種別・理由別・設置者別で「A<30かつA+S>=30」の匿名集計を国に依頼する前に、国がこの同時分布を保持するかを確認する。",
 "公表理由別『その他』『COVID感染回避』を補正対象実人数とはしない。",
 "","## 次の事前相談内容（未送信）",
 "1. 学校からの回答は集計セルのみか、各生徒のA/S別日数まで含まれるか。",
 "2. 2020～2022年度別に同一生徒A/Sの連結が可能な変数の一覧と保有期間があるか。",
 "3. 国が保有しない場合、自治体から匿名化された学校別集計の提供は可能か。",
 "4. 実人数を年度・校種・設置者・理由別にA>=30、A<30かつA+S>=30、A+S<30、判定不能で集計可能か。",
 "5. 出席扱い・一斉休業・一部休業、重複計上や少数セル秘匿の規則は何か。",
 "申請や問い合わせの送信、個票取得は実施していない。",
 "","## 解析ゲート","不登校率の再構成、COVID政策効果等の年度比較・因果推定：HOLD。","",
 "## QAエラー",*errors]
REPORT.write_text("\n".join(doc)+"\n",encoding="utf-8")
print(json.dumps({"jst":JST,"status":"PASS" if not errors else "FAIL","checks":len(checks),"errors":errors,"sha256":sha_value,"page_locations":locations if raw else {}},ensure_ascii=False))
if errors:raise SystemExit(1)
