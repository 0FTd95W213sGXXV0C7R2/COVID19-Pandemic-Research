#!/usr/bin/env python3
"""C01 FY2020-22 reason-classification provenance audit.

Checks original archived MEXT PDFs by SHA and exact annual page footnotes.
Explicitly distinguishes archived report footnotes from unarchived FY2020 MEXT
methodology briefing and unavailable complete questionnaire/implementation rules.
No rates or causal inference are computed.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json,re
import fitz

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
register=json.loads((BASE/"c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").read_text(encoding="utf-8"))
old=json.loads((BASE/"c01_fy2020_2022_nonattendance_reason_specific_original_footnote_audit_20261202.json").read_text(encoding="utf-8"))
matrix=json.loads((BASE/"c01_fy2017_2024_absence_comparability_gate_v1_20261202.json").read_text(encoding="utf-8"))
v15=json.loads((BASE/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v15_20261202.json").read_text(encoding="utf-8"))
checks=[];errors=[];detail=[]
def test(ok,label):
 checks.append({"check":label,"passed":bool(ok)})
 if not ok:errors.append(label)
test(old["passed"] and len(old["records"])==6,"prior six-page original SHA audit PASS")
test(matrix["passed"] and matrix["pairwise_comparison_rows"]==364,"prior 364-period comparability source matrix PASS")
test(v15["passed"] and v15["source_complete_via_direct_or_original_structural_zero"]==64,"source stage gate v15 64/64")
docs={int(x["fiscal_year"]):x for x in register["documents"]}
raw_paths={}
for r in old["records"]:
 y=r["year"];scope=r["school_group"];src=docs[y]
 path=ROOT/r["archive_path"]
 test(path.is_file(),f"{y}/{scope} original exists")
 if not path.is_file():continue
 dig=hashlib.sha256(path.read_bytes()).hexdigest()
 test(dig==src["sha256"]==r["original_sha256"],f"{y}/{scope} original SHA equals annual registry and v1")
 raw_paths[y]=r["archive_path"]
 pdf=fitz.open(path)
 page=r["page_zero_index"]
 test(page<len(pdf),f"{y}/{scope} original source page index")
 if page>=len(pdf):continue
 s=re.sub(r"\s+","",pdf[page].get_text("text",sort=True))
 terms={
  "selection_30_days_combined":("欠席日数","出席停止・忌引き等の日数","３０日以上"),
  "reason_independent_of_attendance_register_column":("理由の選択については","いずれに計上されているかに関わらず","登校しなかった理由によって選択"),
  "nonattendance_psychosocial":("③「不登校」には","心理的","情緒的","身体的","社会的"),
  "excluded_reason_categories":("病気","経済的理由","新型コロナウイルスの感染回避"),
  "other_30_day_bridge_exception":("３０日に満たず","学年の一部の休業","忌引き等の日数を加えることによって"),
  "principal_attendance_treated_days":("校長が出席扱いとした日数","その日数についても登校しなかった日数として含める"),
  "additional_online_learning_other_example":("新型コロナウイルスの感染の急拡大期に","オンライン学習","登校しなかった日数が３０日以上となる者")
 }
 flags={k:all(t in s for t in ts) for k,ts in terms.items()}
 for k,flag in flags.items():
  expected=(y>=2021) if k=="additional_online_learning_other_example" else True
  test(flag==expected,f"{y}/{scope} {k}: expected {expected}, got {flag}")
 anchors={}
 for label,term in {
  "reason_assignment":"理由の選択については",
  "nonattendance_definition":"③「不登校」には",
  "other_30day_exception":"３０日に満たず",
  "online_learning_example":"新型コロナウイルスの感染の急拡大期に",
  "principal_attendance_note":"校長が出席扱いとした日数"
 }.items():
  at=s.find(term);anchors[label]=s[max(at-25,0):at+260] if at>=0 else None
 detail.append({"fiscal_year":y,"school_type":scope,
  "original_pdf_url":src["official_url"],"original_pdf_sha256":dig,
  "original_archive_path":str(path.relative_to(ROOT)),
  "source_page_zero_based":page,"source_page_1_based":page+1,
  "checks":flags,"original_page_native_text_windows":anchors,
  "independent_primary_original":True})
test(len(detail)==6,"three years x two school-level original reason footnotes")
test(all(x["checks"]["additional_online_learning_other_example"]==(x["fiscal_year"]>=2021) for x in detail),
     "2020 vs 2021-22 online attendance footnote distinction")
test(all(x["checks"]["reason_independent_of_attendance_register_column"] for x in detail),
     "the six school/period classification rules are from original PDF pages")
summary={
 "schema":"c01_fy2020_2022_nonattendance_reason_classification_provenance_v2",
 "recorded_at_jst":now,
 "check_count":len(checks),"errors":errors,"passed_source_audit":not errors,
 "original_page_records":detail,
 "year_specific_online_learning_placement":{
  "2020":"NOT_PRESENT_IN_THIS_ORIGINAL_LONG_ABSENCE_REASON_FOOTNOTE",
  "2021":"PRESENT_AS_SPECIFIC_OTHER_EXAMPLE_IN_ORIGINAL_SOURCE",
  "2022":"PRESENT_AS_SPECIFIC_OTHER_EXAMPLE_IN_ORIGINAL_SOURCE",
  "interpretation":"This is a check of the specified footnote, not evidence that online learning did not exist in FY2020."
 },
 "independent_2020_mext_methodology_briefing":{
  "document_title":"令和2年度児童生徒の問題行動・不登校等生徒指導上の諸課題に関する調査 長期欠席の調査方法について",
  "official_url":"https://www.mext.go.jp/content/20211222-mxt_jidou02-000019655_01.pdf",
  "document_status":"OFFICIAL_MEXT_WEB_SEARCH_TEXT_OBSERVED__PDF_DOWNLOAD_SHA_NOT_VERIFIED",
  "original_language_notice":"理由が２つ以上あるときは，主な理由を一つ選択。",
  "source_verification_boundary":"Source is not one of the six archived result PDFs, and was not archived/SHA-certified in this execution."
 },
 "survey_instrument_status":{
  "FY2020":"HOLD_NOT_ACQUIRED_ORIGINAL_YEAR_SPECIFIC_QUESTIONNAIRE_AND_COMPLETION_GUIDE",
  "FY2021":"HOLD_NOT_ACQUIRED_ORIGINAL_YEAR_SPECIFIC_QUESTIONNAIRE_AND_COMPLETION_GUIDE",
  "FY2022":"HOLD_NOT_ACQUIRED_ORIGINAL_YEAR_SPECIFIC_QUESTIONNAIRE_AND_COMPLETION_GUIDE",
  "warning":"Government statistical overview is current, not proof of historical form fields or school-specific decisions."
 },
 "statistical_scope_limits":{
  "reason_label_and_general_inclusion":"VERIFIED_FROM_SIX_ARCHIVED_OFFICIAL_ORIGINAL_PDF_FOOTNOTES" if not errors else "HOLD",
  "individual_school_predominant_reason_assignment":"FY2020_MEXT_BRIEFING_WEB_TEXT_ONLY_NOT_FULL_ORIGINAL_FORM",
  "person_level_classification_counterfactual":"HOLD_UNOBSERVED",
  "2020_2022_effect_on_nonattendance_numerator":"HOLD_NO_ZERO_IMPACT_CLAIM",
  "high_school_full_time_part_time_correspondence":"HOLD_YEAR_SPECIFIC_FORM_NOT_VERIFIED",
  "pre2023_elementary_junior_enrollment_reference":"HOLD",
  "cross_year_rates_trends_causal":"HOLD"
 },
 "comparability_364_rows_unchanged":True,
 "prior_original_footnote_audit":"data/metadata/c01/c01_fy2020_2022_nonattendance_reason_specific_original_footnote_audit_20261202.json",
 "reason_source_current":"https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/yougo/1267642.htm",
 "survey_overview_current":"https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/gaiyou/chousa/1267368.htm"
}
out=BASE/"c01_fy2020_2022_nonattendance_reason_classification_provenance_v2_20261202.json"
out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2020–2022 不登校理由の学校別選択と「その他」例示の年度別原典監査","",
"記録日時（日本時間）："+now,
f"原PDF：3年度×小中・高校の6ページ、検査 {len(checks)} 件、エラー {len(errors)} 件。",
"",
"## 原PDFから確定した内容",
"",
"1. 長期欠席対象は「欠席日数」＋「出席停止・忌引き等の日数」の合計で30日以上。",
"2. 「欠席日数」と「出席停止・忌引き等の日数」のどちらに計上されたかによらず、登校しなかった理由で区分を選ぶ。",
"3. 不登校の定義は心理的・情緒的・身体的・社会的要因等を含み、病気・経済的理由・感染回避は除く。",
"4. 「不登校」等を理由とする30日未満の不登校日数と出席停止等を加え30日以上となるケースは「その他」の例示。",
"5. 指導要録備考に校長が出席扱いとした日数が記載されている場合、長期欠席調査には登校しなかった日数として含むという注記。",
"6. 2021・2022年度の「その他」例示には感染拡大期の学校側提示によるオンライン学習が掲載。2020年度の対象脚注にはこの具体例がない。これは2020年度にオンライン学習が存在しなかったという意味ではない。",
"",
"## 2020年度の独立した文科省説明資料",
"",
"文科省「長期欠席の調査方法について」: https://www.mext.go.jp/content/20211222-mxt_jidou02-000019655_01.pdf",
"公式Web検索で「理由が２つ以上あるときは，主な理由を一つ選択。」と確認された。ただし、当該PDFの新規ダウンロード・SHA256の検証は未完了で、原本確認済みの6ページとは証拠等級を分離した。",
"",
"## 2020–2022年度の年度別・学校種別の原PDF",
""]
for r in detail:
 lines.append(f'- {r["fiscal_year"]}/{r["school_type"]}: {r["original_pdf_url"]}#page={r["source_page_1_based"]} (SHA256 {r["original_pdf_sha256"]}); online example={r["checks"]["additional_online_learning_other_example"]}')
lines+=["",
"## 未確定事項",
"",
"- 2020・2021・2022年度それぞれの学校回答用原調査票と記入手引きの原本取得。",
"- 学校が複数理由をどう選択したかという個票・学校実務の再現性。",
"- 調査形式の全日制・定時制・通信制への適用範囲（当時の資料で要検証）。",
"- 2017～2022年度の小中在籍者の不登校調査固有の基準日（学校基本調査日付は別資料）。",
"- 長期欠席総数の定義変更が不登校理由別人数へ与えた影響の量。ゼロと断定不可。",
"",
"**不登校率・年度間人数トレンド・因果分析は引き続きHOLD。**",
"",
"エラー一覧："+json.dumps(errors,ensure_ascii=False)]
doc=ROOT/"docs/C01_FY2020_2022_NONATTENDANCE_REASON_CLASSIFICATION_PROVENANCE_V2_20261202.md"
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":now,"passed":not errors,"checks":len(checks),"errors":errors,"original_page_records":len(detail)},ensure_ascii=False))
if errors:raise SystemExit(1)
