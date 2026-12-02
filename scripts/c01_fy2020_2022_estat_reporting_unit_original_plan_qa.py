#!/usr/bin/env python3
"""Archive eStat official survey plan PDF and audit school-level reporting unit.

A school respondent does not equal individual pupil A/S records. This audit is
intentionally about the official plan's organization, not a declaration that
the government does not retain underlying individual records elsewhere.
"""
import json,hashlib,time,re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests,fitz
R=Path(__file__).resolve().parents[1]
M=R/"data/metadata/c01"; D=R/"docs";RAW=R/"data/raw/education/c01/official_survey_plan_2020_2022"
RAW.mkdir(parents=True,exist_ok=True)
OUT=M/"c01_fy2020_2022_estat_school_reporting_unit_original_plan_20261202.json"
DOC=D/"C01_FY2020_2022_ESTAT_SURVEY_PLAN_REPORTING_UNIT_ORIGINAL_20261202.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
U="https://www.e-stat.go.jp/surveyplan/p00400304001/download/sp001/mm001"
N=RAW/"eStat_official_school_guidance_survey_plan_original.pdf"
CHECK=[];ERROR=[]
def qa(ok,desc):
 CHECK.append({"name":desc,"passed":bool(ok)})
 if not ok:ERROR.append(desc)
for n in ["c01_fy2020_2022_original_QA_register_granularity_bridge_hypothesis_20261202.json",
          "c01_mext_application_matrix_absence_S_interpretation_gate_20261202.json"]:
 p=M/n
 qa(p.is_file(),n+" exists")
 if p.is_file():
  z=json.loads(p.read_text(encoding="utf-8"))
  qa(z.get("passed") is True,n+" QA verified")
raw=None
for t in range(2):
 try:
  response=requests.get(U,timeout=(12,30),headers={"User-Agent":"Mozilla/5.0 official primary source evidence"})
  response.raise_for_status()
  if not response.content.startswith(b"%PDF") or not 5000<len(response.content)<10000000:
   raise ValueError("expected official PDF")
  raw=response.content
  break
 except Exception as exc:
  err=str(exc)
  if t==0:time.sleep(1)
sha=None;sourcePages={}
if raw is None:
 ERROR.append("official source PDF could not be downloaded: "+err)
else:
 N.write_bytes(raw)
 sha=hashlib.sha256(raw).hexdigest()
 qa(hashlib.sha256(N.read_bytes()).hexdigest()==sha,"eStat original plan PDF SHA256 archive readback")
 pdf=fitz.open(stream=raw,filetype="pdf")
 texts=[re.sub(r"\s+","",p.get_text("text",sort=True)) for p in pdf]
 qa(len(texts)>=5,"eStat original plan PDF multi-page document")
 keys={
 "school_respondent_population":"報告を求める個人又は法人その他の団体",
 "elementary_respondents":"国公私立小学校",
 "school_submission_method":"学校が調査票に回答を記入",
 "survey_delivery":"都道府県教育委員会",
 "elementary_aggregate_reasons":"小・中学校における理由別長期欠席者数",
 "highschool_aggregate_reasons":"高等学校における理由別長期欠席者数",
 "all_school_types":"国公私立高等学校"}
 for k,v in keys.items():
  sourcePages[k]=[i+1 for i,p in enumerate(texts) if re.sub(r"\s+","",v) in p]
  qa(bool(sourcePages[k]),"original plan PDF has "+k+" on page "+str(sourcePages[k]))
 pdf.close()
status="PASS_OFFICIAL_ESTAT_SCHOOL_RESPONDENT_PLAN__CENTRAL_PERSON_A_S_HOLD" if not ERROR else "FAIL_SOURCE_VERIFICATION"
result={"schema":"c01_fy2020_22_original_estat_survey_reporting_unit_v1",
 "recorded_at_jst":NOW,"status":status,"passed":not ERROR,"checks":len(CHECK),
 "errors":ERROR,"source_url":U,"original_sha256":sha,
 "archive_path":str(N.relative_to(R)),"evidence_pages_1based":sourcePages,
 "school_reports_fill_out_forms":"VERIFIED_OFFICIAL_SURVEY_PLAN",
 "survey_schools_sample_design":"ALL_SCHOOLS_IN_SCOPE_PER_OFFICIAL_PLAN",
 "published_reason_totals":"DERIVED_AGGREGATE_COUNTS",
 "government_retains_pupil_level_A_S_days":"NOT_VERIFIED",
 "MEXT_computes_joint_A_LT30_AplusS_GE30":"NOT_VERIFIED",
 "FY2020_2022_specific_survey_plan_version":"ORIGINAL_PLAN_AS_PUBLISHED_NOT_PROVEN_SAME_FOR_ALL_THREE_YEARS",
 "prior_primary_QA":"data/metadata/c01/c01_fy2020_2022_original_QA_register_granularity_bridge_hypothesis_20261202.json",
 "sent_email_or_microdata_request":False,"numerator_comparison":"HOLD","causal_analysis":"HOLD"}
OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
lines=["# C01 e-Stat原調査計画：学校回答単位の根拠と個人A/S日数保有の限界",
 "", "記録日時JST："+NOW,"監査結果："+status+"、検証"+str(len(CHECK))+"件、エラー"+str(len(ERROR))+"件。",
 "","## 原資料",
 "- e-Stat原調査計画PDF："+U,"- SHA256："+str(sha),"- 原本保存："+str(N.relative_to(R)),
 "","## 記載箇所（PDFの1ページ始まり）"]
for k,p in sourcePages.items():lines.append("- "+k+"：p"+",".join(map(str,p)))
lines+=["","## 証明できる範囲","公式調査計画は国公私立の学校を対象に調査票を配布・回収し、学校が回答を記入する方式を説明する。",
 "理由別長期欠席者数は学校回答・公開統計表として集計される。学校の生徒指導要録には欠席日数Aと出席停止・忌引き等Sの2欄が存在する（別資料の2020大阪公式Q&A）。",
 "**学校がA/S欄を使って選定することは、中央に生徒ごとの日数A/Sが送られて保存される証拠ではない**。",
 "年度別の個票データ項目、申出資格、匿名クロス集計可能性は未確定。",
 "原調査計画の公表版が2020～2022年度の三年度すべてに同内容で適用されたと断定しない。",
 "","## 必要な問い合わせ（未送信）",
 "学校から中央へ提出する元の電子調査票の2020～2022年度バージョンに、A/Sが生徒別・学校別集計別にどの粒度で含まれるか。",
 "A<30、A+S>=30の人数が元回答データから計算できるか、第三者には匿名集計のみの提供ができるか。",
 "集計不能なら元の回答変数・保有期限・資料の制約を確認する。","",
 "## 判定","COVID期分子の補正・年度横断率・因果推定：HOLD。","",
 "## 不一致",*ERROR]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"status":status,"checks":len(CHECK),"errors":ERROR,"sha256":sha,"evidence_pages":sourcePages},ensure_ascii=False))
if ERROR:raise SystemExit(1)
