#!/usr/bin/env python3
"""C01 independently archive 2017–2024 original prefectural annual survey-scope notices.

These public authorities' survey-target documents are NOT school respondent
questionnaires; the evidence boundary is explicit. Match each year and SHA.
"""
import hashlib,json,re,time,unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
import fitz,requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/education/c01/kanagawa_annual_survey_scope_2017_2024"
META=ROOT/"data/metadata/c01"
OUT=META/"c01_fy2017_2024_kanagawa_official_annual_survey_scope_originals_20261202.json"
DOC=ROOT/"docs/C01_FY2017_2024_KANAGAWA_YEAR_SPECIFIC_SURVEY_SCOPE_ORIGINALS_20261202.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
LANDING="https://www.pref.kanagawa.jp/docs/v3p/ijime-bouryoku/kanamonkou.html"
RAW.mkdir(parents=True,exist_ok=True)
S=requests.Session()
S.headers.update({"User-Agent":"Mozilla/5.0 (academic archival source verification)","Accept":"application/pdf,text/html,*/*"})
label_by_year={2017:"平成29年度調査内容",2018:"平成30年度調査内容",2019:"令和元年度調査内容",2020:"令和2年度調査内容",2021:"令和3年度調査内容",2022:"令和4年度調査内容",2023:"令和5年度調査内容",2024:"令和6年度調査内容"}
errors=[];checks=0;records=[];notes=[]
def chk(value,msg):
 global checks
 checks+=1
 if not value:errors.append(msg)
def fetch(url):
 for attempt in range(2):
  try:
   z=S.get(url,timeout=18);z.raise_for_status()
   if len(z.content)>12_000_000:raise RuntimeError("oversize")
   return z
  except Exception as e:
   err=str(e)
   if attempt==0:time.sleep(1)
 raise RuntimeError(err)
try:
 page=fetch(LANDING)
 soup=BeautifulSoup(page.content,"html.parser")
 anchors=[(a.get_text(" ",strip=True),urljoin(page.url,a["href"])) for a in soup.find_all("a",href=True)]
except Exception as e:raise RuntimeError("Cannot obtain authoritative official 2017–24 annual index: "+str(e))
for year,label in label_by_year.items():
 matches=[(t,u) for t,u in anchors if re.sub(r"\s+","",t).startswith(label)]
 chk(len(matches)==1,str(year)+" exactly one source-year survey target notice")
 if len(matches)!=1:continue
 title,url=matches[0]
 try:
  response=fetch(url)
  data=response.content
  chk(data.startswith(b"%PDF"),str(year)+" actual government PDF")
  if not data.startswith(b"%PDF"):continue
  path=RAW/("FY"+str(year)+"_kanagawa_official_survey_target_scope.pdf")
  path.write_bytes(data)
  sha=hashlib.sha256(data).hexdigest()
  doc=fitz.open(stream=data,filetype="pdf")
  texts=[re.sub(r"\s+","",unicodedata.normalize("NFKC",p.get_text("text",sort=True))) for p in doc]
  blob="".join(texts)
  found={k:k in blob for k in ("長期欠席","高等学校","小学校","中学校")}
  for k,v in found.items():
   if k=="小学校" and year==2017:
    chk("小・中学校" in blob,str(year)+" original scope uses combined 小・中学校 designation")
   else:
    chk(v,str(year)+" original annual survey scope "+k)
  yearterm=(str(year-2018) if year>=2019 else str(year-1988))
  # Source YEAR is established by the dated government index link, not this numeral.
  rec={
   "fiscal_year":year,"government":"神奈川県教育委員会",
   "document_class":"PREFECTURE_OFFICIAL_ANNUAL_SURVEY_SCOPE_NOTICE_NOT_SCHOOL_QUESTIONNAIRE",
   "official_landing_url":LANDING,
   "source_label":title,
   "official_original_pdf_url":url,
   "resolved_url":response.url,
   "archive_path":str(path.relative_to(ROOT)),
   "sha256":sha,"bytes":len(data),"pages":len(texts),"native_text_contains":found,
   "source_page_0based_with_long_absence":[i for i,t in enumerate(texts) if "長期欠席" in t][:10],
   "school_form_eligibility_verified":False,
   "scope_boundary":"Kanagawa public schools and locally added questions; not identical to MEXT nationwide school response form."
  }
  records.append(rec)
 except Exception as e:
  errors.append(str(year)+" "+str(e))
