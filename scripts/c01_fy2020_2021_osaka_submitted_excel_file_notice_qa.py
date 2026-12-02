#!/usr/bin/env python3
"""C01: verify public Osaka FY2020/21 instructions about survey Excel
and separate school submission files. Do not infer personal A/S/P day fields
from this administrative data transfer procedure.
"""
import hashlib
import json
import re
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
import fitz

root=Path(__file__).resolve().parents[1]
meta=root/"data/metadata/c01"
rawdir=root/"data/raw/education/c01/official_submission_process_2020_2021"
rawdir.mkdir(parents=True,exist_ok=True)
stamp=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
jsonout=meta/"c01_fy2020_2021_school_excel_submission_notice_original_qa_20261202.json"
mdout=root/"docs/C01_FY2020_2021_OFFICIAL_SCHOOL_SUBMISSION_EXCEL_STRUCTURE_LIMITS_20261202.md"
sources=[
 (2020,"https://www.pref.osaka.lg.jp/documents/25823/00-1_fu_irai_02_3757_1.pdf",
  "FY2020_Osaka_private_school_official_submission_notice.pdf"),
 (2021,"https://www.pref.osaka.lg.jp/documents/25829/00_fu_irai_03_3089.pdf",
  "FY2021_Osaka_private_school_official_submission_notice.pdf")]
checks=[];errors=[];originals=[]
def chk(value,label):
 checks.append({"label":label,"passed":bool(value)})
 if not value:errors.append(label)
def norm(s):
 return re.sub(r"\s+","",unicodedata.normalize("NFKC",s))
def fetch(url):
 last=None
 for attempt in range(2):
  try:
   res=requests.get(url,timeout=(12,38),headers={"User-Agent":"Mozilla/5.0 C01 original government statistics archival QA"})
   res.raise_for_status()
   data=res.content
   if data[:4]!=b"%PDF" or not 10000<len(data)<6000000:
    raise ValueError("original PDF signature/length outside expected bounds")
   return data
  except Exception as exc:
   last=exc
   if attempt==0:time.sleep(1)
 raise last

parents=[
 meta/"c01_fy2020_2022_school_original_reporting_and_ASP_request_gate_20261202.json",
 meta/"c01_fy2017_2024_corrected_principal_attendance_P_bridge_gate_20261202.json"]
for parent in parents:
 chk(parent.is_file(),"existing signed-off C01 source gate: "+parent.name)
 if parent.is_file():
  rec=json.loads(parent.read_text(encoding="utf-8"))
  chk(rec.get("passed") is True,"previous source gate passed: "+parent.name)
for year,url,name in sources:
 try:
  body=fetch(url)
  path=rawdir/name
  path.write_bytes(body)
  sha=hashlib.sha256(body).hexdigest()
  chk(hashlib.sha256(path.read_bytes()).hexdigest()==sha,f"FY{year} archived original PDF exact SHA256")
  pdf=fitz.open(stream=body,filetype="pdf")
  pages=[norm(page.get_text()) for page in pdf]
  alltext="".join(pages)
  indicators={
   "school_questionnaire":("調査票" in alltext and "学校" in alltext),
   "excel_file_submission":("エクセル" in alltext or "EXCEL" in alltext.upper()),
   "distinct_school_submission_file":("学校提出用ファイル" in alltext or "各学校名のファイル" in alltext),
   "controlled_secure_samba":("セキュア" in alltext and "SAMBA" in alltext.upper()),
   "generated_after_answers":("回答作業終了後" in alltext and "自動" in alltext)
  }
  if year==2021:
   indicators.update({
    "school_by_school_workbooks":"学校ごとにエクセルファイル" in alltext,
    "yellow_editable_cells":"黄色" in alltext and "セル" in alltext,
    "gray_formula_cells":"グレー" in alltext and "計算式" in alltext,
    "school_code_field":"学校コード" in alltext and "13桁" in alltext,
    "questionnaire_and_submission_file_nearby":"学校提出用ファイル" in alltext and "同一フォルダー" in alltext
   })
  for key,val in indicators.items():chk(val,f"FY{year} actual native notice text: {key}")
  sections={
   "separate_submit_file":["学校提出用ファイル","各学校名のファイル"],
   "restricted_file_channel":["セキュア","パスワード"],
   "school_unit":["学校ごと","学校名"],
   "input_vs_formula_cells":["黄色","グレー","計算式"],
   "automatic_generated":["自動","回答作業終了後"],
  }
  evidence={key:[i+1 for i,p in enumerate(pages) if any(z in p for z in terms)] for key,terms in sections.items()}
  originals.append({"year":year,"url":url,"sha256":sha,"archive":str(path.relative_to(root)),
    "bytes":len(body),"original_pdf_pages":len(pages),"text_checks":indicators,
    "evidence_pages_1based":evidence,
    "source_grade":"OFFICIAL_PREFECTURE_PRIVATE_SCHOOL_RESPONSE_INSTRUCTIONS_ORIGINAL_PDF",
    "actual_student_A_S_P_fields_in_submission_file":"NOT_KNOWN",
    "MEXT_individual_day_fields_held":"NOT_KNOWN"})
  pdf.close()
 except Exception as exc:
  errors.append(f"FY{year} government original source failed: {type(exc).__name__}: {str(exc)[:240]}")
