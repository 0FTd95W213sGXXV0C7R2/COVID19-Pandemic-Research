#!/usr/bin/env python3
"""C01: certified interpretation gate for MEXT 2026 secondary-use item matrix.
NEVER infer item-level absence/suspension days, joint distributions, or absence
of underlying data from a named survey-section list.
"""
import hashlib
import json
import unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
ORIGINAL=ROOT/"data/raw/education/c01/mext_historical_item_request_matrix/MEXT_20260901_annual_survey_item_application_original.xlsx"
SOURCE=M/"c01_mext_application_matrix_absence_day_full_inventory_20261202.json"
OUT=M/"c01_mext_application_matrix_absence_S_interpretation_gate_20261202.json"
REPORT=ROOT/"docs/C01_MEXT_SECONDARY_USE_MATRIX_ABSENCE_S_INTERPRETATION_GATE_20261202.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
EXPECTED="3ee7d74f98c850d7dd589ddabfe5646ebebff4b2fc58f2017097ed0a70f58128"
checks=[];fail=[]
def check(ok,label):
    checks.append({"name":label,"passed":bool(ok)})
    if not ok:fail.append(label)
source=json.loads(SOURCE.read_text(encoding="utf-8"))
actual=hashlib.sha256(ORIGINAL.read_bytes()).hexdigest()
check(actual==EXPECTED==source["source_sha256"],"government original SHA256 verified against former QA and current bytes")
check(source["checks"].get("nonempty_workbook") and source["checks"].get("keyword_hits"),"prior full-cell inventory passed")
sheets=source["sheets"]
check(len(sheets)==1 and sheets[0]["name"]=="Sheet1","application workbook one sheet is not original pupil respondent form")
rows={r["row"]:r["cells"] for r in sheets[0]["rows"]}
check(rows.get(12,{}).get("N12")=="R2" and rows[12].get("O12")=="R3" and rows[12].get("P12")=="R4",
      "FY2020–2022 source-year headers R2 R3 R4 at N12:P12")
check("理由別長期欠席者数" in rows[40]["A40"],"A40 elementary-junior long absence section source label")
check("理由別長期欠席者数" in rows[52]["A52"],"A52 high-school long absence section source label")
check("出席停止の措置" in rows[70]["A70"],"A70 explicitly disciplinary attendance suspension measures section")
check("出席停止の措置が採られた" in rows[71]["A71"],"A71 schools/education boards subject to suspension measures")
check("出席停止の期間別件数" in rows[73]["A73"],"A73 disciplinary suspension measure duration cases not pupil COVID attendance days")
check(all("欠席日数" not in rows[k].get("A"+str(k),"") for k in [40,52,70,71,72,73,74]),
      "named available row headings do not supply absence A and suspension S days as joint individual measures")
check("R6以前" in unicodedata.normalize("NFKC",rows[39]["A39"]) and "R6以前" in unicodedata.normalize("NFKC",rows[51]["A51"]),
      "FY2025 special-school inclusion wording changed; source label is not actual inclusion census")
check(len([r for r in source["keyword_hits"] if "出席停止" in str(r["cells"])])>=4,
      "full-cell index confirms disciplinary suspension section independently")
