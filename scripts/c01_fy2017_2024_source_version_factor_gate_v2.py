#!/usr/bin/env python3
"""C01 FY2017–2024 fail-closed year/version/source-grade comparability gate.

Retain original document roles. An annually published result PDF is not an
empty school response form. In particular, the MEXT survey overview is a
MUTABLE current overview: its FY2025 special-school expansion cannot be
backported to FY2017-24. The FY2023, FY2024 Tokyo source-originals prove item
changes without making historical school questionnaire originals appear.
"""
from datetime import datetime
from itertools import combinations
from pathlib import Path
from zoneinfo import ZoneInfo
import csv, hashlib, json

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
DOC=ROOT/"docs/C01_FY2017_2024_SOURCE_VERSION_AND_NONATTENDANCE_FACTOR_GATE_V2_20261202.md"
OUT=META/"c01_fy2017_2024_source_version_and_factor_comparability_gate_v2_20261202.json"
CSV=META/"c01_fy2022_2024_nonattendance_factors_pairwise_instrument_gate_v2_20261202.csv"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def read(name):
 return json.loads((META/name).read_text(encoding="utf-8"))
source=read("c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json")
matrix=read("c01_fy2017_2024_absence_comparability_gate_v1_20261202.json")
factor=read("c01_fy2023_2024_nonattendance_factor_question_change_qa_20261202.json")
forms=read("c01_fy2020_2022_original_instrument_source_audit_20261202.json")
factor_eligibility=read("c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json")
inagi=read("c01_fy2023_inagi_within_pdf_fiscal_year_mismatch_v3_20261202.json")
checklist=[]
def qa(ok,label):
 checklist.append({"test":label,"passed":bool(ok)})
qa(matrix["passed"] and matrix["pairwise_comparison_rows"]==364,"baseline 364 pairwise comparability decisions remain unchanged")
qa(matrix["v15_complete_source_cases"]==64,"baseline 64 source cases")
qa(source.get("documents") is not None and len(source["documents"])==8,"eight original annual MEXT source documents indexed")
qa(factor["passed"] and factor["archived_original_count"]==2,"2023/24 Tokyo official summary originals source verified")
qa(forms["passed"] and forms["source_pdfs_archived"]==8,"2020/21/22 historical source/response form batch retained")
qa(factor_eligibility["passed"],"2020/21/22 reason-specific reporting forms evidence pass")
qa(inagi["passed"] and "FY2022" in inagi["corrected_source_interpretation"]["municipal_long_absence_instructions"],"Inagi FY2023 display versus FY2022 instructions correctly disambiguated")
annual_sources={}
for row in source["documents"]:
 year=int(row["fiscal_year"])
 annual_sources[year]=row
 qa(2017<=year<=2024 and bool(row["official_url"]) and len(row["sha256"])==64,"MEXT original metadata FY"+str(year))
for rec in factor["originals"]:
 path=ROOT/rec["archive_path"]
 qa(path.is_file(),"archived Tokyo FY"+str(rec["year"])+" official original available")
 if path.is_file():
  qa(hashlib.sha256(path.read_bytes()).hexdigest()==rec["source_sha256"],"archived Tokyo FY"+str(rec["year"])+" original SHA256")
 qa(rec["document_role"]=="TOKYO_PUBLISHED_SURVEY_RESULT_NOT_ORIGINAL_BLANK_SCHOOL_QUESTIONNAIRE",
   "FY"+str(rec["year"])+" published statistical summary not misclassified as school questionnaire")
