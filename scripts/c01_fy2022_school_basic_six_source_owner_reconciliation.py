#!/usr/bin/env python3
"""2022 school-only e-Stat 48/75 vs C01 original ownership headcounts.

Checks exact original source cells, 102 public/national stage, 181 owner stages.
National/private compulsory stage counts are indirect reconciliation residuals,
NOT source-direct 102 cells. This only establishes arithmetic correspondence.
No rate, causal interpretation, or cross-year statistical adoption.
"""
import csv,json,hashlib
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01";D=ROOT/"docs"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
raw=json.loads((M/"c01_fy2022_school_basic_standalone_48_75_original_sha_and_cells_20261201.json").read_text(encoding="utf-8"))
old=json.loads((M/"c01_fy2022_school_stage_ownership_partial_reconciliation_20261201.json").read_text(encoding="utf-8"))
census=json.loads((M/"c01_fy2022_school_basic_vs_absenteeism_national_stage_source_reconciliation_20261201.json").read_text(encoding="utf-8"))
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    target=list(csv.DictReader(f))
checks=0;errors=[]
def test(cond,txt):
    global checks
    checks+=1
    if not cond:errors.append(txt)
def get_school(table,sheet,cell):
    r=next((z for z in raw["source_worksheets"] if z["table_number"]==table),None)
    if r is None:return None
    s=next((z for z in r["sheets"] if z["name"]==sheet),None)
    if s is None:return None
    matches=[v["value"] for v in s["first_14_rows"] if v["cell"]==cell]
    test(len(matches)==1 and matches[0].isdecimal(),
         f"{table}/{sheet}!{cell}: source headcount missing or noninteger")
    return int(matches[0]) if len(matches)==1 and matches[0].isdecimal() else None
test(raw["complete"],"Both school-only official Excel sources required")
for src in raw["source_worksheets"]:
    path=ROOT/src["archive_path"]
    test(path.exists(),f"Missing archived original table {src['table_number']}")
    if path.exists():
        test(hashlib.sha256(path.read_bytes()).hexdigest()==src["sha256"],
             f"FY2022 original table {src['table_number']} SHA mismatch")
    first=next((z["value"] for z in src["sheets"][0]["first_14_rows"] if z["cell"]=="A1"),"")
    test(first.startswith(src["table_number"]) and src["expected_title"] in first,
         f"Original source {src['table_number']} title mismatch")
owners=("all","national","public","private")
source_only={}
for school,table in (("elementary","48"),("junior_high","75")):
    source_only[school]={}
    for i,owner in enumerate(owners,1):
        v=get_school(table,f"{table}(4-{i})","C6")
        source_only[school][owner]=v
    test(sum(source_only[school][o] for o in owners[1:])==source_only[school]["all"],
         f"{school}: national+public+private source sum differs from 2022 total")
    expected=6151305 if school=="elementary" else 3205220
    test(source_only[school]["all"]==expected,f"{school}: school-only national reference value changed")
stage=old["direct_original_school_stage_values"]
secondary=old["secondary_early_owner_original_cells"]
test(stage["all"]["compulsory_school_early"]==45383 and
     stage["public"]["compulsory_school_early"]==42963,
     "2022 compulsory early national/public original cell values changed")
test(stage["all"]["compulsory_school_late"]==22416 and
     stage["public"]["compulsory_school_late"]==20826,
     "2022 compulsory late national/public original cell values changed")
test(secondary["all"]["secondary_early"]==17759,"2022 secondary early original total changed")
def target_enrolled(school,owner):
    matches=[x for x in target if x["fiscal_year"]=="2022" and x["school_type"]==school and x["school_ownership"]==owner]
    test(len(matches)==1,f"{school}/{owner}: published 2022 absenteeism source count missing")
    return int(matches[0]["enrolled_original_headcount"]) if len(matches)==1 else None
records=[]
for school in ("elementary","junior_high"):
    for owner in owners:
        original_school=source_only[school][owner]
        original_school_cell=f"{'48' if school=='elementary' else '75'}(4-{owners.index(owner)+1})!C6"
        published=target_enrolled(school,owner)
        compulsory_label="compulsory_school_early" if school=="elementary" else "compulsory_school_late"
        secondary_component=secondary[owner]["secondary_early"] if school=="junior_high" else 0
        directly_known=stage[owner][compulsory_label] if owner in ("all","public") else None
        implied_compulsory=published-original_school-secondary_component if published is not None else None
        status=("ORIGINAL_SOURCE_DIRECT_102_GRADES" if directly_known is not None else
                "INDIRECT_IMPLIED_BY_SEPARATE_C01_PUBLISHED_DENOMINATOR__NOT_ORIGINAL_102_NATIONAL_PRIVATE")
        if directly_known is not None:
            test(implied_compulsory==directly_known,
                 f"{school}/{owner}: original school + original stage + original secondary != C01 published denominator")
        else:
            test(implied_compulsory is not None and implied_compulsory>=0,
                 f"{school}/{owner}: missing nonpublic implied compulsory stage")
        records.append({"fiscal_year":2022,"school_type":school,"school_ownership":owner,
            "school_basic_standalone_students":original_school,
            "school_basic_direct_source_cell":original_school_cell,
            "compulsory_stage_students":directly_known if directly_known is not None else implied_compulsory,
            "compulsory_stage_evidence_type":status,
            "secondary_first_stage_students":secondary_component,
            "secondary_first_stage_source_cell":secondary[owner]["original_cell"] if school=="junior_high" else None,
            "published_absenteeism_enrollment":published,
            "arithmetic_sum_equals_publication":original_school+implied_compulsory+secondary_component==published if published is not None else False,
            "source_independence_complete":directly_known is not None,
            "analytical_adoption":"HOLD_CROSS_YEAR_THRESHOLD_AND_SCHOOL_SCOPE"})
    test(sum(r["published_absenteeism_enrollment"] for r in records if r["school_type"]==school and r["school_ownership"]!="all")==next(
        r["published_absenteeism_enrollment"] for r in records if r["school_type"]==school and r["school_ownership"]=="all"),
        f"{school}: C01 official owner subtotal mismatch")
    test(sum(r["compulsory_stage_students"] for r in records if r["school_type"]==school and r["school_ownership"] in ("national","private"))==
         stage["national_plus_private_undivided"][compulsory_label],
         f"{school}: implied nonpublic stages do not equal e-Stat 102 source nonpublic residue")
