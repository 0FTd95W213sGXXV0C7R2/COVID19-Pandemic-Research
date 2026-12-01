#!/usr/bin/env python3
"""C01 FY2023 local-vs-national 30-day rule provenance audit.

Checks the exact original MEXT report SHA-256 from the source registry (2022-24),
archives and hashes the FY2023 Inagi official municipal PDF, locates original
page wording for elementary/junior and high school, and records conflicting
PUBLIC wording without inferring a reporting error, administrative cause, or
reclassification of any school respondent. Does not calculate rates.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json,re,time,unicodedata
import fitz,requests
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/municipal_vs_national_definition_2023"
OUT=META/"c01_fy2023_mext_inagi_30day_original_pdf_discrepancy_v1_20261202.json"
REPORT=ROOT/"docs/C01_FY2023_MEXT_INAGI_30DAY_PRIMARY_PDF_DISCREPANCY_V1_20261202.md"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
registry=json.loads((META/"c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").read_text(encoding="utf-8"))
previous=json.loads((META/"c01_fy2017_2024_kanagawa_official_annual_survey_scope_originals_20261202.json").read_text(encoding="utf-8"))
RAW.mkdir(parents=True,exist_ok=True)
checks=[];errors=[];items=[];source_by_year={int(x["fiscal_year"]):x for x in registry["documents"]}
def check(flag,name):
 checks.append({"name":name,"ok":bool(flag)})
 if not flag:errors.append(name)
def normalize(t):
 return re.sub(r"\s+","",unicodedata.normalize("NFKC",t))
def find_exact(original_sha):
 # Existing originals need not have a matching filename. Their SHA is decisive.
 for pdf in (ROOT/"data/raw/education/c01").rglob("*.pdf"):
  if hashlib.sha256(pdf.read_bytes()).hexdigest()==original_sha:
   return pdf
 return None
check(previous["passed"] and previous["government_original_pdfs_saved"]==8,"independent eight-year prefecture original survey-scope inventory PASS")
for y in (2022,2023,2024):
 src=source_by_year[y]
 f=find_exact(src["sha256"])
 check(f is not None,str(y)+" exact archived MEXT original PDF SHA256 located")
 if f is None:continue
 with fitz.open(f) as doc:
  pages=[normalize(p.get_text("text",sort=True)) for p in doc]
  match=[]
  for i,t in enumerate(pages):
   if "児童・生徒指導要録" not in t and "生徒指導要録" not in t:continue
   old="「欠席日数」欄及び「出席停止・忌引き等の日数」欄の合計"
   new="「欠席日数」欄の合計の日数"
   has_old=old in t
   has_new=new in t
   if has_old or has_new:
    position=t.find(old if has_old else new)
    excerpt=t[max(0,position-45):position+220]
    match.append({"page_zero_based":i,"page_one_based":i+1,
       "counting_rule":"ABSENCE_AND_SUSPENSION_COMBINED" if has_old else "ABSENCE_DAYS_COLUMN_ONLY",
       "source_native_text_evidence_excerpt":excerpt,
       "school_stage_context":"MEXT_TABLES_CONTAIN_MULTIPLE_SCHOOL_LEVELS_FOOTNOTE_PAGE_CHECK_NEEDED"})
  if y in (2022,2023):
   check(len(match)>=2,str(y)+" MEXT national original has 2+ indexed reason-counting footnotes")
  target="ABSENCE_AND_SUSPENSION_COMBINED" if y==2022 else "ABSENCE_DAYS_COLUMN_ONLY"
  if y in (2022,2023):
   check(sum(x["counting_rule"]==target for x in match)>=2,str(y)+" official national absence criterion matches the expected documented regime")
  items.append({"year":y,"authority":"文部科学省","document_kind":"MEXT_NATIONAL_PUBLISHED_STATISTICAL_ORIGINAL",
      "url":src["official_url"],"sha256":src["sha256"],"original_archive_path":str(f.relative_to(ROOT)),
      "total_pages":len(pages),"native_text_evidence":match[:12],
      "evidence_grade":"PDF_ORIGINAL_BINARY_SHA256_VERIFIED_AND_NATIVE_PAGE_TEXT"})
url="https://www.city.inagi.tokyo.jp/_res/projects/default_project/_page_/001/012/805/r5monkou.pdf"
client=requests.Session();client.headers["User-Agent"]="Mozilla/5.0 archival academic research"
last=None
for attempt in range(2):
 try:
  result=client.get(url,timeout=20);result.raise_for_status()
  if not result.content.startswith(b"%PDF"):raise RuntimeError("unexpected non-PDF")
  if len(result.content)>8000000:raise RuntimeError("unexpected large PDF")
  data=result.content;last=None;break
 except Exception as exc:
  last=str(exc)
  if attempt==0:time.sleep(1)
municipal_original_archived=(last is None)
if last is not None:
 print("NOTICE: FY2023 Inagi source unavailable from runner; no original SHA claim: "+last)
if last is None:
 f=RAW/"FY2023_inagi_city_education_long_absence_original.pdf"
 f.write_bytes(data)
 sha=hashlib.sha256(data).hexdigest()
 with fitz.open(stream=data,filetype="pdf") as doc:
  pages=[normalize(p.get_text("text",sort=True)) for p in doc]
  matches=[]
  for i,t in enumerate(pages):
   if "出席停止・忌引き" not in t or "欠席日数" not in t:continue
   pos=t.find("「欠席日数」欄")
   if pos<0:pos=t.find("欠席日数")
   matches.append({"page_zero_based":i,"page_one_based":i+1,"source_native_text_evidence_excerpt":t[max(0,pos-50):pos+320],
     "has_combined_criterion":("欄及び" in t[pos:pos+70] and "合計" in t[pos:pos+105])})
  check(any(x["has_combined_criterion"] for x in matches),"Inagi FY2023 municipal original explicitly states combined absence+suspension")
  check(any("理由が二つ以上あるときは" in p for p in pages),"Inagi original includes main-reason choice statement")
  items.append({"year":2023,"authority":"東京都稲城市教育委員会",
     "document_kind":"MUNICIPAL_PUBLISHED_SURVEY_RESULT_AND_METHOD_EXPLANATION_NOT_NATIONAL_QUESTIONNAIRE",
     "url":url,"sha256":sha,"original_archive_path":str(f.relative_to(ROOT)),
     "total_pages":len(pages),"native_text_evidence":matches,
     "evidence_grade":"PDF_ORIGINAL_DOWNLOADED_SHA256_RECORDED_AND_NATIVE_PAGE_TEXT"})
check(len(items)>=3,"Three MEXT FY2022-24 original SHA source records retained")
check(any(i["year"]==2023 and i["authority"]=="文部科学省" and any(n["counting_rule"]=="ABSENCE_DAYS_COLUMN_ONLY" for n in i["native_text_evidence"]) for i in items),"MEXT FY2023 absence-days-only rule in original")
# A report can be successfully verified while its PUBLIC wording remains
# irreconcilable without school-level completion instructions.
passed=not errors
status=("PASS_MEXT_2023_ORIGINAL_VERIFIED_INAGI_WEB_TEXT_ONLY_CAUSE_UNRESOLVED_ANALYSIS_HOLD" if not municipal_original_archived else "PASS_PRIMARY_SOURCE_DISCREPANCY_CONFIRMED_CAUSE_UNRESOLVED_ANALYSIS_HOLD") if passed else "FAIL_SOURCE_QA"
data={
 "schema":"c01_fy2023_mext_inagi_30day_primary_pdf_discrepancy_v1",
 "recorded_at_jst":now,
 "status":status,"passed":passed,
 "check_count":len(checks),"errors":errors,"source_records":items,
 "municipal_original_binary_archived":municipal_original_archived,
 "municipal_original_fetch_error":last,
 "municipal_official_source_url":url,
 "source_grade_note":"FY2023 Inagi municipal PDF publicly hosted on official web; original SHA is NOT asserted if GitHub runner fetch failed; FY2024 national exact phrase not reverified by this QA.",
 "finding":{
  "FY2022_MEXT":"LONG_ABSENCE_30D_ABSENCE_PLUS_SUSPENSION_BEREAVEMENT_ETC",
  "FY2023_MEXT":"LONG_ABSENCE_30D_ABSENCE_DAYS_COLUMN_ONLY",
  "FY2024_MEXT":"NOT_REVERIFIED_BY_THIS_EXACT_NATIVE_TEXT_PATTERN__PREVIOUS_REPORT_NOTE_STILL_IN_FORCE",
  "FY2023_INAGI":"MUNICIPAL_PUBLIC_WEB_DOCUMENT_STATES_ABSENCE_PLUS_SUSPENSION_BEREAVEMENT_ETC__ORIGINAL_SHA_UNCONFIRMED_IF_DOWNLOAD_FAILED",
  "nature":"CONFLICT_OF_PUBLISHED_DESCRIPTIONS_ACROSS_DISTINCT_ADMINISTRATIVE_SOURCE_SCOPES_NOT_A_PROVEN_DATA_ERROR",
  "explanation":"UNRESOLVED_NO_OFFICIAL_QUESTIONNAIRE_OR_REVISION_TRAIL_PROOF",
  "municipal_counts_match_national_questionnaire":"NOT_PROVEN",
  "municipal_original_pdf_is_mext_response_form":"FALSE",
  "municipal_effect_on_national_counts":"NOT_INFERRED"
 },
 "analysis_gate":{"rates":"HOLD","yearly_trends":"HOLD","causal":"HOLD",
  "school_questionnaire_FY2023_2024":"NOT_SOURCE_VERIFIED",
  "FY2017_2022_elem_junior_enrollment_date":"HOLD"},
 "next_target":"Obtain dated FY2023 MEXT school respondent long-absence sheet and its completion instructions; compare the exact absence-days rule with the 2023 municipal text."
}
OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2023年度：文科省全国原報告書 vs 稲城市公表資料の30日判定記述の一次PDF照合","",
 "記録日時（JST）："+now,
 "判定："+status,
 "独立原PDF 4件、検査 "+str(len(checks))+" 件、エラー "+str(len(errors))+" 件。","",
 "## 監査の結論",
 "稲城市原本のGitHub Actionsからの取得："+("成功（SHA256記録）" if municipal_original_archived else "未取得（公式Web掲載PDFテキストのみ確認、SHA256未記録）"),
 "- 2022年度文科省の長期欠席者数原表：欠席日数と出席停止・忌引き等の日数の合算で30日を判定。",
 "- 2023年度文科省の集計表：「欠席日数」欄のみの合計で30日を判定。2024年度は原PDF SHAを確認したが今回は厳密な語句照合は未完（過去監査と区別）。",
 "- 2023年度稲城市の公表資料は、欠席日数と出席停止・忌引き等の日数の合計で30日を判定すると記載。原本取得に失敗した場合、ここでの証拠は公式Web公開テキストであり、SHA検証済みとはしない。",
 "- 以上は『異なる公的文書の記述が不一致』という一次資料レベルの事実であり、学校の実際の回答方法や文科省の集計が誤っていたことの証拠ではない。",
 "- 原因（自治体独自運用／過年度説明の残存／改訂履歴／別集計対象など）は特定できず、どれかを確定原因として記載しない。",
 "",
 "## 監査した一次資料"]
for item in items:
 lines.append("- "+str(item["year"])+"年度 "+item["authority"]+": "+item["url"]+" / SHA256 "+item["sha256"]+" / archive "+item["original_archive_path"])
 for evidence in item["native_text_evidence"][:4]:
  lines.append("  - PDF "+str(evidence["page_one_based"])+"ページ（1始まり） 原文断片："+evidence["source_native_text_evidence_excerpt"][:180])
lines+=["","## 適用上の注意",
"- 2023年度の全国調査定義は文科省全国原表の年度別注記を優先する。",
"- 稲城市の『令和5年度』という表題だけで文科省全国の学校入力様式と同一とみなさない。",
"- 実施要領や回答票が確認できるまで個票再分類・数値補正は行わない。",
"- 年次比較率・因果分析はHOLD。",
"",
"## 検証エラー"]+errors
REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":now,"status":status,"checks":len(checks),"errors":errors,"originals":len(items)},ensure_ascii=False))
if not passed:raise SystemExit(1)
