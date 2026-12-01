#!/usr/bin/env python3
"""C01 2017–2024 long-absence definition and source-denominator integrity gate.

A source audit only. It does not estimate any attendance rate, prevalence, effect,
or adjusted cross-year series. Invalid or unverified reference dates remain held.
"""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "data/metadata/c01"
DOCS = ROOT / "docs"
NOW = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")

def read_csv(filename):
    with (META / filename).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))

reg = read_csv("c01_fy2017_2024_school_type_long_absence_definition_audit_20261201.csv")
hs = read_csv("c01_fy2017_2024_high_school_enrollment_denominator_source_cells_20261201.csv")
enrolled24 = read_csv("c01_fy2024_school_enrollment_and_nonattendance_original_table_cells_20261201.csv")
elem_jr = read_csv("c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv")
prev_numerators = read_csv("c01_fy2017_2022_school_establishment_original_pdf_cell_audit_20261201.csv")
nonidentical_examples = read_csv("c01_schoolbasic_vs_absenteeism_nonidentical_elementary_denominator_examples_20261201.csv")
schoolbasic_evidence = json.loads((META / "c01_fy2017_2022_school_basic_may1_official_reference_evidence_20261201.json").read_text(encoding="utf-8"))
schoolbasic_by_year = {int(x["fiscal_year"]): x for x in schoolbasic_evidence["records"]}
duration = json.loads((META / "c01_fy2017_2024_high_school_native_duration_definition_crosswalk_20261201.json").read_text(encoding="utf-8"))
official = json.loads((META / "c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").read_text(encoding="utf-8"))
sources = {int(x["fiscal_year"]): x for x in official["documents"]}
errors = []
checks = Counter()

def check(condition, explanation, category):
    checks[category] += 1
    if not condition:
        errors.append(explanation)

expected_owners = {"national", "public", "private", "all"}
expected_school_types = {"elementary", "junior_high", "high_school"}
check(len(reg) == 24, "definition register must have 24 rows", "structure")
check(len(hs) == 32, "high school denominator register must have 32 rows", "structure")
check(len(enrolled24) == 16, "2024 enrollment source register must have 16 rows", "structure")
check(len(elem_jr) == 84, "2017–2023 elementary/junior enrollment register must have 84 rows", "structure")
check(len(duration["annual_records"]) == 8, "duration definition register must have 8 years", "structure")
for year in range(2017, 2025):
    year_defs = [x for x in reg if int(x["fiscal_year"]) == year]
    check({x["school_type"] for x in year_defs} == expected_school_types,
          f"{year}: school groups missing/duplicated", "definition_groups")
    covid = 2020 <= year <= 2022
    expected_basis = "ABSENCE_PLUS_SUSPENSION_BEREAVEMENT_DAYS" if covid else "ABSENCE_DAYS_ONLY"
    for record in year_defs:
        check(record["days_threshold"] == "30", f"{year}/{record['school_type']}: threshold !=30", "threshold")
        check(record["long_absence_threshold_basis"] == expected_basis,
              f"{year}/{record['school_type']}: incorrect source threshold basis", "definition_basis")
        check((record["reason_covid_avoidance_separately_available"] == "YES") == covid,
              f"{year}/{record['school_type']}: COVID reason category", "reason_categories")
        check(int(record["number_of_reason_columns"]) == (5 if covid else 4),
              f"{year}/{record['school_type']}: incorrect reason count", "reason_categories")
        check(record["yearly_primary_pdf_url"] == sources[year]["official_url"] and
              record["yearly_primary_pdf_sha256"] == sources[year]["sha256"],
              f"{year}/{record['school_type']}: official PDF provenance mismatch", "source_reference")
        if record["school_type"] == "high_school":
            check(record["native_high_school_absence_duration_band_count"] == ("4" if year <= 2022 else "5"),
                  f"{year}: high school duration bands", "school_period_structure")
        else:
            check(record["native_high_school_absence_duration_band_count"] == "NOT_AUDITED_HERE",
                  f"{year}/{record['school_type']}: high school bands incorrectly applied", "school_period_structure")
        check(record["analysis_status"].startswith("HOLD"),
              f"{year}/{record['school_type']}: analysis authorization breached", "research_gate")
    his = [x for x in hs if int(x["fiscal_year"]) == year]
    check({x["school_ownership"] for x in his} == expected_owners,
          f"{year}: high-school ownership rows missing/duplicated", "high_school_ownership")
    for col in ("enrolled_published_headcount", "nonattendance_published_headcount"):
        if len(his) == 4:
            total = int(next(x[col] for x in his if x["school_ownership"] == "all"))
            sub = sum(int(x[col]) for x in his if x["school_ownership"] != "all")
            check(total == sub, f"{year}: ownership total invalid for {col}", "high_school_ownership")
    for row in his:
        check(row["original_pdf_url"] == sources[year]["official_url"] and
              row["source_pdf_sha256"] == sources[year]["sha256"],
              f"{year}/{row['school_ownership']}: high school PDF mismatch", "source_reference")
        check(row["standalone_derived_nonattendance_rate"] == "NOT_COMPUTED",
              f"{year}/{row['school_ownership']}: prohibited derived rate", "research_gate")
        if year == 2024:
            check(row["enrollment_reference_date_and_census_scope_status"].startswith("2024-05-01"),
                  f"{year}/{row['school_ownership']}: enrollment reference date missing", "reference_date")
        else:
            check(row["enrollment_reference_date_and_census_scope_status"].startswith(f"{year}-05-01_VERIFIED_IN_ORIGINAL_HIGH_SCHOOL"),
                  f"{year}/{row['school_ownership']}: yearly May 1 high-school enrollment reference date not audited", "reference_date")
    dr = [x for x in duration["annual_records"] if x["fiscal_year"] == year]
    check(len(dr) == 1, f"{year}: native period register", "duration_integrity")
    if len(dr) == 1 and len(his) == 4:
        d = dr[0]
        check(d["nonattendance_published_count"] == int(next(x["nonattendance_published_headcount"] for x in his if x["school_ownership"] == "all")),
              f"{year}: published high-school nonattendance mismatch", "duration_integrity")
        check(sum(v for v in d["unmodified_publication_cells"].values() if isinstance(v, int)) == d["nonattendance_published_count"],
              f"{year}: duration cells do not add up", "duration_integrity")



