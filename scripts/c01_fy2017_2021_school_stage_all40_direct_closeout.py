#!/usr/bin/env python3
"""C01 2017–21 original-source stage/owner 40-cell independent closeout.

The 20 published school-basic source XLSX and ten unpublished
national/private compulsory-school original XLSX are distinct inputs.
No original or year/owner value is inferred from an adjacent identifier.
Do not use unpublished first 全国 summary sheet as owner-specific.
Only reconciliation, not any prevalence or policy effect estimate.
"""
import csv,hashlib,json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def load(name):return json.loads((M/name).read_text(encoding="utf-8"))
previous=load("c01_fy2017_2021_school_basic_20_xlsx_stage_owner_partial_direct_audit_20261201.json")
published_archive=load("c01_fy2017_2021_school_basic_20_original_excel_sha_archive_20261201.json")
additional=load("c01_fy2017_2021_compulsory_national_private_47pref_original_sha_archive_20261201.json")
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    original_mext=list(csv.DictReader(f))
errors=[];checks=0
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
check(previous["passed"] is True and previous["all_public_direct_original_comparisons"]==20,
      "2017-21 20 published source xlsx original public/all owner audit is not PASS")
check(published_archive["complete"] and published_archive["archived_count"]==20,
      "20 original published School Basic workbooks must be archived")
check(additional["passed"] is True and additional["source_prefecture_rows"]==470,
      "10 original national/private Excel and 470 primary prefecture source rows not verified")
additional_lookup={(int(x["fiscal_year"]),x["school_ownership"]):x for x in additional["source_workbooks"]}
check(len(additional_lookup)==10,"10 exact unpublished school-year/ownership original XLSX required")
for source in additional["source_workbooks"]:
    file=ROOT/(source["archive_path"] or "MISSING")
    check(file.is_file(),f"{source['fiscal_year']}/{source['school_ownership']}: original source raw file absent")
    if file.is_file():
        check(hashlib.sha256(file.read_bytes()).hexdigest()==source["original_sha256"],
              f"{source['fiscal_year']}/{source['school_ownership']}: source SHA mismatch")
    check(source["status"]=="ORIGINAL_47_PREFECTURE_GRADE_CELLS_SOURCE_VERIFIED" and
          source["original_prefecture_rows"]==47,
          f"{source['fiscal_year']}/{source['school_ownership']}: original 47-prefecture grade verification not complete")
records=[]
for item in previous["owner_reconciliations"]:
    y=item["fiscal_year"];school=item["school_type"];owner=item["school_ownership"]
    count=item["C01_enrolled_original_headcount"]
    check(sum(int(x["enrolled_original_headcount"])==count for x in original_mext
              if x["fiscal_year"]==str(y) and x["school_type"]==school and x["school_ownership"]==owner)==1,
          f"{y}/{school}/{owner}: published C01 original PDF value differs or missing")
    baseline=item["school_basic_compulsory_stage_direct_original"]
    newly=None;sha=None
    if owner in ("national","private"):
        orig=additional_lookup.get((y,owner))
        if orig:
            newly=orig["early_grades_1_6"] if school=="elementary" else orig["late_grades_7_9"]
            sha=orig["original_sha256"]
        check(newly==item["compulsory_stage_needed_from_C01_not_independent"],
              f"{y}/{school}/{owner}: primary source stage does not match previous held residual")
        stage=newly
    else:
        check(item["direct_source_school_stage_complete"] is True,
              f"{y}/{school}/{owner}: previous direct stage not independently verified")
        stage=baseline
    valid=all(v is not None for v in
              (item["school_basic_standalone_original"],item["school_basic_secondary_early_original"],stage,count))
    total=(item["school_basic_standalone_original"]+
           item["school_basic_secondary_early_original"]+stage) if valid else None
    matched=total==count
    check(matched,f"{y}/{school}/{owner}: original school/basic stage source total differs from MEXT")
    records.append({"fiscal_year":y,"school_type":school,"school_ownership":owner,
                    "published_C01_enrolled_original":count,
                    "school_basic_standalone_original":item["school_basic_standalone_original"],
                    "compulsory_early_or_late_original":stage,
                    "secondary_early_original":item["school_basic_secondary_early_original"],
                    "original_sum":total,
                    "direct_original_components_verified":matched,
                    "source_status":"DIRECT_ORIGINAL_SOURCE_STAGE_OWNER_RECONCILED" if matched else "HOLD",
                    "unpublished_owner_source_sha256":sha,
                    "source_method":"47_prefectural_original_grade_row5" if sha else "published_school_basic_worksheet_original_grades",
                    "analytical_status":"HOLD_CROSS_YEAR_LONG_ABSENCE_DEFINITION"})
check(len(records)==40 and all(x["direct_original_components_verified"] for x in records),
      "All 40 FY2017-21 school owner cases must be primary-source direct reconciled")
for year in range(2017,2022):
    for school in ("elementary","junior_high"):
        subset=[x for x in records if x["fiscal_year"]==year and x["school_type"]==school]
        d={x["school_ownership"]:x for x in subset}
        check(len(d)==4 and sum(d[o]["compulsory_early_or_late_original"] for o in
                               ("national","public","private"))==d["all"]["compulsory_early_or_late_original"],
              f"{year}/{school}: original owner stage source totals do not add to all owner")
passed=not errors
out={"schema":"c01_fy2017_2021_all40_independent_original_school_stage_owner_closeout_v1",
     "recorded_at_jst":NOW,"records":records,"newly_source_direct_cases":20,
     "previously_source_direct_cases":20,
     "all_five_year_direct_cases":sum(r["direct_original_components_verified"] for r in records),
     "checks_total":checks,"errors":errors,"passed":passed,
     "published_original_workbooks":20,"additional_unpublished_original_workbooks":10,
     "original_unpublished_prefecture_rows":additional["source_prefecture_rows"],
     "scope_only":"SCHOOL_TYPE_ENROLMENT_DENOMINATOR_COMPONENTS",
     "statistical_analysis":"NOT_PERFORMED",
     "cross_year_absence_threshold_adoption":"HOLD_2020_2022_CRITERION_DISCONTINUITY"}
p=M/"c01_fy2017_2021_all40_direct_original_stage_owner_closeout_20261201.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2017～2021年度の小中学校設置者別在籍数・一次原表40区分の照合",
"",f"記録日時（日本時間）：{NOW}",
"",f"小中×全国計・国公私立×5年度＝40組。直接原表構成要素の照合済：{out['all_five_year_direct_cases']}組。",
f"原本30ファイル・うち国立私立の都道府県別原セル470行・品質検査{checks}件、不一致{len(errors)}件。",
"","2020～2022年度の長期欠席30日判定の対象変更を引き続き分析HOLD。",
"研究上の原資料照合であり、率・因果・政策効果推定は行わない。",
f"詳細：{p.relative_to(ROOT)}"]
if errors:lines+=["不一致："]+["- "+e for e in errors]
(DOC/"C01_FY2017_2021_ALL40_ORIGINAL_OWNER_SCHOOL_STAGE_CLOSEOUT_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"passed":passed,"checks":checks,"direct_cases":out["all_five_year_direct_cases"],"errors":errors},ensure_ascii=False))
if not passed:raise SystemExit("2017–2021 C01 40 original source owner-stage cases not independently closed")
