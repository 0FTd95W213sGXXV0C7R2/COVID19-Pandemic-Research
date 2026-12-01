#!/usr/bin/env python3
"""C01: record 2023/24 nonattendance factor question changes with primary original provenance."""
import hashlib,json,re,time,unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz,requests

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/education/c01/tokyo_fy2023_2024_item_changes"
META=ROOT/"data/metadata/c01"
OUTPUT=META/"c01_fy2023_2024_nonattendance_factor_question_change_qa_20261202.json"
DOC=ROOT/"docs/C01_FY2023_2024_NONATTENDANCE_FACTOR_QUESTION_CHANGE_20261202.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
RAW.mkdir(parents=True,exist_ok=True)
checks=[];errors=[];originals=[];failures=[]
client=requests.Session()
client.headers["User-Agent"]="Mozilla/5.0 research-archive original statistical source audit"
def qa(value,label):
 checks.append({"description":label,"passed":bool(value)})
 if not value:errors.append(label)
def clean(t):return re.sub(r"\s+","",unicodedata.normalize("NFKC",t))
def archive(year,url):
 reason="unknown"
 for k in range(2):
  try:
   r=client.get(url,timeout=17)
   r.raise_for_status()
   if not r.content.startswith(b"%PDF") or len(r.content)>13000000:
    raise ValueError("Response is not a bounded PDF original")
   path=RAW/("FY"+str(year)+"_tokyo_annual_public_summary.pdf")
   path.write_bytes(r.content)
   pdf=fitz.open(stream=r.content,filetype="pdf")
   pages=[clean(p.get_text("text",sort=True)) for p in pdf]
   record={"year":year,"document_role":"TOKYO_PUBLISHED_SURVEY_RESULT_NOT_ORIGINAL_BLANK_SCHOOL_QUESTIONNAIRE",
           "source_url":url,"redirected_url":r.url,"source_sha256":hashlib.sha256(r.content).hexdigest(),
           "archive_path":str(path.relative_to(ROOT)),"bytes":len(r.content),"pages":len(pdf)}
   originals.append(record)
   return record,pages
  except Exception as e:
   reason=str(e)
   if k==0:time.sleep(1)
 failures.append({"year":year,"source_url":url,"error":reason})
 return None,None
URL23="https://www.kyoiku.metro.tokyo.lg.jp/press/press_release/2024/files/release20241031_02/gaiyou.pdf"
URL24="https://www.kyoiku.metro.tokyo.lg.jp/documents/d/kyoiku/2025-10-27-135354-755"
x23,p23=archive(2023,URL23)
qa(x23 is not None,"FY2023 Tokyo original published summary archived")
if p23:
 alltext="".join(p23)
 for term in ("令和5年度","不登校児童・生徒について把握した事実","不登校の要因","当てはまる項目を全て回答"):
  qa(clean(term) in alltext,"FY2023 PDF native text: "+term)
 pageids=[i for i,t in enumerate(p23) if "不登校の要因" in t and "把握した事実" in t and "変更点" in t]
 qa(len(pageids)>0,"FY2023 PDF explicitly explains 2022/23 instrument change")
 if pageids:
  idx=pageids[0];t=p23[idx];start=t.find("不登校の要因")
  x23["original_source_change_page_1based"]=idx+1
  x23["native_text_window"]=t[max(0,start-90):start+540]
x24,p24=archive(2024,URL24)
if p24:
 alltext="".join(p24)
 for term in ("令和6年度","不登校児童生徒について把握した事実","左記に該当なし"):
  qa(clean(term) in alltext,"FY2024 PDF native text: "+term)
 pageids=[i for i,t in enumerate(p24) if "左記に該当なし" in t]
 if pageids:
  idx=pageids[0];t=p24[idx];start=t.find("左記に該当なし")
  x24["original_source_change_page_1based"]=idx+1
  x24["native_text_window"]=t[max(0,start-200):start+220]
registered=json.loads((META/"c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").read_text(encoding="utf-8"))
years={int(x["fiscal_year"]):x for x in registered["documents"]}
for y in (2022,2023,2024):
 qa(y in years and bool(years[y]["sha256"]),"Original MEXT report registered FY"+str(y))
audit={"schema":"c01_2023_2024_nonattendance_factors_questionnaire_item_break",
 "recorded_at_jst":NOW,"passed":not errors,"checks":len(checks),"errors":errors,
 "archived_original_count":len(originals),"originals":originals,"failed_downloads":failures,
 "2022_to_2023":{
   "FY2022":"predominant cause one plus up to two alternative factors",
   "FY2023":"all observed facts multiple selection",
   "observed_original":"FY2023 Tokyo official survey-results report (not the original school response form)" if x23 else "web-accessible official source text, not SHA-certified",
   "is_same_indicator":False,"direct_crossyear_factor_analysis":"HOLD"},
 "2023_to_2024":{
   "FY2024_change":"Item 15 none-of-the-above added",
   "source_grade":"ORIGINAL_PDF_SHA_VERIFIED" if x24 else "WEB_PUBLISHED_OFFICIAL_PDF_TEXT_ONLY",
   "impact_on_category_response_rates":"UNKNOWN",
   "direct_crossyear_factor_analysis":"HOLD"},
 "statistical_scope_warning":"Questionnaire item change is a different concept from underlying 30-day long-absence threshold.",
 "national_report_urls":{str(y):years[y]["official_url"] for y in (2022,2023,2024)},
 "not_original_school_response_questionnaires":True,
 "annual_student_count_and_rates":"HOLD","causal":"HOLD",
 "FY2023_FY2024_blank_school_questionnaires":"NOT_YET_VERIFIED"}
OUTPUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：FY2023・FY2024 不登校要因の調査設問の改訂","",
"記録（JST）："+NOW,"監査 "+str(len(checks))+"件、エラー "+str(len(errors))+"件、原PDF保存 "+str(len(originals))+"件。","",
"## 出典で直接確認できる項目",
"- 2022年度まで、要因を主な1項目とその他2項目まで選ぶ方式。",
"- 2023年度から、把握した事実に当てはまる項目を全て回答する複数回答方式。",
"- 2024年度の都教育委員会資料によれば、15番『左記に該当なし』を追加。",
"- 前二者は定義上同一の指標ではなく、2022→2023要因割合の単純比較不可。",
"- 2023→2024も選択肢追加による回答影響は未測定。無調整比較を保留。",
"- この設問の改訂は、長期欠席の30日判定や不登校理由別人数の規則とは別の変数。",
"",
"## 原本の証拠区分"]
for o in originals:
 lines.append("- FY"+str(o["year"])+": "+o["source_url"]+" SHA256 "+o["source_sha256"]+" "+o["archive_path"])
lines+=["","## 追加出典",
"東京都FY2023：https://www.kyoiku.metro.tokyo.lg.jp/press/press_release/2024/files/release20241031_02/gaiyou.pdf",
"東京都FY2024：https://www.kyoiku.metro.tokyo.lg.jp/documents/d/kyoiku/2025-10-27-135354-755",
"文科省調査概要：https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/gaiyou/chousa/1267368.htm",
"",
"## 失敗した原本取得"]+[str(x) for x in failures]+["",
"## 未解決",
"年度別の学校用空欄調査票・実施要領（FY2023/24）は独立に取得・検証する。最新年度の報告書で過去年度の調査票を代用しない。",
"不登校の要因別率・年度横断の構成比比較・因果推定はHOLD。",
"",
"## チェックエラー"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"checks":len(checks),"errors":errors,"archived_pdfs":len(originals),"failures":failures},ensure_ascii=False))
if errors:raise SystemExit(1)