status="PASS_MEXT_APPLICATION_ITEM_MATRIX_INTERPRETATION__ABSENCE_S_JOINT_DAYS_UNVERIFIED" if not fail else "FAIL_PRIMARY_SOURCE_INTERPRETATION_GATE"
semantic={
    "FY2020_FY2022_year_headers":{"2020":"Sheet1!N12=R2","2021":"Sheet1!O12=R3","2022":"Sheet1!P12=R4"},
    "long_absence_primary_labels":{"elementary_junior":"Sheet1!A40","highschool":"Sheet1!A52"},
    "suspension_disciplinary_measures":"Sheet1!A70:A74 (措置,期間別件数)",
    "suspension_measures_NOT_equal_school_attendance_S":"CONFIRMED_DISTINCT_LABEL_AND_COLLECTION_PURPOSE",
    "individual_absence_days_A":"NOT_EXPLICIT_AS_A_SEPARATE_ITEM_IN_APPLICATION_LIST",
    "individual_suspension_bereavement_days_S":"NOT_EXPLICIT_AS_A_SEPARATE_ITEM_IN_APPLICATION_LIST",
    "joint_cross_tabulation_A_lt30_and_A_plus_S_ge30":"NOT_PRESENT_AS_NAMED_APPLICATION_ITEM",
    "MEXT_underlying_data_possession":"UNVERIFIED_NOT_NEGATED_BY_APPLICATION_ITEM_LIST",
    "original_year_specific_respondent_forms":"NOT_CERTIFIED_BY_THIS_APPLICATION_WORKBOOK",
    "per_person_tabulation_ability":"UNVERIFIED",
    "school_aggregated_microdata_granularity":"UNVERIFIED",
    "2025_school_scope_label_change":"YEAR_SPECIFIC_ITEM_LABEL_ONLY_NOT_ACTUAL_ENROLLMENT_INCLUSION",
    "secondary_use_access_eligibility":"UNVERIFIED_NOT_REQUESTED",
    "COVID_absence_threshold_adjusted_rates":"HOLD",
    "causal_effects":"HOLD"
}
obj={"schema":"C01_MEXT_2026_secondary_use_matrix_named_items_semantic_guard_v1",
     "recorded_at_jst":NOW,"status":status,"passed":not fail,"checks":len(checks),
     "errors":fail,"source_url":"https://www.mext.go.jp/content/20260901-mxt_chousa01-000025822_8.xlsx",
     "official_secondary_use_guidance":"https://www.mext.go.jp/b_menu/toukei/mext_00005.html",
     "original_archive":str(ORIGINAL.relative_to(ROOT)),"source_sha256":actual,
     "upstream_json":str(SOURCE.relative_to(ROOT)),"source_cell_evidence":semantic,
     "firecrawl_verification":"MEXT official second-use information website reviewed 2026-12-02 JST",
     "source_evidence_grade":"OFFICIAL_APPLICATION_ITEM_LIST_NOT_RECORD_LEVEL_DICTIONARY",
     "privacy":"PUBLIC_BLANK_APPLICATION_MATRIX_ONLY_NO_PUPIL_DATA",
     "inference":"HOLD"}
OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01：文科省二次利用申出・調査事項一覧の意味論的監査","",
"検証日時（JST）："+NOW,"判定："+status+"。チェック："+str(len(checks))+"件、エラー："+str(len(fail))+"件。","",
"## 元資料と照合位置",
"- 公式Excel："+obj["source_url"],
"- 公式二次利用説明："+obj["official_secondary_use_guidance"],
"- 保存原本SHA256："+actual,
"- 既存の完全セル台帳："+obj["upstream_json"],
"- 年度見出し：Sheet1 N12＝R2（2020）、O12＝R3（2021）、P12＝R4（2022）。",
"- A40：小中の理由別長期欠席者数、A52：高校の理由別長期欠席者数。",
"- A70～A74：『出席停止の措置』の状況（学校・教育委員会・件数・期間・理由）。**感染症による出席停止・忌引き等の年間日数Sを直接意味する項目ではない**。","",
"## 取得可能性評価",
"- この2026年作成の申出様式は、過去調査で請求可能な調査『事項』の一覧。学校や生徒の実際の回答変数、欠測の有無、個票形式、行政保有データの完全なデータ辞書ではない。",
"- よってA=欠席日数、S=出席停止・忌引き等日数、橋渡し群=1[A<30かつA+S>=30]の変数や同時クロス表の存在はこの一覧から確認できない。",
"- 項目一覧に日数が無いことから『文科省は保有していない』と結論してはならない。",
"- 2020～2022年度の当該調査票（学校回答原票・原データ項目定義）の保有粒度を事前相談で照会する必要がある。",
"- 原本は公式の公開空欄申出用様式であり、非公開個人記録は取得していない。","",
"## 研究のゲート",
"- 学校在籍分母2017～2024年の原資料照合：既存PASSを維持。",
"- 2020～2022年のA/S日数の共同分布、補正人数、年度横断欠席率、因果推定：HOLD。","",
"## 検証エラー",*fail]
REPORT.write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"status":status,"checks":len(checks),"errors":fail},ensure_ascii=False))
if fail:raise SystemExit(1)