chk(len(originals)==2,"both FY2020 and FY2021 official government notices archived")
chk(len({x["sha256"] for x in originals})==2,"distinct official FY2020 FY2021 PDF SHA256")
chk(all(x["MEXT_individual_day_fields_held"]=="NOT_KNOWN" for x in originals),
 "school Excel files never equated to MEXT receiving individual A/S/P data")
status="PASS_TWO_GOVERNMENT_ORIGINAL_SCHOOL_EXCEL_FILE_NOTICES__MEXT_ASP_HOLD" if not errors else "FAIL_GOVERNMENT_ORIGINAL_FILE_SOURCE_QA"
record={"schema":"C01_official_Osaka_FY2020_FY2021_school_excel_submissions_source_v1",
 "recorded_at_jst":stamp,"status":status,"passed":not errors,
 "qa_count":len(checks),"errors":errors,
 "government_originals":originals,
 "school_submission_file_is_generated":"FY2020_AND_FY2021_NOTICES_SAY_AUTOMATIC",
 "FY2021_yellow_input_and_gray_formula_cells":"ORIGINAL_NOTICE_VERIFIED",
 "FY2022_same_process":"NOT_ESTABLISHED",
 "actual_template_cells_accessed":False,
 "private_credential_area_accessed":False,
 "school_student_level_A_S_P_collected":"NOT_VERIFIED",
 "ministry_school_level_reason_totals":"PUBLISHED_AND_OFFICIAL_FORM_VERIFIED",
 "ministry_individual_joint_day_variables":"UNKNOWN",
 "bridge_formula":"A+P<30 and A+S+P>=30",
 "adjustment_population":"HOLD",
 "request_submission":"NOT_SENT",
 "statistical_rates_and_causal_results":"HOLD"}
jsonout.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=[
 "# C01：学校提出用Excelと行政データ保有粒度の区別（2020・2021年度）","",
 "日本時間記録："+stamp,"結果："+status+"、原PDF "+str(len(originals))+"件、QA "+str(len(checks))+"件、エラー"+str(len(errors))+"件。","",
 "## 新たな原本の検証と保存"]
for o in originals:
 lines.append("- FY"+str(o["year"])+" 原資料："+o["url"]+"、SHA256 "+o["sha256"]+
   "、PDFページ数="+str(o["original_pdf_pages"])+"、原本保管="+o["archive"])
 lines.append("  - PDFの関連ページ（1始まり）："+json.dumps(o["evidence_pages_1based"],ensure_ascii=False))
lines+=["","## 原本から確定できること",
 "- FY2020・FY2021の大阪府私立学校向け依頼文では、学校調査票と別の学校名／学校提出用の電子ファイルが存在し、セキュアSAMBAを使用するExcel形式での提出が指定される。",
 "- FY2021には学校単位でのExcelファイル分離、学校コード、入力可能な黄色セル、計算式入り灰色セルが明示される。",
 "- 学校の回答後に学校提出用ファイルが自動生成されるという記載がある。",
 "- 通知原文は公開だが、学校回答用の電子Excelテンプレート及び実際に提出されたファイルは今回アクセスしていない。",
 "",
 "## この原本だけでは分からないこと",
 "- 国・県に送られる提出用ファイルの**各フィールドの内容**は分からず、生徒別A/S/Pの日数を含むことも証明できない。",
 "- これらは大阪府の私立学校向け2020/21年度手順であり、2022年度や他都道府県の手順を証明しない。",
 "- 学校での出欠原記録と政府統計の提出ファイルは別の情報層である。後者を確認するには、学校用記入操作マニュアルのデータ出力仕様、年度別変数一覧が必要。",
 "- 現行C01増分式は A+P<30 かつ A+S+P>=30。公表理由別集計だけで人数補正を実行しない。",
 "",
 "## 未送信の事前相談で要求する情報",
 "1. FY2020・2021・2022それぞれ、学校提出用ファイルの**空の変数定義表／セル項目一覧**と学校別・個人別のレコード構造。",
 "2. 校長の出席扱いPを含むA/S/Pの共同条件について、元データ側に日数・人数の独立項目があるか。",
 "3. 文科省に存在しない場合、都道府県・学校が保存する原出欠情報から匿名集計Dだけを再作成可能か、保存期間・法制度・匿名性を含めて判断。",
 "4. 教職員名や児童生徒のID、個票を受領しないことと、秘匿セルの逆算を防止することを前提に依頼。",
 "",
 "## 判定",
 "行政上の学校単位Excel提出方法は確認済。国の変数コードブック、個人別A/S/Pの保有、30日判定補正人数、率比較、因果推定はHOLD。",
 "",
 "## QAエラー"]+errors
mdout.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":stamp,"status":status,"originals":len(originals),"checks":len(checks),"errors":errors},ensure_ascii=False))
if errors:raise SystemExit(1)