# Government-published school-category totals are not interchangeable with
# absenteeism denominators that include other school stages.
official_basic_school_only = {2018: 6427867, 2022: 6151305}
check(len(nonidentical_examples)==2, "expected two separate survey coverage examples",
      "denominator_scope_counterexamples")
for ex in nonidentical_examples:
    y=int(ex["fiscal_year"])
    matches=[r for r in elem_jr if r["fiscal_year"]==str(y) and
             r["school_type"]=="elementary" and r["school_ownership"]=="all"]
    check(y in official_basic_school_only and
          int(ex["school_basic_enrolled_students"])==official_basic_school_only.get(y),
          f"{y}: published basic survey school-only total does not match primary snapshot",
          "denominator_scope_counterexamples")
    check(len(matches)==1 and
          int(ex["absenteeism_survey_enrolled_students"])==int(matches[0]["enrolled_original_headcount"]),
          f"{y}: absenteeism record mismatch with saved government source",
          "denominator_scope_counterexamples")
    check(ex["values_equal"]=="FALSE" and ex["rate_estimation"]=="NOT_COMPUTED" and
          ex["analysis_status"].startswith("HOLD"),
          f"{y}: invalid survey substitution or derived rate",
          "denominator_scope_counterexamples")

# School Basic Survey dates are independent of the absenteeism denominator.
for year in range(2017,2023):
    source=schoolbasic_by_year.get(year)
    check(source is not None, f"{year}: missing School Basic Survey date evidence", "school_basic_independent_evidence")
    if source is None:
        continue
    check(source["school_basic_reference_date"] == f"{year}-05-01",
          f"{year}: wrong annual school basic census date", "school_basic_independent_evidence")
    check(source["year_specific_official_evidence"] is True,
          f"{year}: primary year-specific survey evidence missing", "school_basic_independent_evidence")
    check(source["absenteeism_table_denominator_direct_same_source_cell_match"] is False,
          f"{year}: unjustified inter-survey equivalence", "school_basic_independent_evidence")
    for school in ("elementary", "junior_high"):
        matches=[q for q in reg if q["fiscal_year"]==str(year) and q["school_type"]==school]
        check(len(matches)==1 and matches[0]["denominator_scope_and_ref_date_verified"].startswith(
              f"SCHOOL_BASIC_{year}-05-01_PRIMARY_VERIFIED__"),
              f"{year}/{school}: definition crosswalk not updated", "school_basic_independent_evidence")
    for row in (r for r in elem_jr if r["fiscal_year"]==str(year)):
        check(row["reference_date"] == "" and
              f"SCHOOL_BASIC_OWN_DATE_{year}-05-01_PRIMARY_VERIFIED" in row["reference_date_status"] and
              "LINK_UNVERIFIED" in row["reference_date_status"],
              f"{year}/{row['school_type']}/{row['school_ownership']}: falsely verified denominator date",
              "school_basic_independent_evidence")

check({x["school_type"] for x in enrolled24} ==
      {"elementary", "junior_high", "elementary_and_junior_high", "high_school"},
      "2024 school types missing", "enrollment_2024")
