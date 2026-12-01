#!/usr/bin/env python3
"""C01 original ownership source coverage, 2017–2024. No prevalence or causal analysis."""
import csv,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def csv_rows(name):
    with (META/name).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def obj(name):
    return json.loads((META/name).read_text(encoding="utf-8"))
base=csv_rows("c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv")
base24=csv_rows("c01_fy2024_school_enrollment_and_nonattendance_original_table_cells_20261201.csv")
fy22=obj("c01_fy2022_school_basic_six_workbooks_owner_denominator_reconciliation_20261201.json")
fy23=obj("c01_fy2023_2024_elementary_junior_ownership_school_stage_source_reconciliation_20261201.json")
details=obj("c01_fy2023_2024_compulsory_national_private_direct_47pref_original_reconciliation_20261201.json")
old=obj("c01_fy2022_compulsory_owner_7_9_direct_grade_source_validation_20261201.json")
arch=obj("c01_fy2023_2024_school_basic_48_75_102_original_archive_20261201.json")
legacy=obj("c01_fy2017_2020_2021_seven_original_school_stage_reconciliation_20261201.json")
original2017=obj("c01_fy2017_compulsory102_original_direct_owner_source_20261201.json")
checks=0;errors=[]
def test(good,msg):
    global checks
    checks+=1
    if not good:errors.append(msg)
owners=("national","public","private","all")
schools=("elementary","junior_high")
published={}
for r in base:
    if r["school_type"] in schools:
        key=(int(r["fiscal_year"]),r["school_type"],r["school_ownership"])
        test(key not in published,f"{key}: duplicated census record")
        published[key]=int(r["enrolled_original_headcount"])
for r in base24:
    if r["school_type"] in schools:
        key=(int(r["fiscal_year"]),r["school_type"],r["school_ownership"])
        test(key not in published,f"{key}: duplicated census record")
        published[key]=int(r["students_enrolled_on_reference_date"])
expected={(y,s,o) for y in range(2017,2025) for s in schools for o in owners}
test(set(published)==expected,"Need 64 original C01 school-owner enrollment cells")
src22={(2022,r["school_type"],r["school_ownership"]):r for r in fy22["owner_reconciliations"]}
src23={(int(r["fiscal_year"]),r["school_type"],r["school_ownership"]):r for r in fy23["owner_rows"]}
src2017={(2017,r["school_type"],r["school_ownership"]):r for r in original2017["owner_direct_cases"]}
srclegacy={(int(r["year"]),r["school_type"],r["ownership"]):r
           for r in legacy["original_school_only_and_direct_compulsory_scope"]
           if r["direct_source_stage_reconciled"]}
test(fy22["direct_complete_owner_reconciliations"]==8 and len(src22)==8,"2022 8/8 direct stage source gate not confirmed")
test(fy23["direct_owner_school_cases"]==16 and len(src23)==16,"2023/2024 16/16 stage source gate not confirmed")
test(old["all_direct_independent"] is True and old["national_private_grade_source_validation"]=="PASS",
     "2022 47-prefecture national/private grade source gate failed")
test(details["passed"] is True and details["source_original_prefecture_rows"]==188 and details["new_direct_count"]==8,
     "2023/2024 prefecture national/private source QA failed")
test(legacy["passed"] is True and legacy["verified_direct_elementary_owner_cases"]==4 and len(srclegacy)==4,
     "2017/2020/2021 seven-source legacy exact original stage audit not confirmed")
test(original2017["status"]=="PASS_DIRECT_SOURCE_2017_ELEMENTARY_ALL_PUBLIC" and
     len(src2017)==2 and original2017["checks_total"]>=12 and not original2017["errors"],
     "2017 national/public elementary original compulsory school 102 QA not verified")
test(arch["complete"] is True and arch["archived_count"]==8,
     "2023/2024 original 8-table archive not verified")
