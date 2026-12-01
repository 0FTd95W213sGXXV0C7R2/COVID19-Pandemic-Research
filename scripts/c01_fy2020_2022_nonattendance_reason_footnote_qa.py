#!/usr/bin/env python3
"""C01 FY2020-2022 long-absence reason-specific original PDF footnote audit.

Read existing archived MEXT originals, verify SHA, extract original page footnotes
for elementary/junior and high school, and retain rates/trends/causality HOLD.
"""
import json,re,hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
OUT=META/"c01_fy2020_2022_nonattendance_reason_specific_original_footnote_audit_20261202.json"
DOC=ROOT/"docs/C01_FY2020_2022_NONATTENDANCE_REASON_SELECTION_PRIMARY_AUDIT_20261202.md"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
sources=json.loads((META/"c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").read_text(encoding="utf-8"))
baseline=json.loads((META/"c01_fy2017_2024_absence_comparability_gate_v1_20261202.json").read_text(encoding="utf-8"))
v15=json.loads((META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v15_20261202.json").read_text(encoding="utf-8"))
errors=[];checks=0;records=[]
def check(ok,reason):
 global checks
 checks+=1
 if not ok:errors.append(reason)
check(baseline["passed"] and baseline["pairwise_comparison_rows"]==364,"baseline comparability 364")
check(v15["passed"] and v15["source_complete_via_direct_or_original_structural_zero"]==64,"v15 64/64")
known={2020:{"elem":67,"high":98},2021:{"elem":68,"high":99},2022:{"elem":68,"high":99}}
for y in (2020,2021,2022):
 src=next(z for z in sources["documents"] if int(z["fiscal_year"])==y)
 # Audit saved original report PDFs with SHA; no fresh download or secondary sources.
 candidates=list(ROOT.glob("data/raw/education/c01/**/*.pdf"))
 chosen=None
 for f in candidates:
  if str(y) not in f.name and src["sha256"][:8] not in f.name:continue
  if hashlib.sha256(f.read_bytes()).hexdigest()==src["sha256"]:
   chosen=f;break
 # Also locate originals where stored filename has no fiscal year but a SHA match.
 if chosen is None:
  for f in candidates:
   if hashlib.sha256(f.read_bytes()).hexdigest()==src["sha256"]:
    chosen=f;break
 check(chosen is not None,f"{y}: exact archived original PDF SHA256")
 if chosen is None:continue
 doc=fitz.open(chosen)
 for school,page in known[y].items():
  check(page<len(doc),f"{y}/{school}: original PDF page exists")
  if page>=len(doc):continue
  txt=doc[page].get_text("text",sort=True)
  # Normalize line breaks for evidence extraction. Leave exact source text elsewhere.
  normalized=re.sub(r"\s+","",txt)
  required={
   "combined_days":("欠席日数","出席停止","忌引","３０日"),
   "reason_nonattendance":("不登校","病気","経済的理由","新型コロナウイルスの感染回避"),
   "other_exception":("３０日に満たず","その他"),
   "reason_assignment":("理由","計上"),
  }
  results={k:all(s in normalized for s in seq) for k,seq in required.items()}
  for name,ok in results.items():check(ok,f"{y}/{school}: original footnote evidence "+name)
  matches={}
  for tag in ("出席停止","３０日に満たず","③「不登校」","「不登校」には","新型コロナウイルスの感染の急拡大期"):
   ix=normalized.find(tag)
   matches[tag]=normalized[max(0,ix-35):ix+260] if ix>=0 else None
  records.append({"year":y,"school_group":school,"original_url":src["official_url"],"original_sha256":src["sha256"],
      "archive_path":str(chosen.relative_to(ROOT)),"page_zero_index":page,"footnote_checks":results,
      "excerpt_windows":matches,"original_pdf_page_text_verification":"NATIVE_PDF_TEXT_FROM_ARCHIVED_SHA_ORIGINAL"})
complete=not errors and len(records)==6
out={"schema":"c01_2020_2022_nonattendance_reason_specific_original_footnote_audit_v1",
 "recorded_at_jst":now,"checks":checks,"errors":errors,"passed":complete,"records":records,
 "long_absence_eligibility":"30 days of absence plus suspension/bereavement etc",
 "reason_assignment":"according to actual reason regardless of register column",
 "nonattendance_reason":"psychological emotional physical social absence, excluding illness economic reason and separate COVID avoidance",
 "other_specific_example":"absence from illness/economic/nonattendance <30 days but total including suspension etc >=30 days belongs to OTHER",
 "important_limit":"The OTHER example is not a complete respondent-level rule or proof of no effects on all nonattendance counts.",
 "school_groups":"elementary_and_junior; high_school",
 "research_rates_trends_causal":"HOLD",
 "comparison_364_unmodified":True,
 "unverified":"Respondent-level exclusions and complete original questionnaire logic not independently obtained."}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2020–2022 不登校区分と長期欠席30日判定：原PDF脚注の独立監査","",
"記録日時（日本時間）："+now,
f"検証 {checks} 件、エラー {len(errors)} 件、PASS {complete}。","",
"## 確定できる原表規則",
"",
"- 2020–2022年度の長期欠席は欠席日数と出席停止・忌引き等の日数を合計して30日を判定。",
"- 理由は両欄のどちらに日数が記載されたかにかかわらず、登校しなかった理由で分類。",
"- 不登校は心理的・情緒的・身体的・社会的背景によるもの。病気、経済的理由、独立理由の感染回避は除く。",
"- 「その他」の具体例として、病気・経済的理由・不登校による登校しなかった日数が30日に満たず、出席停止等を加えて30日以上になった者が明記される。",
"- この「その他」例は不登校の全個票に対する完全な除外規則を証明したものではない。理由別人数への定義変更の影響ゼロは認定しない。",
"",
"## 原PDF照合"]
for r in records:lines.append(f'- {r["year"]}/{r["school_group"]}: {r["original_url"]}#page={r["page_zero_index"]+1}, SHA256 {r["original_sha256"]}; verified {r["footnote_checks"]}')
lines+=["","欠席率・年度横断トレンド・因果推定はHOLD。2017–2022年度小中在籍基準日の原表対応、高校課程範囲も未完。","",
"## 不一致"]+["- "+x for x in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":now,"checks":checks,"errors":errors,"records":len(records),"passed":complete},ensure_ascii=False))
if not complete:raise SystemExit(1)