for name in ("elementary", "junior_high", "elementary_and_junior_high", "high_school"):
    rr = [x for x in enrolled24 if x["school_type"] == name]
    check({x["school_ownership"] for x in rr} == expected_owners,
          f"2024 {name}: ownership rows missing", "enrollment_2024")
    for col in ("students_enrolled_on_reference_date", "nonattendance_for_fiscal_year"):
        if len(rr) == 4:
            total = int(next(x[col] for x in rr if x["school_ownership"] == "all"))
            sub = sum(int(x[col]) for x in rr if x["school_ownership"] != "all")
            check(total == sub, f"2024 {name}: invalid owner sum for {col}", "enrollment_2024")
    for row in rr:
        check(row["denominator_reference_date"] == "2024-05-01",
              f"2024 {name}: census date mismatch", "reference_date")
        check(row["source_pdf_url"] == sources[2024]["official_url"] and row["source_pdf_sha256"] == sources[2024]["sha256"],
              f"2024 {name}: official source mismatch", "source_reference")
        check(row["rate_calculation_status"] == "NOT_COMPUTED",
              f"2024 {name}: derived rate forbidden", "research_gate")

# Verify the 84 newly transcribed elementary/junior ownership-source records.
# Old-school census reference dates are not inferred from the high-school footnote.
previous = {(int(x["fiscal_year"]),x["school_type"]): x for x in prev_numerators}
for year in range(2017,2024):
    subs = [x for x in elem_jr if int(x["fiscal_year"])==year]
    check(len(subs)==12, f"{year}: expected 12 school × ownership rows", "elementary_junior_source")
    school_rows = {}
    for school in ("elementary","junior_high","elementary_and_junior_high"):
        group={x["school_ownership"]:x for x in subs if x["school_type"]==school}
        check(set(group)==expected_owners, f"{year}/{school}: missing/duplicate ownership", "elementary_junior_source")
        school_rows[school]=group
        if set(group)!=expected_owners:
            continue
        for field in ("enrolled_original_headcount","nonattendance_original_headcount"):
            own_sum=sum(int(group[o][field]) for o in ("national","public","private"))
            check(own_sum==int(group["all"][field]),
                  f"{year}/{school}: invalid {field} owner sum", "elementary_junior_source")
        for ownership,row in group.items():
            check(row["primary_pdf_url"]==sources[year]["official_url"] and
                  row["primary_pdf_sha256"]==sources[year]["sha256"],
                  f"{year}/{school}/{ownership}: original report SHA/URL mismatch", "source_reference")
            check(row["analysis_status"].startswith("HOLD"),
                  f"{year}/{school}/{ownership}: unsanctioned analysis upgrade", "research_gate")
            if year == 2023:
                check(row["reference_date"]=="2023-05-01" and
                      row["reference_date_status"]=="PRIMARY_TABLE_FOOTNOTE_VERIFIED",
                      f"{year}/{school}/{ownership}: reference date mismatch", "reference_date")
            else:
                check(row["reference_date"]=="" and "UNVERIFIED" in row["reference_date_status"],
                      f"{year}/{school}/{ownership}: unjustified May1 census date", "reference_date")
            if year<=2022 and school in ("elementary","junior_high"):
                expected=previous.get((year,school))
                key={"national":"national_schools","public":"public_schools",
                     "private":"private_schools","all":"all_establishments"}[ownership]
                check(expected is not None and int(row["nonattendance_original_headcount"])==int(expected[key]),
                      f"{year}/{school}/{ownership}: prior source numerator disagreement", "elementary_junior_numerator")
    if all(set(school_rows[s])==expected_owners for s in school_rows):
        for ownership in expected_owners:
            a=school_rows["elementary"][ownership]
            b=school_rows["junior_high"][ownership]
            c=school_rows["elementary_and_junior_high"][ownership]
            for field in ("enrolled_original_headcount","nonattendance_original_headcount"):
                check(int(a[field])+int(b[field])==int(c[field]),
                      f"{year}/{ownership}: elementary+jr sum mismatch on {field}",
                      "elementary_junior_source")
        if year==2023:
            check(int(school_rows["elementary"]["all"]["nonattendance_original_headcount"])==130370,
                  "2023 elementary primary total mismatch", "elementary_junior_numerator")
            check(int(school_rows["junior_high"]["all"]["nonattendance_original_headcount"])==216112,
                  "2023 junior high primary total mismatch", "elementary_junior_numerator")
            check(int(school_rows["elementary_and_junior_high"]["all"]["enrolled_original_headcount"])==9321243,
                  "2023 combined enrollment primary total mismatch", "elementary_junior_source")

