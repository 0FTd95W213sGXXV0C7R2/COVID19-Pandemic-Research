#!/usr/bin/env python3
"""Correct FY2023 municipality versus MEXT counting-rule source attribution."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import fitz, json, hashlib, re, unicodedata
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
P=META/"c01_fy2023_2024_30day_primary_source_recovery_v2_20261202.json"
Q=META/"c01_fy2023_mext_inagi_30day_original_pdf_discrepancy_v1_20261202.json"
OUT=META/"c01_fy2023_inagi_within_pdf_fiscal_year_mismatch_v3_20261202.json"
DOC=ROOT/"docs/C01_FY2023_INAGI_WITHIN_PDF_FISCAL_YEAR_MISMATCH_CORRECTION_V3_20261202.md"
old=json.loads(P.read_text(encoding="utf-8"))
v1=json.loads(Q.read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def normalized(s):return re.sub(r"\s+","",unicodedata.normalize("NFKC",s))
checks=[]
def chk(ok,label):checks.append((label,bool(ok)))
m=old["inagi_original_source"]
file=ROOT/m["archive_path"]
chk(old["passed"],"v2 original acquisition audit pass")
chk(file.is_file(),"municipal original PDF exists")
sha=hashlib.sha256(file.read_bytes()).hexdigest()
chk(sha==m["sha256"],"official municipal original SHA256 unchanged")
with fitz.open(file) as pdf:
 pages=[normalized(p.get_text("text",sort=True)) for p in pdf]
chk(len(pages)==5,"municipal original has five pages")
first=pages[0];section=pages[3]
checks_required={
 "FY2023_titled_report":("令和5年度" in first),
 "dated_2024_11_25":("令和6年11月25日" in first),
 "FY2023_long_absence_table":("令和5年度" in section and "長期欠席" in section),
 "FY2022_instructions_in_same_section":("令和4年度間" in section),
 "FY2022_explicit_period":("令和4年4月1日から令和5年3月31日" in section),
 "FY2022_school_reference":("令和5年3月31日現在" in section),
 "stale_COVID_avoidance_category":("新型コロナウイルスの感染回避" in section),
 "stale_combined_day_definition":("出席停止・忌引き等の日数" in section),
 "two_school_2023_tallies":("126" in section and "151" in section),
}
for k,condition in checks_required.items():chk(condition,k)
n=next(x for x in old["national_report_origins"] if x["fiscal_year"]==2023)
other=next(x for x in v1["source_records"] if x["year"]==2023)
chk(n["sha256"]==other["sha256"],"MEXT FY2023 original report SHA256 verified")
chk(any(x["absence_column_only"] and x["likely_current_year_table"] for x in n["footnote_matches"]),"MEXT FY2023 new counting rule verified on original")
errors=[label for label,ok in checks if not ok]
status="PASS_INTERNAL_FY2023_REPORT_FY2022_INSTRUCTION_MISMATCH__NO_PROVEN_OPERATIONAL_CONFLICT" if not errors else "FAIL"
def segment(t,needle,before=110,after=230):
 i=t.find(needle)
 return None if i<0 else t[max(0,i-before):i+after]
evidence=[
 {"source_section":"first_page_title","page_number":1,"excerpt":segment(first,"令和5年度")},
 {"source_section":"long_absence_table_2023","page_number":4,"excerpt":segment(section,"令和5年度")},
 {"source_section":"old_2022_annual_range_in_instructions","page_number":4,"excerpt":segment(section,"令和4年度間")},
 {"source_section":"old_coronavirus_reason_in_instructions","page_number":4,"excerpt":segment(section,"新型コロナウイルスの感染回避")},
]
result={
 "schema":"c01_fy2023_inagi_internal_fiscal_year_inconsistency_correction_v3",
 "recorded_at_jst":now,"passed":not errors,"status":status,
 "checks":len(checks),"errors":errors,
 "municipal_official_index":m["official_landing"],
 "municipal_original_url":m["source_url"],
 "municipal_original_sha256":sha,
 "municipal_archive_path":m["archive_path"],
 "mext_2023_official_pdf_url":n["url"],"mext_2023_original_sha256":n["sha256"],
 "evidence":evidence,
 "corrected_source_interpretation":{
  "municipal_document_title":"FY2023",
  "municipal_long_absence_table":"FY2023",
  "municipal_long_absence_instructions":"Explicit FY2022 range with COVID-era categories",
  "mext_FY2023":"30-day threshold based on attendance register absence-days column",
  "asserted_FY2023_municipal_vs_national_operational_definition_conflict":"NOT_ESTABLISHED",
  "source_discrepancy":"FY2023 municipal table/report contains FY2022-period instruction text",
  "cause_of_mixed_year_document":"NOT_VERIFIED",
  "FY2023_municipal_actual_submission_instructions":"NOT_VERIFIED"
 },
 "supersedes":[str(Q.relative_to(ROOT)),str(P.relative_to(ROOT))],
 "cross_year_rate_trend_and_causal":"HOLD"
}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：2023年度稲城市資料の年度内部不整合（先行解釈の訂正）","",
"記録日時（JST）："+now,
"結果："+status+"、検査："+str(len(checks))+"件、エラー："+str(len(errors))+"件。","",
"## 原PDFの同一文書内で確認できる内容",
"",
"- 稲城市公式一覧が令和5年度としてリンクするPDFの表題・集計表には令和5年度と明記。",
"- 一方、同じPDFの長期欠席説明文は令和4年度間（令和4年4月1日～令和5年3月31日）を対象期間と明記。",
"- この説明文にはCOVID感染回避を独立理由とする旧年度の判定規則、出席停止・忌引き等日数の合算規則が残る。",
"- 文科省令和5年度全国原報告書の当該年度の理由別集計表は欠席日数欄の合計を判定基準としている。",
"",
"## 訂正",
"",
"以前の『2023年度自治体と2023年度全国で実際の30日判定が異なる』という解釈は撤回する。",
"令和5年度の市資料の内部に令和4年度の説明文が残っているという原資料事実と、当該自治体が実際にどの方法で回答したかという未確定事項を区別。",
"過年度文書の転記・更新漏れは可能性にすぎず、原因として確定しない。",
"",
"## 出典",
"- 稲城市公式一覧："+m["official_landing"],
"- 稲城市取得PDF："+m["source_url"],
"- 稲城市PDF SHA256："+sha,
"- 文科省2023全国PDF："+n["url"],
"- 文科省PDF SHA256："+n["sha256"],
"",
"## 分析制約",
"当該差異のみを理由とする自治体の報告誤り・全国集計の誤りという主張は認めない。",
"2023・2024年度学校回答用原調査票と記入要領、分母参照日が未監査のため率・横断年次比較・因果推定はHOLD。",
"",
"## 検証エラー"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":now,"status":status,"checks":len(checks),"errors":errors,"municipal_sha":sha},ensure_ascii=False))
if errors:raise SystemExit(1)