chk(len(records)==8,"all eight year-specific original notices archived")
chk(len({r["fiscal_year"] for r in records})==8,"eight unique fiscal years")
chk(len({r["sha256"] for r in records})==8,"distinct original survey notices")
# Cross-source difference discovered in municipal FY2023 published summary:
# do not transform it into a claim of a nationwide 2023 rule. The statement
# is deliberately flagged for further original school questionnaire audit.
notes.append({
 "issue":"FY2023 municipal public summary can retain combined-days language whereas FY2023 MEXT official national original result footnote says absence-days only",
 "municipal_context":"https://www.city.inagi.tokyo.jp/_res/projects/default_project/_page_/001/012/805/r5monkou.pdf",
 "national_original_context":"https://www.mext.go.jp/content/20241031-mxt_jidou02-100002753_1_2.pdf",
 "evidence_level":"PUBLIC_DOCUMENT_TEXT_SEARCH_CONTRAST_ONLY_NOT_RECONCILED_WITH_SCHOOL_QUESTIONNAIRE",
 "status":"FLAG_FOR_TARGETED_NATIONAL_FORM_AND_LOCAL_REPORT_SOURCE_VERSIONS_AUDIT",
 "prohibited_inference":"Do not adopt the local historical summary's combined-days wording as national FY2023 counting logic."
})
result={
 "schema":"c01_2017_2024_kanagawa_independent_annual_scope_original_source_inventory_v1",
 "recorded_at_jst":NOW,"passed":not errors,"checks":checks,"errors":errors,
 "government_original_pdfs_saved":len(records),"records":records,
 "reference_scope":"Prefecture annual scope notices; MEXT-specific original questionnaire/form not supplied by these notices",
 "FY2017_2018_2023_2024_school_response_questionnaire":"HOLD_NOT_CERTIFIED_BY_QUESTIONNAIRE",
 "FY2020_2022_original_form_gate":"See previously SHA-certified 2020 Osaka, 2021 Osaka, 2022 Mie source records",
 "national_vs_local_instruction_discrepancy":notes,
 "FY2017_2024_rates_trends_causal":"HOLD",
 "FY2017_2022_elementary_junior_absenteeism_reference_date":"HOLD"
}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2017–2024年度県公式『調査内容（調査対象）』8年度一次原PDFの保存監査","",
"記録日時（日本時間）："+NOW,
"結果："+("PASS" if not errors else "FAIL")+
"。検査"+str(checks)+"項目、原本"+str(len(records))+"件、不一致"+str(len(errors))+"件。","",
"## 正本の証拠区分",
"神奈川県教育委員会の年度別「調査内容（調査対象）について」を取得。これは年度別の県公表調査対象資料であり、学校が回答した原調査票ではない。県独自の追加調査項目が存在するため、文科省全国の学校回答用調査票と混同しない。",
"",
"## 原本・SHA256"]
for r in records:lines.append("- "+str(r["fiscal_year"])+"年度: "+r["official_original_pdf_url"]+" / SHA256 "+r["sha256"]+" / "+r["archive_path"]+" / pages="+str(r["pages"]))
lines+=["","## FY2023定義の出典差（追加照合必須）",
"2023年度の稲城市公表資料には欠席日数＋出席停止・忌引き等の日数に関する説明がある。一方、文科省2023年度全国原報告書には『欠席日数』欄のみの30日基準が記載。出典を混合しない。これは公表資料の用語差であり、どちらかの個別学校集計の誤りとはまだ断定しない。",
"- 稲城市資料：https://www.city.inagi.tokyo.jp/_res/projects/default_project/_page_/001/012/805/r5monkou.pdf",
"- 文科省原報告書：https://www.mext.go.jp/content/20241031-mxt_jidou02-100002753_1_2.pdf",
"",
"## 分析停止・次工程",
"- 2017–18、2023–24年度の学校回答用原調査票（年度・学校種に対応）は未取得。対象範囲通知を回答票とみなさない。",
"- 2023・2024年度の『欠席日数』欄と校長出席扱いの境界を、学校回答用調査票・実施要領から照合する。",
"- 在籍分母基準日と全国調査原票の同一性、理由分類の長期的な無変更、因果分析の採用はHOLD。",
"",
"## 検証エラー"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"passed":not errors,"checks":checks,"errors":errors,"annual_pdf_originals":len(records)},ensure_ascii=False))
if errors:raise SystemExit(1)
