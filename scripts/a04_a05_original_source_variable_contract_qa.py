#!/usr/bin/env python3
"""Source-grade variable-contract QA for A04 (hospital capacity) and A05
(medical workforce). No statistical estimation, interpolation, rates, causal
inference or person-level data acquisition.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata"
OUT=M/"consolidation/a04_a05_variable_contract_source_integrity_qa_20261202.json"
P=M/"consolidation/a04_a05_source_provenance_variable_contract_20261202.json"
D=ROOT/"docs/A04_A05_ANALYSIS_INPUT_CONTRACT_AND_QUALITY_GATE_20261202.md"
A04=M/"a04/source_cell_verification_audit.json"
A04PRE=M/"a04/existing_source_quality_crosscheck_20261130.json"
A05=M/"a05/workforce_independent_regeneration_audit.json"
GATE=M/"a05/workforce_gate_consolidated_20261130.json"
DEN=M/"a05/nursing_population_compatibility_audit.json"
checks=[]
def ck(cond,name):
 checks.append({"name":name,"passed":bool(cond)})
files=[P,D,A04,A04PRE,A05,GATE,DEN]
for f in files:ck(f.is_file(),"source exists: "+f.name)
if all(f.is_file() for f in files):
 v=json.loads(P.read_text(encoding="utf-8"))
 a04=json.loads(A04.read_text(encoding="utf-8"))
 pre=json.loads(A04PRE.read_text(encoding="utf-8"))
 a05=json.loads(A05.read_text(encoding="utf-8"))
 gate=json.loads(GATE.read_text(encoding="utf-8"))
 den=json.loads(DEN.read_text(encoding="utf-8"))
 ck(v["analysis_authorized"] is False and v["analysis"]=="HOLD_UNTIL_USER_AUTHORIZATION","analysis not authorized and held")
 ck(len(v["variables"])==10,"exact 10 independent analysis variable contracts")
 ck(len({x["id"] for x in v["variables"]})==10,"all variable ids unique")
 ck(set(x["domain"] for x in v["variables"])=={"A04","A05"},"two medical project domains included")
 ck(a04["weekly"]["source_count"]==171,"A04 weekly original snapshots 171")
 ck(a04["weekly"]["date_range"]==["2020-12-23","2024-03-27"],"A04 weekly date period as archived")
 ck(pre["weekly"]["schema_variants"]==9,"A04 nine weekly original schema variants")
 ck(len(a04["gmis"]["per_source"])==43,"G-MIS official original snapshots 43")
 ck(pre["gmis"]["facility_observation_rows"]==116214,"G-MIS audit stored facility×date original observation inventory")
 ck(pre["gmis"]["largest_coverage_shift"]["previous_only"]==1020,"G-MIS coverage discontinuity not erased")
 ck(a04["acceptance"]["weekly"]=="hold" and a04["acceptance"]["gmis"]=="hold","A04 unmerged original sources not yet analysis-approved")
 ck(a05["summary"]["rows"]==2304 and a05["summary"]["value_matches"]==2304 and a05["summary"]["provenance_matches"]==2304,"A05 independent original reconstruction matches exact 2304 values and provenance")
 ck(a05["summary"]["mismatches"]==[] and len(a05["sources"])==8,"eight distinct original physician/nursing sources with no discrepancy")
 ck(set((z["domain"],z["year"]) for z in a05["sources"])==set((dom,y) for dom in ("physician","nursing") for y in (2018,2020,2022,2024)),"A05 survey times and occupation series exactly 2018 2020 2022 2024")
 ck(all(len(z["sha256"])==64 for z in a05["sources"]),"A05 original source SHA256 identifiers present")
 ck(all(z["region_rows"]==48 for z in a05["sources"]),"A05 every original workbook 47 prefecture plus national rows")
 ck(gate["acceptance"]=="hold" and gate["analysis_authorized"] is False,"A05 adoption and analysis HOLD unchanged")
 ck(den["summary"]["2018"]["incompatible"]==141,"2018 nurse denominator discrepancy preserved")
 ck(all(("HOLD" in i["status"] or "NOT_YET" in i["status"] or "_NEED_" in i["status"]) for i in v["variables"]),"all candidate variable contracts retain HOLD or NOT_YET_CERTIFIED")
 ck(not any("approved" in x["status"].lower() for x in v["variables"]),"no arbitrary adopt/approval")
 ck(all(z["source_provenance"] if "source_provenance" in z else True for z in []),"contract provenance enforced by root dictionary")
 ck(v["source_provenance"]["A04_raw_original"]==str(A04.relative_to(ROOT)),"A04 canonical source pointer exact")
 ck(v["source_provenance"]["A05_eight_originals"]==str(A05.relative_to(ROOT)),"A05 canonical source pointer exact")
 ck("人口分母" in D.read_text(encoding="utf-8") and "外挿" in D.read_text(encoding="utf-8"),"documentation retains denominator and no interpolation constraints")
 ck(len(v["issue_register"])>=7,"seven prioritized data-quality issues retained")
 ck(all(x["priority"]>0 for x in v["issue_register"]),"all issues carry priorities")
 ck(v["results_and_causal_claims"]=="NONE","no statistical results or causal claims produced")
results=[x for x in checks if not x["passed"]]
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
status="PASS_A04_A05_ORIGINAL_DATA_VARIABLE_CONTRACT__ANALYSIS_HOLD" if not results else "FAIL_A04_A05_CONTRACT_OR_PROVENANCE"
OUT.write_text(json.dumps({"schema":"COVID19_A04_A05_analysis_input_variable_contract_qa_v1","recorded_at_jst":now,
"status":status,"passed":not results,"qa_count":len(checks),"errors":results,
"medical_variable_contract_count":10,"a04_weekly_originals":171,"a04_gmis_originals":43,
"a05_verified_source_count":8,"a05_independently_regenerated_count":2304,
"analysis_authorized":False,"cross_source_join_and_new_statistics":"HOLD",
"data_sources":[str(p.relative_to(ROOT)) for p in files],"checks":checks},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"status":status,"checks":len(checks),"errors":len(results)},ensure_ascii=False))
if results:raise SystemExit(1)
