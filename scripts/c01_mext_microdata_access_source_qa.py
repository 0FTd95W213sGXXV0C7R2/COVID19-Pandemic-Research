#!/usr/bin/env python3
"""C01: verifiable official MEXT secondary-use path for historical nonattendance microdata.

Directly retrieves and hashes original procedural MEXT PDF; checks indexed
official HTML for requirements; references already SHA-verified FY2017-25 item
request workbook. This tool does NOT submit an application, accept any data-use
terms, or store restricted school-level microdata in GitHub.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,re,time
import requests,fitz
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/mext_microdata_2026_application_procedure"
DOC=ROOT/"docs/C01_MEXT_NONATTENDANCE_MICRODATA_SECONDARY_USE_ACCESS_PATH_20261202.md"
OUT=DATA/"c01_mext_nonattendance_microdata_secondary_use_access_qa_20261202.json"
RAW.mkdir(parents=True,exist_ok=True)
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OFFICIAL="https://www.mext.go.jp/b_menu/toukei/mext_00005.html"
PDF="https://www.mext.go.jp/content/20260901-mxt_chousa01-000025822_1.pdf"
WORKBOOK="https://www.mext.go.jp/content/20260901-mxt_chousa01-000025822_8.xlsx"
CHECKS=[];ERRORS=[]
def qa(v,label):
 CHECKS.append({"test":label,"passed":bool(v)})
 if not v:ERRORS.append(label)
prior=json.loads((DATA/"c01_mext_fy2017_2025_original_item_application_matrix_scope_qa_20261202.json").read_text(encoding="utf-8"))
qa(prior["passed"],"year-by-year MEXT original workbook provenance audit passed")
qa(prior["original_archive"] is not None,"original workbook already retained in repository")
p=ROOT/prior["original_archive"]
qa(p.is_file(),"MEXT prior item application workbook original exists")
if p.is_file(): qa(hashlib.sha256(p.read_bytes()).hexdigest()==prior["source_sha256"],"previous item application original SHA256 integrity")
req=requests.Session()
req.headers.update({"User-Agent":"Mozilla/5.0 research-source-integrity/1.0"})
def load(url,signature):
 last=None
 for attempt in range(2):
  try:
   r=req.get(url,timeout=19)
   r.raise_for_status()
   if not r.content.startswith(signature):raise ValueError("unexpected primary source format")
   if len(r.content)>8_000_000:raise ValueError("unexpected oversized primary source")
   return r
  except Exception as exc:
   last=str(exc)
   if attempt==0:time.sleep(1)
 raise RuntimeError(url+" "+str(last))
# Official PDF is the SHA-confirmed original; page HTTP may carry bot interstitial.
# Only assert HTML claims when the text is present. Never silently treat an interstitial
# as the primary legal text or as negative evidence about the legal procedure.
h=load(OFFICIAL,b"")
document=h.text
soup=BeautifulSoup(document,"html.parser")
text=soup.get_text(" ",strip=True)
html_valid="調査票情報の二次的利用" in text and "事前相談" in text
qa(bool(h.content),"MEXT procedure page HTTP response received")
html_source_grade="OFFICIAL_HTML_NATIVE_TEXT_VERIFIED" if html_valid else "HTTP_RESPONSE_TEXT_INCOMPLETE_PDF_FALLBACK"
if html_valid:
 qa("統計法第33条の2第1項" in text,"special academic statistical use route described on official page")
 qa("オンサイト利用" in text,"academic access site restriction described on official page")
 qa("問行調査" in text and "年次・調査事項記入様式" in text,"year-by-item survey form listed")
 qa(WORKBOOK in document,"MEXT original year-item Excel linked")
 qa("承諾通知" in text,"approval precedes any provision")
else:
 print("NOTE MEXT HTML not reliable in Actions; use direct PDF source for mandatory checks.")
original=load(PDF,b"%PDF")
b=original.content
pdf=fitz.open(stream=b,filetype="pdf")
pages=[p.get_text("text") for p in pdf]
whole="".join(pages)
qa(len(pdf)>=20,"original complete MEXT operational code PDF present")
qa("第６" in whole and "事前相談" in whole,"official PDF contains Article33 prior consultation")
qa("第７" in whole and "申出" in whole,"official PDF includes application section")
qa("第８" in whole and "審査" in whole,"official PDF includes screening section")
qa("第10" in whole and "依頼書" in whole,"official PDF includes post-approval request")
qa("第11" in whole and "提供" in whole,"official PDF includes protected delivery section")
qa("第12" in whole and "利用後" in whole,"official PDF includes post-use requirements")
qa("秘密保護" in whole and "適正管理" in whole,"official PDF regulates privacy and secure management")
qa("調査票情報" in whole and "提供" in whole,"official PDF describes restricted survey microdata")
rawpath=RAW/"MEXT_20260901_statistical_article33_operational_rules_original.pdf"
rawpath.write_bytes(b)
qa(hashlib.sha256(rawpath.read_bytes()).hexdigest()==hashlib.sha256(b).hexdigest(),"archived operational rules SHA roundtrip")
qa(len(prior["year_rows"])==9,"source year-by-year records 2017–2025 retained")
status="PASS_OFFICIAL_SECONDARY_USE_PROCEDURE__ACCESS_NOT_GRANTED" if not ERRORS else "FAIL_SOURCE_QA"
decision={
 "schema":"c01_mext_official_article33_microdata_access_and_eligibility_qa_v1",
 "recorded_at_jst":JST,"passed":not ERRORS,"status":status,
 "check_count":len(CHECKS),"checks":CHECKS,"errors":ERRORS,
 "sources":{
  "MEXT_application_procedure":{"url":OFFICIAL,"source_role":"official current procedure web page","retrieved_html_sha256":hashlib.sha256(h.content).hexdigest(),"accessed_at_jst":JST,"HTML_source_grade":html_source_grade},
  "MEXT_operational_code":{"url":PDF,"source_role":"official procedural PDF original","sha256":hashlib.sha256(b).hexdigest(),"pages":len(pdf),"archive_path":str(rawpath.relative_to(ROOT))},
  "MEXT_item_request_attachment":{"url":WORKBOOK,"sha256":prior["source_sha256"],"archive_path":prior["original_archive"],"source_role":"FY-year-by-item application checklist not survey original"}
 },
 "eligibility":{
  "article33_paragraph1":"public bodies, their contractors, projects they subsidize and applicable joint academic projects may apply depending on legal basis",
  "article33_2":"academic advancement route onsite subject to separate screening and prior consultation",
  "individual_high_school_student_application":"NOT_VERIFIED_OFFICIAL_ACCEPTANCE_OR_ELIGIBILITY",
  "any_application_filed":False,"any_microdata_received":False,"any_approval_obtained":False,
  "MEXT_official_preconsultation":"chousa@mext.go.jp",
  "requires_secure_environment":True,
  "restricted_raw_microdata_on_public_GitHub":"PROHIBITED_PENDING_EXPLICIT_LEGAL_PERMISSION_AND_DEIDENTIFICATION_REVIEW"
 },
 "process":["official preconsultation with draft application","application form and Article 33 category supplement","management ledger","research output draft/table","security requirements","FY2017–2024 item-by-year attachment","formal application","review and decision","restricted provision under terms and custody","approved publication after disclosure checks","return/destruction/report"],
 "C01_data_scope_target":["FY2017-2024 actual long absence reported by ordinary elementary and lower secondary schools","FY2017-2024 upper secondary full/part-time courses","reference-year school definitions and denominator provenance","no access to identifiable student-level records claimed"],
 "unresolved":["FY2023 FY2024 blank respondent forms and submission instructions","exact data variables and aggregation level offered by MEXT","whether current student's application or school university joint research qualifies","whether school-level or municipal-level details are available for every FY and school type","any application approval","crossyear denominator harmonization and causal claims"],
 "analysis_rates_causal":"HOLD"
}
OUT.write_text(json.dumps(decision,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：不登校統計・調査票情報二次利用の公式手続／証拠監査","",
"記録（日本時間）："+JST,"結論："+status+"。検証"+str(len(CHECKS))+"件、エラー"+str(len(ERRORS))+"件。","",
"## 直接確認した文科省一次資料",
"- 文科省「調査票情報の二次的利用について」："+OFFICIAL,
"- 統計法第33条の運用に関する事務処理要綱PDF："+PDF,
"- 別添：申請年次・調査事項Excel："+WORKBOOK,
"- PDF SHA256："+hashlib.sha256(b).hexdigest(),
"- PDF原本："+str(rawpath.relative_to(ROOT)),
"- 申請別添原Excelの照合済SHA256："+prior["source_sha256"],"",
"## 手続と条件",
"- 事前相談、申出書（様式第1号）、属性別別紙、管理簿、利用目的・集計出力例、適正管理措置が必要。",
"- 本調査には「問行調査【申出書別添】利用年次・調査事項記入様式」が追加提出対象。",
"- 統計法33条1項の利用資格は公的機関や委託・補助研究等で区分される。33条の2には学術研究ルートがあるがオンサイト利用。",
"- 研究参加者の本人確認・研究場所・守秘・保管・成果公表・利用後の返却・報告が必要。",
"- 文科省相談窓口は chousa@mext.go.jp。申請、問い合わせメール送信、承諾、個票取得は未実施。",
"- 高校生の単独申請可否は公式資料だけでは確証がないため、**未確認**として維持する。資格を想定で断定しない。",
"- 学校別・市町村別データの実提供範囲と年度適用は審査前の段階では未確定。",
"- 非公開の学校別・個別統計レコードをGitHubの公開リポジトリにアップロードしない。",
"",
"## 次工程",
"- 指導教員・所属機関がある場合、統計法第33条と33条の2の適合性を文科省に事前相談。",
"- 申請までの間は公開の国公私立別・都道府県別集計と年次原表の定義検証を先行。",
"- FY2023/24学校用空欄原調査票は未取得のまま。分母を含む率・因果分析はHOLD。",
"",
"## QA不一致"]+ERRORS
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":JST,"checks":len(CHECKS),"errors":ERRORS,"PDF_SHA256":hashlib.sha256(b).hexdigest(),"status":status},ensure_ascii=False))
if ERRORS:raise SystemExit(1)