rows=[];direct=0
for y in range(2017,2025):
    for school in schools:
        for owner in owners:
            key=(y,school,owner)
            from_source=(src22.get(key) if y==2022 else src23.get(key) if y>=2023
                         else src2017.get(key) if y==2017 else srclegacy.get(key))
            verified=False
            if from_source:
                if y==2022:
                    verified=bool(from_source["source_independence_complete"] and from_source["arithmetic_sum_equals_publication"])
                    val=from_source["published_absenteeism_enrollment"]
                elif y>=2023:
                    verified=bool(from_source["source_all_components_independent"] and
                                  from_source["original_school_stage_and_C01_match"])
                    val=from_source["C01_absenteeism_table_enrollment_original"]
                elif y==2017:
                    verified=bool(from_source["independently_direct_source_matched"])
                    val=from_source["C01_original_enrollment"]
                else:
                    verified=bool(from_source["direct_source_stage_reconciled"])
                    val=from_source["C01_enrolled_original"]
                test(val==published.get(key),f"{key}: original survey census value mismatch")
                test(verified,f"{key}: source component incomplete")
            if verified:direct+=1
            rows.append({"year":y,"school_type":school,"school_ownership":owner,
              "published_C01_enrollment":published.get(key),
              "original_school_stage_component_verified":verified,
              "source_status":"DIRECT_SOURCE_STAGE_COMPLETE" if verified else "HOLD_SOURCE_STAGE_UNVERIFIED",
              "statistical_adoption":"HOLD_DEFINITION_BREAK",
              "recorded_at_jst":NOW})
test(len(rows)==64 and direct==30,"Expected 30/64 independent original stage matches")
year_counts={str(y):{"direct":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
                     "held":sum(r["year"]==y and not r["original_school_stage_component_verified"] for r in rows)}
             for y in range(2017,2025)}
for y in range(2017,2025):
    expected_year=8 if y>=2022 else 2 if y in (2017,2020,2021) else 0
    test(year_counts[str(y)]["direct"]==expected_year,
         f"{y}: invalid year-specific original source coverage")
result={"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v2",
"recorded_at_jst":NOW,"owner_rows":rows,"year_summary":year_counts,
"original_C01_pdf_enrollment_cells":len(rows),"direct_independent_school_stage_source_cases":direct,
"independent_school_stage_source_holds":len(rows)-direct,
"checks_total":checks,"errors":errors,"passed":not errors,
"analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK",
"no_rates_or_statistical_analysis":True}
p=META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json"
p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：2017～2024年度在籍分母の学校段階別・設置者別一次資料監査",
"",f"記録日時（日本時間）：{NOW}",
"",f"64組中の学校段階構成要素の独立原Excel直接照合：{direct}組、未了{64-direct}組。",
f"整合性検査：{checks}件、不一致：{len(errors)}件。",
"","| 年度 | 直接原表照合 | 保留 |","|---|---:|---:|"]
for y in range(2017,2025):
    lines.append(f"| {y} | {year_counts[str(y)]['direct']}/8 | {year_counts[str(y)]['held']}/8 |")
lines+=["","2022～2024年度は国公私立・全国計×小中の構成成分を独立原表で確認。",
"2020・2021年度の小学校相当・全国計／公立の計4区分は、旧様式原Excelを含む7原本の直接照合で追加完了。",
"2017年度小学校相当の全国計・公立2区分は、旧様式の表48と新規保全の表102の原セル照合で完了。",
"2017年度の残り6区分、2018～2019年度全16区分、2020～2021年度の各残り6区分は未照合。",
"2017年表102の出典：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031656732",
"2017年表102原セル直接検証：data/metadata/c01/c01_fy2017_compulsory102_original_direct_owner_source_20261201.json",
"2020～2022年度の長期欠席判定定義は他年度と相違し、統計分析や因果推定の採用はHOLD。",
"出典：GitHubのC01原表PDF・e-Stat原Excel（それぞれSHA256を検証済み）。",
"","監査JSON： "+str(p.relative_to(ROOT))]
if errors:lines+=["エラー："]+["- "+e for e in errors]
(DOC/"C01_FY2017_2024_SCHOOL_STAGE_SOURCE_OWNERSHIP_COVERAGE_GATE_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"direct":direct,"held":64-direct,"checks":checks,"errors":errors},ensure_ascii=False))
if errors:raise SystemExit("FY2017–2024 C01 original school-stage source QA failed")