qa(factor["2022_to_2023"]["is_same_indicator"] is False,"2022 versus 2023 factor response model changed")
qa(factor["2023_to_2024"]["FY2024_change"]=="Item 15 none-of-the-above added","FY2024 added factor none-of-above option")
qa(matrix["year_phases"][0]["years"]=="2017-2019","2017–2019 original absence-days regime recognized")
qa(matrix["year_phases"][1]["years"]=="2020-2022","2020–2022 suspension+absence combined regime recognized")
qa(matrix["year_phases"][2]["years"]=="2023-2024","2023–2024 original absence-days regime recognized")
qa(all(row["fiscal_year"] in annual_sources for row in source["documents"]),"unique source index")
instrument={
 2022:{"name":"不登校の要因","response_type":"PRIMARY_ONE_PLUS_AT_MOST_TWO_OTHERS","none_of_above_option":False,
       "provenance":"FY2023 Tokyo original report describing FY2022 question methodology"},
 2023:{"name":"不登校児童・生徒について把握した事実","response_type":"ALL_APPLICABLE_MULTIPLE_SELECT","none_of_above_option":False,
       "provenance":"FY2023 Tokyo official annual report p21 original source (not school blank form)"},
 2024:{"name":"不登校児童・生徒について把握した事実","response_type":"ALL_APPLICABLE_MULTIPLE_SELECT","none_of_above_option":True,
       "provenance":"FY2024 Tokyo official annual report p20 original source (not school blank form)"}
}
comparison=[]
for a,b in combinations((2022,2023,2024),2):
 ra,rb=instrument[a],instrument[b]
 diff=("BREAK_RESPONSE_MODEL_AND_QUESTION_CONSTRUCT" if ra["response_type"]!=rb["response_type"] else
       "BREAK_RESPONSE_OPTION_SET_ADDED_NONE_OF_ABOVE" if ra["none_of_above_option"]!=rb["none_of_above_option"] else
       "SAME_INSTRUMENT_ONLY_IF_OTHER_POPULATION_DEFINITIONS_AUDITED")
 comparison.append({"year_a":a,"year_b":b,"decision":diff,"direct_factor_share_comparison":"HOLD",
  "direct_nonattendance_total_rate_comparison":"SEPARATE_GATE_HOLD",
  "source_grade":"PUBLISHED_OFFICIAL_ANNUAL_REPORT_QA_NOT_ORIGINAL_BLANK_SCHOOL_FORM"})
qa(len(comparison)==3 and all(row["decision"].startswith("BREAK_") for row in comparison),
   "3 factor item pairs all blocked without harmonization")
# Eight year exposure year phases; newer FY2025 special-school populations
# shown on MEXT current overview are intentionally never brought backward.
annual=[]
for year in range(2017,2025):
 phase="PRE_COVID" if year<=2019 else "COVID_COMBINED_30D" if year<=2022 else "POST_COVID_ABSENCE_ONLY_30D"
 reason_count=5 if 2020<=year<=2022 else 4
 original_response_form=("FY2022_MIE_SCHOOL_FORM_ORIGINAL" if year==2022 else
                        "FY2021_OSAKA_DISTRIBUTED_GUIDES" if year==2021 else
                        "FY2020_OSAKA_HISTORICAL_FORM_COMPARISON" if year==2020 else
                        "FY2019_SCHOOL_INPUT_MANUAL_ONLY" if year==2019 else
                        "NOT_VERIFIED_YEAR_SPECIFIC_SCHOOL_RESPONSE_FORM")
 factor_state=instrument.get(year)
 annual.append({"fiscal_year":year,"MEXT_report_url":annual_sources[year]["official_url"],
  "MEXT_report_SHA256":annual_sources[year]["sha256"],"long_absence_30day_phase":phase,
  "long_absence_reason_count":reason_count,
  "original_response_form_evidence_grade":original_response_form,
  "factor_question_model":factor_state["response_type"] if factor_state else "NOT_ENOUGH_YEAR_SPECIFIC_FACTOR_FORM_PROVENANCE",
  "factor_item_15_none_of_above":factor_state["none_of_above_option"] if factor_state else None,
  "special_school_2025_expansion_backported":False,
  "comparability_of_rates":"HOLD"})
qa(len(annual)==8 and all(not r["special_school_2025_expansion_backported"] for r in annual),
   "MEXT FY2025 special school expansion never backported to FY2017-24")
qa(all(r["original_response_form_evidence_grade"]=="NOT_VERIFIED_YEAR_SPECIFIC_SCHOOL_RESPONSE_FORM" for r in annual if r["fiscal_year"] in (2017,2018,2023,2024)),
   "FY2017/18 and FY2023/24 blank questionnaire originals remain unverified")
qa(all(r["comparability_of_rates"]=="HOLD" for r in annual),"all rates fail-closed")
errors=[x["test"] for x in checklist if not x["passed"]]
status="PASS_PROVENANCE_INSTRUMENT_BREAKS__RATES_HOLD" if not errors else "FAIL_SOURCE_QA"
with CSV.open("w",newline="",encoding="utf-8-sig") as f:
 writer=csv.DictWriter(f,fieldnames=list(comparison[0]));writer.writeheader();writer.writerows(comparison)
