#!/usr/bin/env python3
"""C01 v15 five-school FY2021 national grade original consolidation.

Grades: four archived school originals + 2021 Hokkaido directory independent row.
Retain 2017-19 private structural zeros and all absence-definition analysis holds.
"""
import hashlib,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/c01"
def rd(n):return json.loads((META/n).read_text(encoding="utf-8"))
v14=rd("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v14_20261201.json")
four=rd("c01_fy2021_four_of_five_national_original_owner_grade_partial_sha_qa_20261201.json")
k=rd("c01_fy2021_kushiro_school_directory_grade_column_validation_20261202.json")
disc=rd("c01_fy2021_kushiro_hokkaido_school_directory_original_20261202.json")
component=rd("c01_fy2017_2021_national_private_stage_components_scope_arithmetic_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=[];errors=[]
def check(ok,name):
 checks.append({"name":name,"passed":bool(ok)})
 if not ok:errors.append(name)
def sha_ok(entry):
 p=ROOT/entry["archive_path"]
 return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==entry["sha256"]
check(v14["passed"] and not v14["errors"],"v14 passes and has zero errors")
check(v14["direct_independent_school_stage_source_cases"]==56,"v14 direct=56")
check(v14["additional_original_structural_zero_source_certified"]==6,"v14 structural=6")
check(v14["source_unresolved_count_excluding_structural_zero"]==2,"v14 unresolved=2")
check(four["passed_partial"] and len(four["sources"])==4,"four school original certificates")
check(k["candidate_school_direct_grade_pass"] and not k["errors"],"Kushiro grade coordinate source checks")
check(disc["source_sha256"]==k["original_sha256"],"Kushiro XLSX SHA source references agree")
for s in four["sources"]:
 check(sha_ok(s),"archived 2021 source sha "+s["region"])
 check(len(s["grade_1_to_9"])==9 and sum(s["grade_1_to_9"])==s["total"],"2021 9 grade numerical sum "+s["region"])
 check(s["source_scope"].startswith("PASS") or s["source_scope"].startswith("DIRECT"),"independent primary source classification "+s["region"])
 check(s["region"]!="Gifu" or s.get("visual_original_grade_transcription_passed") is True,"Gifu photographed original visual human-grade transcription is explicitly identified")
raw=ROOT/disc["source_archive_path"]
check(raw.is_file() and hashlib.sha256(raw.read_bytes()).hexdigest()==disc["source_sha256"],"Kushiro original school directory XLSX SHA")
wb=load_workbook(raw,read_only=True,data_only=True);ws=wb["児童数"]
coords=["H","I","J","K","L","M","N","O","P"]
grades=[ws[f"{c}49"].value for c in coords]
check(grades==k["grade_values"] and grades==[58,47,48,53,69,49,75,91,96],"Kushiro nine directly printed grade numbers")
check(["１学年","２学年","３学年","４学年","５学年","６学年","７学年","８学年","９学年"]==[str(ws[f"{c}3"].value) for c in coords],"Kushiro explicit nine grade labels in original row 3")
check("北海道教育大学附属釧路" in str(ws["C49"].value),"Kushiro attached national university institution identity")
check([ws[c].value for c in ("Q49","R49","S49")]==[303,283,586],"Kushiro national school male/female and nine-grade grand total")
check(sum(grades)==586,"Kushiro nine-grade sum equals school original enrollment")
check("公立義務教育学校" in str(ws["A1"].value),"Source sheet title is PUBLIC: conflicting label retained as provenance warning")
schools=[{"school":s["school"],"region":s["region"],"grade_1_to_9":s["grade_1_to_9"],"original_source_url":s["source"],"original_sha256":s["sha256"],"archive_path":s["archive_path"],"proof":s["source_scope"]} for s in four["sources"]]
schools.append({"school":"北海道教育大学附属釧路義務教育学校","region":"Hokkaido","grade_1_to_9":grades,"original_source_url":disc["original_url"],"original_sha256":disc["source_sha256"],"archive_path":disc["source_archive_path"],"proof":"DIRECT_2021_OFFICIAL_SCHOOL_DIRECTORY_NINE_GRADE_ROW49__NATIONAL_UNIVERSITY_SCHOOL_IDENTITY_INDEPENDENT","original_cells":[f"{c}49" for c in coords]})
check(len(schools)==5 and len(set(s["school"] for s in schools))==5,"exactly five unique national schools")
check(sum(s["grade_1_to_9"][i] for s in schools for i in range(9))==3894,"five-school all grade national MEXT owner total 3894")
stage={"elementary":sum(sum(s["grade_1_to_9"][:6]) for s in schools),"junior_high":sum(sum(s["grade_1_to_9"][6:]) for s in schools)}
check(stage=={"elementary":2283,"junior_high":1611},"five-school independently printed stage totals match MEXT prior component")
prior={}
for typ in ("elementary","junior_high"):
 c=next(z for z in component["cases"] if z["year"]==2021 and z["school_type"]==typ and z["owner"]=="national")
 prior[typ]=c
 check(c["compulsory_component_arithmetic_only"]==stage[typ],"full stage C01 component same as five school source "+typ)
 check(c["government_published_school_only_direct"]+stage[typ]+c["secondary_early_component_prior_original_reported"]==c["published_c01_stage_total"],"2021 national C01 standalone + compulsory + secondary source parts "+typ)
row_out=[]
for orig in v14["owner_rows"]:
 x=dict(orig)
 if x["year"]==2021 and x["school_ownership"]=="national" and x["school_type"] in stage:
  x["original_school_stage_component_verified"]=True
  x["source_status"]="DIRECT_ORIGINAL_FIVE_NATIONAL_SCHOOL_NINE_GRADE_STAGE_AND_SCHOOL_ONLY_PLUS_SECONDARY"
  x["school_compulsory_2021_national_grade_direct"]=stage[x["school_type"]]
  x["primary_2021_five_school_source_sha_qa"]="c01_fy2021_five_national_school_original_stage_coverage_v15_20261202.json"
  x["recorded_at_jst"]=now
 row_out.append(x)
direct=sum(x["original_school_stage_component_verified"] is True for x in row_out)
structural=sum(x["source_complete_via_original_structural_zero"] is True for x in row_out)
unresolved=len(row_out)-direct-structural
check((len(row_out),direct,structural,unresolved)==(64,58,6,0),"v15 58 direct + 6 structural + 0 unresolved")
check(all(x["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for x in row_out),"all C01 rates trends inference remain definition hold")
check(not any(x["original_school_stage_component_verified"] and x["source_complete_via_original_structural_zero"] for x in row_out),"direct and structural categories disjoint")
passed=not errors
out={**v14,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v15",
 "recorded_at_jst":now,"owner_rows":row_out,"direct_independent_school_stage_source_cases":direct,
 "independent_school_stage_source_holds":len(row_out)-direct,
 "additional_original_structural_zero_source_certified":structural,
 "source_complete_via_direct_or_original_structural_zero":direct+structural,
 "source_unresolved_count_excluding_structural_zero":unresolved,
 "verification_scope_v15":{"verified_2021_national_compulsory_stages":stage,
   "five_national_school_originals":schools,
   "source_2021_hokkaido_header_discrepancy":"Original XLSX title says PUBLIC compulsory schools but contains explicitly named Hokkaido University of Education affiliated Kushiro school. Owner provenance is from institutional identity plus national five-school MEXT cross-check, not from the XLSX sheet heading.",
   "four_school_gifu_native_pdf_text_extraction":False,
   "note":"Gifu original grade values are supported by prior documented visual page verification; automated native text extraction is a HOLD and not claimed.",
   "original_2021_hokkaido_school_ownership_external_reference":"https://www.hokkyodai.ac.jp/fuzoku_kus/intro/gaiyou.html",
   "analysis_gate":"HOLD_2020_2022_ABSENCE_DEFINITION_BREAK_NO_RATES_TRENDS_OR_CAUSAL"},
 "checks_total":len(checks),"errors":errors,"passed":passed,
 "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
status={"schema":"c01_fy2021_five_national_school_original_stage_coverage_v15_source_certificate",
 "recorded_at_jst":now,"schools":schools,"2021_compulsory_grade_stage_totals":stage,
 "mext_whole_national_9grade_total":3894,"c01_national_school_stage_components":{typ:{"school_only_direct":prior[typ]["government_published_school_only_direct"],"compulsory_direct_school_aggregate":stage[typ],"secondary_early_existing_source":prior[typ]["secondary_early_component_prior_original_reported"],"c01_published":prior[typ]["published_c01_stage_total"]} for typ in stage},
 "checks":checks,"errors":errors,"passed":passed,
 "ownership_warning":"2021 Hokkaido school list sheet is labeled public. Named university-attached school confirms identity; original sheet label is not independently owner-classified. Keep this warning explicit.",
 "gifu_native_pdf_extraction_not_verified":True,
 "c01_year_trend_rate_or_causal_allowed":False}
cert=META/"c01_fy2021_five_national_school_original_stage_coverage_v15_20261202.json"
gate=META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v15_20261202.json"
doc=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V15_20261202.md"
cert.write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
gate.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 v15: FY2021 national 5-school original grade evidence","",
"Recorded JST: "+now,
"Checks: "+str(len(checks))+"; errors: "+str(len(errors))+"; PASS: "+str(passed),"",
"Direct source cases: "+str(direct)+"/64; structural-zero cases: "+str(structural)+"/64; unresolved: "+str(unresolved)+"/64.",
"",
"| FY2021 national school | Original grade 1–6 | Original grade 7–9 | Total |",
"|---|---:|---:|---:|"]
for x in schools:
 lines.append(f'| {x["school"]} | {sum(x["grade_1_to_9"][:6])} | {sum(x["grade_1_to_9"][6:])} | {sum(x["grade_1_to_9"])} |')
lines+=["","Five-school national: grades 1–6 = "+str(stage["elementary"])+", grades 7–9 = "+str(stage["junior_high"])+", all = 3,894.",
"",
"Original source for Kushiro 2021: "+disc["original_url"],"Original SHA256: "+disc["source_sha256"],
"Source location: 児童数!H49:P49 (grade 1–9), original labels H3:P3, 2021/5/1 in A1, total S49=586.",
"**Source identity warning:** original sheet A1 says 公立義務教育学校, although it includes 北海道教育大学附属釧路 (national university-attached). Owner is established from the institution and five-school national MEXT reconciliation, **not** from the inaccurate/broad sheet title.",
"University school identity: https://www.hokkyodai.ac.jp/fuzoku_kus/intro/gaiyou.html",
"Other four school original URLs:"]
for x in schools[:-1]:lines.append("- "+x["school"]+": "+x["original_source_url"]+" (SHA256 "+x["original_sha256"]+")")
lines+=["","2021 C01 national elementary = 36,171 school-only + 2,283 compulsory = 38,454.",
"2021 C01 national junior high = 27,267 school-only + 1,611 compulsory + 1,437 secondary early = 30,315.",
"**Gifu PDF limitation:** transcribed original page image grades were verified in an earlier audit; its PDF font prevents native numeric extraction. This remains a separately disclosed source-processing hold, not a missing school.",
"**2017–19 private six cases:** 0 is certified structural-zero from original school count, never a directly printed pupil grade zero.",
"**All rates, cross-year trends, and causal analysis remain HOLD** because of absence threshold / definition breaks.",
"",
"Audit errors: "+json.dumps(errors,ensure_ascii=False)]
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":now,"passed":passed,"checks":len(checks),"errors":errors,"direct":direct,"structural":structural,"unresolved":unresolved,"national_2021":stage},ensure_ascii=False))
if not passed:raise SystemExit(1)
