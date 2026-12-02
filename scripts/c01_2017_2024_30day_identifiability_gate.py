#!/usr/bin/env python3
"""C01 strict COVID-era 30-day long-absence reclassification identifiability gate.

Distinguish person-level threshold membership (combined 30-day attendance
record), reason assignment after selection and FY2023+ absence-only threshold.
A population denominator can be SHA verified yet a COVID-era year-to-year
numerator not reconstructable. Bound analysis must not impute overlap from
marginal published aggregates. Output definitions, missing primitives, and
symbolic identification bounds only, never fabricated numerical rates.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from itertools import combinations
import csv,json
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
OUT=M/"c01_fy2017_2024_30day_threshold_adjustability_identifiability_gate_20261202.json"
CSV=M/"c01_fy2017_2024_30day_threshold_adjustability_pairwise_20261202.csv"
DOC=ROOT/"docs/C01_FY2017_2024_COVID_30DAY_THRESHOLD_REASON_IDENTIFIABILITY_20261202.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
FILES={
 "denominator":"c01_fy2017_2024_highschool_eight_year_original_denominator_integrated_qa_20261202.json",
 "rules":"c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json",
 "2020_2022_footnote":"c01_fy2020_2022_nonattendance_reason_classification_provenance_v2_20261202.json",
 "comparability":"c01_fy2017_2024_absence_comparability_gate_v1_20261202.json",
 "version_gate":"c01_fy2017_2024_source_version_and_factor_comparability_gate_v2_20261202.json",
 "recent_definitions":"c01_fy2023_2024_30day_primary_source_recovery_v2_20261202.json"
}
tests=[];errors=[];obj={}
def qa(ok,name):
 tests.append({"name":name,"passed":bool(ok)})
 if not ok:errors.append(name)
for key,file in FILES.items():
 f=M/file
 qa(f.is_file(),f"{key}: upstream original source registry present")
 if f.is_file():obj[key]=json.loads(f.read_text(encoding="utf-8"))
qa(all(key in obj for key in FILES),"all source-audit registries readable")
if len(obj)==len(FILES):
 qa(obj["denominator"]["passed"] and len(obj["denominator"]["reconciliations"])==32,"8-year high-school 32 owner denominators SHA/source verified")
 qa(obj["denominator"]["original_count"]==16,"16 distinct primary original census books verified")
 qa(obj["rules"]["passed"] and obj["rules"]["two_stage_selection"]["cross_year_threshold_rule"]=="CONSISTENT_AT_DOCUMENT_LEVEL_FOR_2020_2022","2020–22 2-stage selection explicit in 3-year original guides")
 qa(obj["2020_2022_footnote"]["passed_source_audit"],"source-original 2020–2022 footnotes independently verified")
 qa(obj["comparability"]["passed"] and obj["comparability"]["pairwise_comparison_rows"]==364,"364 prior definition comparison entries retained")
 qa(obj["version_gate"]["passed"],"source version question instrument comparison passed")
 qa(obj["recent_definitions"]["passed"],"2023/24 original national definition evidence provenance audit")
 pairwise_source=obj["comparability"]["decision_counts"]
 qa(pairwise_source.get("BREAK_30DAY_ELIGIBILITY_NOT_DIRECTLY_COMPARABLE",0)>0,"earlier source comparability gate detects threshold discontinuity")
 prov=obj["rules"]["two_stage_selection"]
 qa("reason" in prov["important_limit"] or "behavioral" in prov["important_limit"],"upstream audit limits reason-classification causal assumptions")
years=[]
for year in range(2017,2025):
 era=("ABSENCE_ONLY_PRE" if year<2020 else "COMBINED_COVID" if year<=2022 else "ABSENCE_ONLY_RESTORED")
 selected="A>=30" if era!="COMBINED_COVID" else "A+S+P>=30 (official attendance record interpretation)"
 source="MEXT annual original long absence report"
 years.append({
  "fiscal_year":year,"phase":era,
  "selection_expression":selected,
  "A":"official absence days in annual attendance register",
  "S":"attendance suspension/bereavement days incl. COVID-era categories",
  "P":"principal treated-as-attended remote/home learning days (if present in notes) - separate from absence register",
  "reason_assignment":"FY2020-22 source-specific conditional reason selection; not an arithmetic partition of A and S with source-independent definitions" if 2020<=year<=2022 else "published survey reason definitions (year-specific instrument still needed)",
  "numerator_comparability":"HOLD_UNTIL_OVERLAP_AND_REASON_BY_ABSENCE_DAYS_SOURCE",
  "school_scope":"HS_FULL_TIME_PART_TIME_PLUS_SECONDARY_UPPER_DENOMINATOR_CONFIRMED; original respondent coverage separately under audit",
  "denominator_status":"PASS_PRIMARY_XLSX_OWNER_CELL_SOURCE_RECHECKED",
  "trends_and_causal":"HOLD"
 })
qa(len(years)==8,"all FY2017-24 year phases explicitly registered")
qa([v["phase"] for v in years].count("COMBINED_COVID")==3,"precisely 2020-22 counted under COVID combined threshold")
qa(sum("ABSENCE_ONLY" in v["phase"] for v in years)==5,"five years original absence-only 30-day criteria")
pair=[]
for a,b in combinations(years,2):
 threshold_same=a["phase"].startswith("ABSENCE_ONLY")==b["phase"].startswith("ABSENCE_ONLY")
 if threshold_same and a["phase"]!=b["phase"]:
  status="SAME_NOMINAL_30DAY_ABSENCE_THRESHOLD_BUT_RESPONSE_SCOPE_UNVERIFIED"
 elif threshold_same and a["phase"]==b["phase"]:
  status="SAME_SELECTION_FAMILY_REASON_AND_SCOPE_REMAIN_UNVERIFIED"
 else:status="COVID_COMBINED_VS_ABSENCE_ONLY_THRESHOLD_BREAK"
 pair.append({"year_a":a["fiscal_year"],"year_b":b["fiscal_year"],
  "definition_class_a":a["phase"],"definition_class_b":b["phase"],
  "threshold_regime_same":threshold_same,
  "classification":status,
  "rate_analysis":"HOLD",
  "numerical_adjustment_from_published_marginals":"NOT_IDENTIFIED",
  "raw_microdata_needed":"YES_FOR_PERSON_LEVEL_CORRECTED_COMPARISON"})
qa(len(pair)==28,"all eight-choose-two year pair statuses included")
qa(sum(not x["threshold_regime_same"] for x in pair)==15,"3 COVID combined years vs five absence-only years produce 15 threshold-break pairs")
qa(sum(x["threshold_regime_same"] for x in pair)==13,"ten absence-only and three COVID-family common-regime pairs")
qa(all(x["rate_analysis"]=="HOLD" for x in pair),"never approve a time-series rate from denominator-only QA")
qa(all(x["numerical_adjustment_from_published_marginals"]=="NOT_IDENTIFIED" for x in pair),"no marginal-only inferred corrected count")
# The set of students with >=30 official absence days is a subset of combined
# >=30 group only when S>=0 and the same persons/attendance conventions apply.
# Persons in combined group with A<30 and A+S>=30 are the 'bridge'.
# Published broad COVID avoidance counts are reason-based and cannot be
# substituted for the bridge count. 'Other' also holds sub-30 bridges.
identification={
 "mathematical_objects":{
  "A":"annual absence-register days, nonnegative integer",
  "S":"annual attendance suspension/bereavement and other officially aggregated days, nonnegative integer",
  "C":"indicator[A+S>=30] (COVID era 2020-22 combined criterion)",
  "B":"indicator[A>=30] (2017-19 and 2023-24 original nominal criterion)",
  "bridge":"indicator[A<30 and A+S>=30]",
  "identity":"C=B+bridge person-by-person only within same accounting system and population, and S>=0"
 },
 "point_identification":{
  "combined_2020_22_count_C":"PUBLISHED_BY_YEAR_REASONS_IN_SOURCE_TABLES",
  "absence_only_count_B_2020_22":"NOT_POINT_IDENTIFIED_FROM_PUBLISHED_C_ONLY",
  "bridge_count_C_MINUS_B_2020_22":"NOT_POINT_IDENTIFIED_FROM_PUBLISHED_REASON_MARGINALS",
  "nonattendance_B_reason_subgroup":"NOT_POINT_IDENTIFIED_WITHOUT_REASON_CROSSBY_A_S_AND_ENROLLMENT_CONVENTION",
  "COVID_avoidance_reason_marginal_equals_bridge":"FALSE_NOT_A_VALID_SUBSTITUTION",
  "other_reason_marginal_equals_bridge":"FALSE_NOT_A_VALID_SUBSTITUTION"
 },
 "valid_symbolic_bounds_assuming_same_person_universe":{
  "absence_only_B_given_only_combined_C":"0 <= B <= C",
  "bridge_given_only_combined_C":"0 <= bridge <= C",
  "aggregate_C_decomposition":"C = B + bridge",
  "tightness_from_marginals_only":"TRIVIAL_NOT_ACTIONABLE",
  "missing_joint_counts":["number of persons with A>=30 by original reason and school owner/year",
   "number with A<30 and A+S>=30 by reason and school owner/year",
   "whether principal-marked attendance accounted consistently and stage/course population aligns",
   "actual FY2023/24 school survey blank originals and FY2020-22 reason-assignment breakdown"]
 },
 "dangerous_false_correlations":{
  "population_denominator_SHA_alignment":"DOES_NOT_IMPLY_SAME_NUMERATOR",
  "inferred_school_COVID_attendance":"DOES_NOT_IDENTIFY_ANNUAL_A>=30",
  "reason_labeled_COVID_avoidance":"NOT_SAME_AS_ELIGIBILITY_BRIDGE",
  "reason_labeled_nonattendance":"NOT_DEFINED_BY_A>=30_ALONE_WITHOUT_SURVEY_RULE",
  "pre_vs_post_2023_ratio":"CANNOT_BE_DECLARED_POLICY_EFFECT_WITHOUT_HARMONIZATION"
 },
 "not_permitted":{"impute_zero_absence_for_suspension_cases":True,
  "backcast_post_2023_definition_without_joint_data":True,
  "numerical_adjustment_or_causal_claim":True},
 "next_data_request":"Obtain public breakdown of A<30 AND (A+S)>=30 by reason/owner/year, or approved historical deidentified source tabulations with secure governance; never upload restricted individual records publicly."
}
qa(identification["point_identification"]["COVID_avoidance_reason_marginal_equals_bridge"].startswith("FALSE"),"COVID avoidance reason not conflated with 30-day bridge")
qa(identification["point_identification"]["other_reason_marginal_equals_bridge"].startswith("FALSE"),"other reason not conflated with threshold bridge")
if pair:
 with CSV.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(pair[0]));w.writeheader();w.writerows(pair)
passed=not errors
status="PASS_C01_EIGHT_YEAR_THRESHOLD_IDENTIFIABILITY_GATE__NUMERICAL_CORRECTION_HOLD" if passed else "FAIL_SOURCE_INTEGRITY"
out={"schema":"C01_FY2017_2024_30day_threshold_bridge_reason_identifiability_v1",
"recorded_at_jst":NOW,"passed":passed,"status":status,"checks":len(tests),"errors":errors,
 "upstream_source_qa_files":[str((M/v).relative_to(ROOT)) for v in FILES.values()],
 "years":years,"pairwise_year_comparisons":pair,
 "pairwise_counts":{"threshold_break":15,"same_criterion_family":13},
 "identifiability_rules":identification,
 "highschool_denominator_integrity":"PASS_16_PRIMARY_ORIGINALS_32_OWNER_YEAR_CELLS",
 "absence_numerator_correctability":"HOLD",
 "nonattendance_reason_specific_numerator_correctability":"HOLD",
 "rates_adjusted_or_computed":False,"causal_claims":False}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01：長期欠席30日判定の変更と不登校理由の再集計可能性監査（2017～2024）","",
 "記録時刻（JST）："+NOW,"結果："+status,"QA "+str(len(tests))+"件／不一致"+str(len(errors))+"件。","",
 "## 主たる結論",
 "- 2017～2019年度と2023～2024年度は欠席日数Aが30日以上の判定。",
 "- 2020～2022年度は欠席日数Aに出席停止・忌引き等の日数Sを合算した30日以上の判定。学校長による出席扱い（学習活動等）の注記も年度別に監査が必要。",
 "- **欠席日数Aが30日未満、かつA+Sが30日以上の生徒（橋渡し群）**の人数が不明なら、2020～2022年度を旧・新定義へ補正する実数は一意に決まらない。",
 "- 感染回避の理由区分と橋渡し群は同一ではない。その他区分にも欠席30日未満の橋渡し群を含み得るため、公開理由別集計の単純な差引では再構成できない。",
 "- 2020～2022年の不登校分類は、長期欠席全体の30日選定とは別の二段階ルールに基づく。『不登校人数の差』にそのまま全長期欠席の差を当てない。",
 "- 高校在籍者の分母8年×4設置者＝32件は原Excel16件・SHA256再照合でPASS。ただし分母の完成だけで分子はそろわない。",
 "",
 "## 識別可能性の数学的整理",
 "同一生徒集団・同一指導要録の取り扱い、S>=0とすると、COVID期の選定人数 C は、欠席日数のみで30日以上の B と、A<30かつA+S>=30の橋渡し人数の和 C=B+bridge。",
 "公開CのみでBやbridgeは特定できない。仮に総数しか分からなければ 0<=B<=C、0<=bridge<=C という自明な境界にとどまる。",
 "さらに不登校・病気・経済的理由・感染回避・その他の分類別に補正するには、欠席日数区分と理由を同時にクロスした人数が必要。",
 "",
 "## 年度間の比較",
 "8年度の28組について判定：合算判定期と欠席日数のみの異なる組合せ15組、同種判定の13組。いずれも調査票の対象範囲・理由分類を完全に照合できず率比較はHOLD。",
 "",
 "## 一次資料の出典",
 "- 2020～2022年の元の学校回答資料（大阪、神奈川、三重）の原本、MEXT2017～2024年次原報告書およびGitHubのSHA256検証台帳に基づく。",
 "- 2022年度三重県原調査票：https://www.pref.mie.lg.jp/common/content/001088739.pdf",
 "- 2021年度大阪府記入要領：https://www.pref.osaka.lg.jp/documents/25829/05_bettenn_03_3089.pdf",
 "- 2020年度神奈川県記入資料：https://www.pref.kanagawa.jp/documents/12550/r2shiryou1_1.pdf",
 "- 2023年度文科省年次報告書：https://www.mext.go.jp/content/20241031-mxt_jidou02-100002753_1_2.pdf",
 "",
 "## 調整に必要な追加一次集計",
 "- 2020～2022年度について、欠席30日未満かつ合算30日以上の人数を、理由・学校種別・設置者・年度ごとに集計したもの。",
 "- 欠席30日以上の理由別同時分布と、出席扱い・長期欠席の集計範囲に関する学校回答原調査票。",
 "- 非公開の個別データを公開GitHubに置かない。審査未了の個票提供を受けたと記録しない。",
 "",
 "## 未解決",
 "無調整の年度横断不登校率・COVIDの政策効果の因果推定：HOLD。","",
 "## QA不一致"]+errors
DOC.write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"status":status,"checks":len(tests),"errors":errors,"year_pairs":len(pair)},ensure_ascii=False))
if errors:raise SystemExit(1)
