#!/usr/bin/env python3
"""C01 original ownership source coverage, 2017–2024. No prevalence or causal analysis."""
import csv,json,hashlib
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
original2018=obj("c01_fy2018_compulsory102_official_original_stage_qa_20261201.json")
school2018=obj("c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json")
secondary2018=obj("c01_fy2017_2019_secondary_181_original_short_archive_20261201.json")
original2019=obj("c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json")
secondary_legacy=obj("c01_fy2017_2020_2021_secondary181_legacy_new_direct_stage_qa_20261201.json")
secondary_legacy_archive=obj("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
fy2021_junior75=obj("c01_fy2021_junior75_original_four_owner_source_audit_20261201.json")
source95five=obj("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
source95new=obj("c01_fy2017_2021_unpublished_owner_grade_listing_and_95_source_audit_20261201.json")
source95old=obj("c01_fy2018_2019_compulsory95_prefecture_schoolcount_source_audit_20261201.json")
targets_history=obj("c01_fy2017_2021_compulsory_national_private_unpublished_source_targets_20261201.json")
municipal_sources=obj("c01_fy2017_2021_municipality_compulsory_grade_original_sources_20261201.json")
municipal_grade_qa=obj("c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json")
municipal_scope_qa=obj("c01_fy2017_2021_municipality_original_grade_owner_scope_boundary_20261201.json")
municipal_archive_secondary=obj("c01_fy2017_2021_compulsory_municipality_original_source_archive_20261201.json")
checks=0;errors=[]
def test(good,msg):
    global checks
    checks+=1
    if not good:errors.append(msg)
# Verify official original municipal grade-owner scope, and forbid
# incorrectly promoting reconstructed national/private grades as direct originals.
test(municipal_scope_qa["passed"] is True and municipal_scope_qa["checks_total"]>=94
     and not municipal_scope_qa["errors"] and
     len(municipal_scope_qa["year_source_audits"])==5 and
     municipal_scope_qa["original_grade_owner_direct_cases"]==10 and
     municipal_scope_qa["missing_national_private_original_grade_owner_cases"]==10,
     "Municipality original owner-grade scope boundary QA not PASS")
test(municipal_archive_secondary["passed"] is True and
     len(municipal_archive_secondary["original_workbooks"])==6 and
     not municipal_archive_secondary["errors"],
     "Original municipality six Excel sources not archived")
for row in municipal_archive_secondary["original_workbooks"]:
    x=ROOT/row["original_archive_path"]
    test(x.is_file() and hashlib.sha256(x.read_bytes()).hexdigest()==row["original_sha256"] if x.is_file() else False,
         "Independent official municipality original source SHA missing/changed: "+str(row["year"])+"/"+str(row["table_number"]))
test(all(not x["national_grade_owner_source_direct"] and
         not x["private_grade_owner_source_direct"] for x in municipal_scope_qa["year_source_audits"]),
     "Do not promote all/public municipality owner grade residual to direct source")

# Independently published municipal survey and annual published report table102
# have original source equality for FY2017-2021, 9 grades each, all and public.
# National/private source remains HOLD, regardless of the residual arithmetic.
test(municipal_sources["passed"] is True and
     municipal_sources["source_workbooks"]==6 and not municipal_sources["errors"],
     "2017-21 municipality 6 primary original Excel source archival QA failed")
test(municipal_grade_qa["passed"] is True and
     municipal_grade_qa["source_checks"]>=805 and
     municipal_grade_qa["original_grade_year_owner_cases"]==10 and
     not municipal_grade_qa["errors"],
     "2017-21 municipality vs published102 independent grade-sex QA failed")
test(len(municipal_grade_qa["comparisons"])==10 and
     all(c["status"]=="PASS_INDEPENDENT_MUNICIPAL_VS_PUBLISHED102_ORIGINAL_RECONCILIATION"
         and c["source_provenance"]=="TWO_SEPARATELY_PUBLISHED_ORIGINAL_XLSX_ALL_OR_PUBLIC"
         and len(c["nine_grade_source_cells"])==9 and
         c["municipal_source_B5_total"]==c["published102_total"]
         for c in municipal_grade_qa["comparisons"]),
     "A 2017-21 nine-grade national/public source comparison is missing")
test({(c["year"],c["owner"]) for c in municipal_grade_qa["comparisons"]}==
     {(y,o) for y in range(2017,2022) for o in ("all","public")},
     "2017-21 municipality source coverage is not the expected all/public 10 pairs")
for source in municipal_sources["sources"]:
    path=ROOT/source["original_archive_path"]
    test(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==source["source_sha256"] if path.is_file() else False,
         "2017-21 municipality original source SHA mismatch "+str(source["original_stat_inf_id"]))

# Supporting school-count evidence is not itself direct nine-grade enrollment.
# All 2017-2021 official table95 source originals remain independently anchored.
test(source95five["passed"] is True and source95five["source_checks"]>=1102
     and source95five["source_prefecture_rows"]==235 and not source95five["errors"],
     "Five-year original table95 47-prefecture owner school-count QA failed")
test(source95five["count_direct_original_owner_cells"]==939 and
     source95five["count_original_blank_derived_cells"]==1 and
     source95five["original_blank_owner_cells"][0]["original_value"] is None,
     "2021 Fukushima original private Y15 missing-cell provenance changed")
test([r["owner_school_count"]["private"] for r in source95five["years"]]==[0,0,0,1,1],
     "Original 2017-2021 private compulsory school-count series changed")
test(source95new["passed"] is True and len(source95new["historical_unpublished_categories"])==5
     and not source95new["errors"],
     "Historical unpublished category negative table7/9 listing audit failed")
test(len(targets_history["entries"])==10 and
     all(x["stat_inf_id"] is None and x["exact_e_stat_title"] is None and
         x["status"]=="HOLD_NO_7_OR_9_IN_HISTORICAL_CATEGORY__ALTERNATE_ORIGINAL_SOURCE_NEEDED"
         for x in targets_history["entries"]),
     "Old unpublished category incorrect table7/9 identity assumptions restored")
for source in source95new["table95_originals"]+source95old["source_workbooks"]:
    if "original_sha256" in source:
        sha=source["original_sha256"]
    else:sha=source["sha256"]
    path=ROOT/source["archive_path"]
    test(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==sha if path.is_file() else False,
         "Independent 2017-2021 school-count source95 workbook missing or SHA changed")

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
src2018={}
# FY2018: verify the original XLSX for table102, table181, and independently
# archived table48/75; do not promote national/private without direct stages.
test(original2018["status"]=="PASS_ORIGINAL_SOURCE_CROSSWALK_2018_ALL_PUBLIC_ELEMENTARY_JUNIOR__NATIONAL_PRIVATE_HELD"
     and original2018["verified_owner_school_cases"]==4
     and original2018["integrity_checks"]>=70 and not original2018["errors"],
     "2018 original compulsory102 independently reconciled all/public cases missing")
test(school2018["passed"] is True and not school2018["errors"],
     "2018 original table48/75 source arithmetic QA incomplete")
source2018=next((r for r in secondary2018["entries"] if r["fiscal_year"]==2018),None)
test(source2018 is not None and source2018["official_file_id"]=="000031776496",
     "2018 source table181 ID missing")
sources=[{"archive_path":original2018["original_archive_path"],"sha256":original2018["original_sha256"]}]
if source2018:
    sources.append({"archive_path":source2018["archive_path"],"sha256":source2018["original_source_sha256"]})
for source in sources:
    p=ROOT/source["archive_path"]
    test(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==source["sha256"] if p.is_file() else False,
         "2018 original table102/181 absent or SHA256 changed: "+str(p))
for school in schools:
    item=next((r for r in school2018["owner_source_records"] if r["school"]==school and r["owner"]=="all"),None)
    test(item is not None,"2018 original source QA missing "+school)
    if item:
        path=ROOT/"data/raw/education/c01/school_basic_2017_2021"/(
            "2018_"+school+"_statInfId_"+item["official_file_id"]+"_original.xlsx")
        test(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==item["sha256"] if path.is_file() else False,
             "2018 original table48/75 SHA256 changed: "+school)
comp_owner={r["owner"]:r for r in original2018["owner_rows"]}
secondary_vals={"all":int(source2018["sheets"][0]["first_10_rows"]["F9"]),
                "public":int(source2018["sheets"][1]["first_10_rows"]["F9"])} if source2018 else {}
school_owner={(r["school"],r["owner"]):r for r in school2018["published_comparison_not_adopted"]}
for owner in ("all","public"):
    test(owner in comp_owner,"2018 original table102 missing owner "+owner)
    if owner not in comp_owner:continue
    stage=comp_owner[owner]
    for school in schools:
        s=school_owner.get((school,owner))
        test(s is not None,"2018 original table48/75 owner missing "+school+"/"+owner)
        if not s:continue
        components=[s["school_only_source_F9"],stage["early_1_6"]] if school=="elementary" else [
            s["school_only_source_F9"],stage["late_7_9"],secondary_vals[owner]]
        val=sum(components)
        passed=val==s["published_C01_enrollment"]
        test(passed,"2018 exact source-component mismatch "+school+"/"+owner)
        src2018[(2018,school,owner)]={"independently_direct_source_matched":passed,
          "C01_original_enrollment":s["published_C01_enrollment"],
          "component_cells_original":components,
          "source_originals":["2018_school_table48_or_75","2018_compulsory102"]+(
             ["2018_secondary181"] if school=="junior_high" else [])}
test(len(src2018)==4,"2018 must have exactly 4 verified owner-stage school cases")
# FY2019 separately verified all/public stages from original government XLSX
# for tables48/75/102/181; national/private 102 stages remain held.
test(original2019["passed"] is True and original2019["integrity_checks"]>=228
     and original2019["verified_direct_owner_school_cases"]==4
     and not original2019["errors"],"2019 original 48/75/102/181 source gate failed")
for entry in original2019["originals"]+[original2019["table181"]]:
    original_path=ROOT/entry["archive_path"]
    digest=entry["original_sha256"] if "original_sha256" in entry else entry["sha256"]
    test(original_path.is_file() and hashlib.sha256(original_path.read_bytes()).hexdigest()==digest if original_path.is_file() else False,
         "2019 archived original Excel SHA256 invalid: "+str(original_path))
src2019={(2019,r["school_type"],r["ownership"]):r for r in original2019["source_reconciliations"]}
test(len(src2019)==4 and all(r["independently_direct_source_matched"] for r in src2019.values()),
     "FY2019 requires exactly 4 original direct owner-stage matches")
test(secondary_legacy["passed"] is True and secondary_legacy["checks_total"]>=183 and not secondary_legacy["errors"] and secondary_legacy["direct_junior_school_owner_cases"]==6,
     "2017/2020/2021 independently original junior-school secondary181 reconciliation failed")
test(secondary_legacy_archive["passed"] is True and not secondary_legacy_archive["errors"] and len(secondary_legacy_archive["sources"])==3,
     "Original secondary school three-year archive absent")
for record in secondary_legacy_archive["sources"]:
    pth=ROOT/record["archive_path"]
    test(pth.is_file() and hashlib.sha256(pth.read_bytes()).hexdigest()==record["original_sha256"] if pth.is_file() else False,
         "Original secondary181 source SHA mismatched "+str(record["year"]))
test(fy2021_junior75["passed"] is True and not fy2021_junior75["errors"],
     "FY2021 independently source verified table75 not PASS")
source_2021_junior=ROOT/fy2021_junior75["archive_path"]
test(source_2021_junior.is_file() and hashlib.sha256(source_2021_junior.read_bytes()).hexdigest()==fy2021_junior75["original_sha256"] if source_2021_junior.is_file() else False,
     "FY2021 original four-owner table75 SHA mismatch")
srcjunior_legacy={(r["year"],r["school_type"],r["ownership"]):r for r in secondary_legacy["direct_cases"]}
test(len(srcjunior_legacy)==6 and all(r["independently_direct_source_matched"] for r in srcjunior_legacy.values()),
     "Expected six new 2017/2020/2021 junior all/public source cases")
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
                         else (src2017.get(key) or srcjunior_legacy.get(key)) if y==2017 else src2018.get(key) if y==2018
                         else src2019.get(key) if y==2019 else srcjunior_legacy.get(key) if key in srcjunior_legacy else srclegacy.get(key))
            verified=False
            if from_source:
                if y==2022:
                    verified=bool(from_source["source_independence_complete"] and from_source["arithmetic_sum_equals_publication"])
                    val=from_source["published_absenteeism_enrollment"]
                elif y>=2023:
                    verified=bool(from_source["source_all_components_independent"] and
                                  from_source["original_school_stage_and_C01_match"])
                    val=from_source["C01_absenteeism_table_enrollment_original"]
                elif y in (2017,2018,2019) or key in srcjunior_legacy:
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
test(len(rows)==64 and direct==44,"Expected 44/64 independent original stage matches")
year_counts={str(y):{"direct":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
                     "held":sum(r["year"]==y and not r["original_school_stage_component_verified"] for r in rows)}
             for y in range(2017,2025)}
for y in range(2017,2025):
    expected_year=8 if y>=2022 else 4 if y in (2017,2018,2019,2020,2021) else 0
    test(year_counts[str(y)]["direct"]==expected_year,
         f"{y}: invalid year-specific original source coverage")
result={"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v8",
"recorded_at_jst":NOW,"owner_rows":rows,"year_summary":year_counts,
"original_C01_pdf_enrollment_cells":len(rows),"direct_independent_school_stage_source_cases":direct,
"independent_school_stage_source_holds":len(rows)-direct,
"checks_total":checks,"errors":errors,"passed":not errors,
"analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK",
"independent_municipality_vs_102_grade_2017_2021_source_comparisons":municipal_grade_qa["original_grade_year_owner_cases"],
"independent_municipality_vs_102_grade_2017_2021_checks":municipal_grade_qa["source_checks"],
"municipal_national_private_9grade_source_status":"HOLD_MUNICIPALITY_SOURCES_ONLY_ALL_AND_PUBLIC",
"municipal_original_owner_scope_source_checks":municipal_scope_qa["checks_total"],
"municipal_original_owner_scope_years":len(municipal_scope_qa["year_source_audits"]),
"municipal_scope_no_national_private_original":"VERIFIED_IN_THE_SIX_SOURCE_WORKBOOKS_ONLY",
"school_count_2017_2021_original_prefecture_rows":source95five["source_prefecture_rows"],
"school_count_2017_2021_original_cells_verified":source95five["count_direct_original_owner_cells"],
"school_count_2021_fukushima_private_Y15_status":"MISSING_SOURCE_CELL_ARITHMETIC_DERIVED_NOT_DIRECT",
"old_unpublished_table_7_9_owner_grade_status":"NOT_LISTED_IN_2017_2021_HISTORICAL_CATEGORY__OTHER_SOURCES_UNRESOLVED",
"source_grade_owner_direct_census_holds_2017_2021":20,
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
"2018年度の小・中学校相当の全国計・公立4区分を2018年表48・75・102・181の独立原Excelで照合完了。",
"2019年度の小・中学校相当の全国計・公立4区分を2019年表48・75・102・181の独立原Excelで照合完了。",
"2017・2020・2021年度の中学校相当全国計／公立計6区分は表75・102・181の旧／新様式原Excelにより直接照合完了。",
"2017～2021年度の各残り4区分（国立・私立）は学校段階の設置者別独立原表が未確定のため保留。",
"2017～2021年の表95学校数：全国47都道府県×5年度＝235行を照合。学校数は学年別在籍者分母ではないため直接照合件数には加えない。",
"2017～2021年度の市町村別集計の学年別原Excel6冊を保全し、報告書掲載の表102（別原本）と全国計・公立10組×9学年×男女を独立照合。805検査・不一致0。",
"市町村別原表の『全国計』『公立』から国立・私立を差し引いても、それは独立した国立・私立学年別原セルの発見には該当しない。直接照合は44/64、20組HOLDを継続。",
"市町村別原本対表102検証：data/metadata/c01/c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json",
"市町村別6原本の全設置者区分監査：data/metadata/c01/c01_fy2017_2021_municipality_original_grade_owner_scope_boundary_20261201.json",
"2017～2020の表5（各16シート）は学年別原表が計・公立のみ。2021の表4/5（各48シート）は別原表で計・公立のみ。国立／私立の独立原セルは保留。",
"2017～2019年の私立義務教育学校0校、2020～2021年1校を原表95で検証。2021年福島県Y15は原セル空欄のため設置者加法から0を算術補完（原セル直接値ではない）。",
"2017～2021年の旧未掲載集計には2022年式の表7・9が掲載されず、該当10件の探索対象を明示的に修正。他分類の有無は引き続き調査対象。",
"表95設置者別学校数監査：data/metadata/c01/c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json",
"2017・2020・2021年表181原本監査：data/metadata/c01/c01_fy2017_2020_2021_secondary181_legacy_new_direct_stage_qa_20261201.json",
"2019年表102一次資料：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031893777",
"2019年表48・75・102・181直接検証：data/metadata/c01/c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json",
"2018年表102一次資料：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031776417",
"2018年表102原セル照合：data/metadata/c01/c01_fy2018_compulsory102_official_original_stage_qa_20261201.json",
"2017年表102の出典：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031656732",
"2017年表102原セル直接検証：data/metadata/c01/c01_fy2017_compulsory102_original_direct_owner_source_20261201.json",
"2020～2022年度の長期欠席判定定義は他年度と相違し、統計分析や因果推定の採用はHOLD。",
"出典：GitHubのC01原表PDF・e-Stat原Excel（それぞれSHA256を検証済み）。",
"","監査JSON： "+str(p.relative_to(ROOT))]
if errors:lines+=["エラー："]+["- "+e for e in errors]
(DOC/"C01_FY2017_2024_SCHOOL_STAGE_SOURCE_OWNERSHIP_COVERAGE_GATE_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"direct":direct,"held":64-direct,"checks":checks,"errors":errors},ensure_ascii=False))
if errors:raise SystemExit("FY2017–2024 C01 original school-stage source QA failed")