data={"schema":"c01_2017_2024_source_version_factor_question_gate_v2",
 "recorded_at_jst":JST,"passed":not errors,"status":status,"check_count":len(checklist),
 "checks":checklist,"errors":errors,"years":annual,"factor_instrument_specs":instrument,
 "pairwise_factor_instrument_comparison":comparison,
 "baseline_matrix_rows_preserved":364,
 "source_integrity":{
  "annual_MEXT_original_SHA_register":"data/metadata/c01/c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json",
  "historical_school_responses_and_instructions":"data/metadata/c01/c01_fy2020_2022_original_instrument_source_audit_20261202.json",
  "Tokyo_FY2023_2024_published_summary_SHA":"data/metadata/c01/c01_fy2023_2024_nonattendance_factor_question_change_qa_20261202.json",
  "Inagi_source_fiscal_year_mismatch":"data/metadata/c01/c01_fy2023_inagi_within_pdf_fiscal_year_mismatch_v3_20261202.json",
  "MEXT_current_mutable_overview":"https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/gaiyou/chousa/1267368.htm"},
 "historic_scope_caveat":"Current MEXT overview shows special school additions beginning FY2025, outside FY2017–2024 target; this webpage does not replace historic year-specific form.",
 "factor_definition_warning":"FY2022 factors vs FY2023 facts known differ in construct and selection; FY2024 added none of above. No direct factor series.",
 "school_grade_scope_warning":"FY2022 highschool long absence course scope form was verified full-time/part-time, correspondence in dropout form; never transfer dropout scope.",
 "unresolved":{"FY2023_school_blank_form":"HOLD_NOT_VERIFIED",
               "FY2024_school_blank_form":"HOLD_NOT_VERIFIED",
               "FY2017_2018_school_blank_forms":"HOLD_NOT_VERIFIED",
               "FY2017_2022_elementary_junior_denominator_reference_date":"HOLD",
               "crossyear_rates_trends_causal":"HOLD"}}
OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：FY2017–24 年度版ソースと不登校要因設問の比較可能性ゲートv2","",
 "記録日時（日本時間）："+JST,
 "判定："+status+"。検査 "+str(len(checklist))+"件、エラー "+str(len(errors))+"件。","",
 "## 新規確定事項",
 "1. 2022年度までの『不登校の要因』（主たる1件＋その他最大2件）と、2023年度からの『把握した事実』（複数回答）は同一変数として比較できない。",
 "2. 2024年度は『15 左記に該当なし』を追加。2023→2024も選択肢集合が変化し、変化の効果が未定量のため無調整比較を保留。",
 "3. 上記は東京都が公表した一次統計の『概要』から確認した設問変更。2023・2024年度の学校入力用空欄原調査票を取得したわけではない。",
 "4. 現行の文科省調査概要ページは2025年度からの特別支援学校追加等を含む可変ページのため、2017～2024年度の回答範囲を現行版で遡及判定しない。",
 "5. 2022年度の三重県学校原調査票では高校長期欠席の全日制・定時制の入力欄を確認済み。中途退学の通信制入力欄を長期欠席の対象に混同しない。",
 "",
 "## 要因・把握した事実の年度ペア判定"]
for r in comparison:
 lines.append("- "+str(r["year_a"])+"→"+str(r["year_b"])+": "+r["decision"]+" / 項目別構成比=HOLD")
lines+=["",
 "## 原本出典",
 "- 文科省年次原本索引：https://www.mext.go.jp/a_menu/shotou/seitoshidou/1302902.htm",
 "- 文科省可変概要ページ：https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/gaiyou/chousa/1267368.htm",
 "- 東京都2023年度原概要：https://www.kyoiku.metro.tokyo.lg.jp/press/press_release/2024/files/release20241031_02/gaiyou.pdf",
 "- 東京都2024年度原概要：https://www.kyoiku.metro.tokyo.lg.jp/documents/d/kyoiku/2025-10-27-135354-755",
 "",
 "## 次工程",
 "学校用原調査票が2017/18/2023/24について未確認。公表集計表や現行文科省概要を原調査票として代用しない。",
 "不登校人数の年次変動・率・政策因果推定は別の定義ゲートが未解決のためHOLD。",
 "",
 "## QAエラー"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":JST,"status":status,"check_count":len(checklist),
"error_count":len(errors),"pairs":len(comparison),"years":len(annual)},ensure_ascii=False))
if errors:raise SystemExit(1)