test(len(records)==8,"8 school-stage owner records required")
test(sum(r["source_independence_complete"] for r in records)==4,
     "Only total/public stage source cells directly available; no implicit sector promotion")
test(all(r["arithmetic_sum_equals_publication"] for r in records),"At least one 2022 owner sum differs")
test(census["high_school_2022_ownership_verified_count"]==4,
     "Historical high-school 4/4 source ownership gate changed")
out={"schema":"c01_fy2022_school_basic_six_original_workbook_owner_denominator_audit_v1",
     "recorded_at_jst":STAMP,"school_basic_source_tables":[48,75,102,135,181,185],
     "school_only_original_sha256":{x["table_number"]:x["sha256"] for x in raw["source_worksheets"]},
     "school_stage_source_sha256":old["source_workbook_sha256"] if "source_workbook_sha256" in old else {},
     "source_standalone_owner_values":source_only,"owner_reconciliations":records,
     "direct_complete_owner_reconciliations":sum(r["source_independence_complete"] for r in records),
     "indirect_owner_reconciliations":sum(not r["source_independence_complete"] for r in records),
     "checked_integrity_items":checks,"errors":errors,"passed":not errors,
     "national_private_compulsory_stage_individual_origins":"NOT_DIRECTLY_AVAILABLE_IN_EXISTING_102_XLSX",
     "all_8_sum_matches_are_not_8_independent_original_stage_matches":True,
     "cross_year_analytical_adoption":"HOLD","rates_computed":False}
dest=M/"c01_fy2022_school_basic_six_workbooks_owner_denominator_reconciliation_20261201.json"
dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：2022年度の小学校・中学校在籍数―学校種別・課程別・設置者別の原表照合","",
       f"記録日時（日本時間）：{STAMP}","","## 原Excel6表の照合範囲",
       "e-Stat表48（小学校）、75（中学校）の国立・公立・私立・全国計の各原セルC6を原Excelから検証しSHA256を再計算。",
       "表102の義務教育学校1～6年・7～9年の全国計・公立原値と、表181の中等教育学校前期の国公私立別原値を照合。",
       "表135・185の高校国公私立別在籍数一致は先行監査により確認済み。","",
       "| 学校種 | 設置者 | 学校基本調査単独学校種 | 義務教育学校該当課程 | 中等教育学校前期 | 不登校調査在籍者数 | 原表の独立性 |",
       "|---|---|---:|---:|---:|---:|---|"]
for r in records:
    lines.append("| "+" | ".join([r["school_type"],r["school_ownership"],
       format(r["school_basic_standalone_students"],","),format(r["compulsory_stage_students"],","),
       format(r["secondary_first_stage_students"],","),format(r["published_absenteeism_enrollment"],","),
       "直接原表" if r["source_independence_complete"] else "一部逆算・原表未確認"]])+" |")
lines+=["","**重要：** 国立・私立の義務教育学校該当課程は表102の保存済み原Excelに独立列がないため、",
        "不登校調査の設置者別在籍公表値との差額から必要値を逆算した検算値であり、独立した原表の直接確認値ではない。",
        "全国・公立の該当課程だけが表102から直接確認されている。国立・私立の逆算2設置者×2学校種を「直接一致」と表示しない。","",
        f"品質検証：{checks}項目、不一致 {len(errors)}件。","",
        "既存の2017～2022年度の小中在籍基準日未確認と、2020～2022年度の長期欠席者30日判定定義の断絶は未解決。",
        "時系列の独自分析・不登校率算出・行政機関への照会なし。","",
        f"機械可読の結果：`{dest.relative_to(ROOT)}`"]
(D/"C01_FY2022_SCHOOL_BASIC_SIX_XLSX_OWNER_DENOMINATOR_AUDIT_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":STAMP,"checks":checks,"errors":errors,
                 "direct":out["direct_complete_owner_reconciliations"],"indirect":out["indirect_owner_reconciliations"],
                 "owners":{r["school_type"]+"/"+r["school_ownership"]:r["arithmetic_sum_equals_publication"] for r in records}},ensure_ascii=False))
if errors:raise SystemExit("C01 six-original source school denominator audit failed")