for owner in expected_owners:
    group = {x["school_type"]: x for x in enrolled24 if x["school_ownership"] == owner}
    for col in ("students_enrolled_on_reference_date", "nonattendance_for_fiscal_year"):
        check(int(group["elementary"][col]) + int(group["junior_high"][col]) == int(group["elementary_and_junior_high"][col]),
              f"2024 {owner}: elementary+jr inconsistent for {col}", "enrollment_2024")
    hs24 = next(x for x in hs if x["fiscal_year"] == "2024" and x["school_ownership"] == owner)
    check(int(hs24["enrolled_published_headcount"]) == int(group["high_school"]["students_enrolled_on_reference_date"]),
          f"2024 {owner}: high-school source denominators disagree", "enrollment_2024")

result = {
    "schema": "c01_2017_2024_long_absence_definition_enrollment_integrity_gate_v1",
    "recorded_at_jst": NOW,
    "definition_school_year_rows": len(reg),
    "high_school_enrollment_year_ownership_rows": len(hs),
    "fy2024_school_enrollment_rows": len(enrolled24),
    "fy2017_2023_elementary_junior_enrollment_rows": len(elem_jr),
    "school_basic_independent_years_verified": len(schoolbasic_by_year),
    "denominator_scope_counterexample_rows": len(nonidentical_examples),
    "checks_by_class": dict(checks),
    "checks_total": sum(checks.values()),
    "errors": errors,
    "passed": not errors,
    "no_derived_rates_or_independent_statistics": True,
    "denominator_adoption": "FY2017_2024_HS_CENSUS_DATE_VERIFIED__FY2023_2024_ELEM_JR_REFERENCE_DATE_VERIFIED__FY2017_2022_ELEM_JR_REFERENCE_DATE_HOLD",
    "analysis_adoption": "HOLD",
    "source_paths": [
        "data/metadata/c01/c01_fy2017_2024_school_type_long_absence_definition_audit_20261201.csv",
        "data/metadata/c01/c01_fy2017_2024_high_school_enrollment_denominator_source_cells_20261201.csv",
        "data/metadata/c01/c01_fy2024_school_enrollment_and_nonattendance_original_table_cells_20261201.csv",
        "data/metadata/c01/c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv",
        "data/metadata/c01/c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json",
        "data/metadata/c01/c01_fy2017_2022_school_basic_may1_official_reference_evidence_20261201.json",
        "data/metadata/c01/c01_schoolbasic_vs_absenteeism_nonidentical_elementary_denominator_examples_20261201.csv",
    ]
}
out = META / "c01_fy2017_2024_definition_denominator_integrity_gate_20261201.json"
out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
report = DOCS / "C01_FY2017_2024_DEFINITION_DENOMINATOR_INTEGRITY_GATE_20261201.md"
report.write_text("\n".join([
    "# C01：2017～2024年度の定義・在籍分母の独立品質ゲート",
    "",
    f"記録日時（日本時間）：{NOW}",
    "",
    f"- 年度×学校種の定義原表：{len(reg)}行",
    f"- 高校年度×設置者の在籍原表：{len(hs)}行",
    f"- 2024年度学校種×設置者の在籍原表：{len(enrolled24)}行",
    f"- 2017～2023年度小中学校種×設置者の在籍原表：{len(elem_jr)}行",
    f"- 2017～2022年度の学校基本調査5月1日基準日：{len(schoolbasic_by_year)}年度（不登校調査の分母と未直結）",
    f"- 独立整合性検証：{sum(checks.values())}件",
    f"- 不一致：{len(errors)}件",
    f"- 判定：{'PASS' if not errors else 'FAIL'}",
    "",
    "2020～2022年度の30日判定と感染回避理由の独立列、2023年度の定義復帰、",
    "小中・高校原表の学校種の分離、原本SHA256・URL、2017～2024年度高校の各年5月1日在籍基準日、",
    "2023～2024年度小中の5月1日基準日と2017～2022年度小中の未検証フラグ、人数セル加算・出典相互整合を検査した。",
    "",
    "未完了の母集団定義検査と研究分析採用ゲートはHOLDのまま維持。行政照会・推定統計なし。",
    "",
    "不一致一覧：",
    *([f"- {e}" for e in errors] if errors else ["- なし"]),
    "",
    f"JSON結果：`{out.relative_to(ROOT)}`"
]) + "\n", encoding="utf-8")
print(json.dumps({"recorded_at_jst": NOW, "checks_total": sum(checks.values()),
                  "errors": errors, "rows": [len(reg), len(hs), len(enrolled24), len(elem_jr)]}, ensure_ascii=False))
if errors:
    raise SystemExit("C01 definition/enrollment integrity gate failed")
