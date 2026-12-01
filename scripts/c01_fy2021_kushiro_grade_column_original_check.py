#!/usr/bin/env python3
"""Confirm exact FY2021 school-specific grade counts from archived Hokkaido school directory.
Only promote stage coverage if headers, school row, ownership and independent sums agree.
"""
import hashlib, json, re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2021/2021_hokkaido_school_directory_compulsory_original.xlsx"
PREF=META/"c01_fy2021_kushiro_hokkaido_school_directory_original_20261202.json"
V14=META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v14_20261201.json"
OUT=META/"c01_fy2021_kushiro_school_directory_grade_column_validation_20261202.json"
DOC=ROOT/"docs/C01_FY2021_KUSHIRO_SCHOOL_DIRECTORY_GRADE_COLUMN_VALIDATION_20261202.md"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
base=json.loads(PREF.read_text(encoding="utf-8"))
v14=json.loads(V14.read_text(encoding="utf-8"))
checks=[]; errors=[]; warnings=[]
def check(ok,label):
 checks.append({"check":label,"pass":bool(ok)})
 if not ok:errors.append(label)
check(RAW.exists(),"archived XLSX exists")
if RAW.exists():check(hashlib.sha256(RAW.read_bytes()).hexdigest()==base["source_sha256"],"archived XLSX SHA256 equal to discovery record")
wb=load_workbook(RAW,read_only=True,data_only=True)
ws=wb["児童数"]
def val(c):return ws[c].value
headers={f"{chr(65+i)}":str(val(f"{chr(65+i)}{r}") or "") for i in range(0,26) for r in (1,2,3,4,5,6,7)}
# Restrict stage-grade parsing to primary-source row 49 columns and exact explicit 9 grade values.
school=str(val("C49") or "")
check("北海道教育大学附属釧路" in school,"school identity C49")
check(str(val("S49"))=="586","school full total S49=586")
grade_coords=["H49","I49","J49","K49","L49","M49","N49","O49","P49"]
grade=[val(c) for c in grade_coords]
check(all(isinstance(v,int) and v>=0 for v in grade),"nine candidate grade cells integer")
check(sum(grade)==586,"nine candidate grade sum=586")
check(int(val("Q49"))+int(val("R49"))==586,"female/male total check Q49+R49=586")
# Check grade headers using native workbook header rows. Coordinate F49 (完) and G49 are non-grade.
header_rows=[]
for row in ws.iter_rows(min_row=1,max_row=12,min_col=1,max_col=20):
 header_rows.append({"row":row[0].row,"cells":{c.coordinate:str(c.value) for c in row if c.value is not None}})
# Owner must be independently established (only one national school in Hokkaido in 2021 and C49 name).
# Existing MEXT national 5 school and 4 school sources must agree with whole 586.
check(len(v14["owner_rows"])==64 and v14["source_complete_via_direct_or_original_structural_zero"]==62,"v14 baseline intact")
pre=[r for r in v14["owner_rows"] if r["year"]==2021 and r["school_ownership"]=="national"]
check(len(pre)==2 and all(not r["original_school_stage_component_verified"] for r in pre),"two remaining cases are original national 2021 holds")
g1_6=sum(grade[:6]);g7_9=sum(grade[6:])
# School grade header correspondence requires exact visible textual cell labels from primary source.
labels=" ".join(str(c["cells"]) for c in header_rows)
header_ok=all(any(str(k) in str(x) for x in [" ".join(str(z) for z in row["cells"].values()) for row in header_rows]) for k in ("１","２","３","４","５","６","７","８","９"))
# Numeric reconciliation is evidence but not sufficient to promote if header ownership can't be independently confirmed.
check(header_ok,"source header grades 1 through 9 are present")
direct=all(x["pass"] for x in checks)
result={"schema":"c01_fy2021_kushiro_grade_column_source_v1","recorded_at_jst":now,"source_url":base["original_url"],"original_sha256":base["source_sha256"],"sheet":"児童数","row":49,
 "school_cell":"C49","full_total_cell":"S49","grade_coordinates":grade_coords,"grade_values":grade,
 "candidate_stage_1_6":g1_6,"candidate_stage_7_9":g7_9,"source_headers":header_rows,"checks":checks,"errors":errors,
 "candidate_school_direct_grade_pass":direct,"C01_v14_unchanged":True,
 "note":"Grade-cell evidence is independently sourced from Hokkaido school directory; before promoting national totals, recheck five-school national aggregation and original grade header meaning."}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01: FY2021 Kushiro school directory nine-grade candidate confirmation","",
"Recorded JST: "+now,"Original XLSX: "+base["original_url"],"SHA256: "+base["source_sha256"],
"School: "+school,"Nine-grade candidate values: "+str(grade),"Candidate grades 1-6: "+str(g1_6),
"Candidate grades 7-9: "+str(g7_9),"All nine total: "+str(sum(grade)),
"Checks: "+str(len(checks))+"; errors: "+str(errors),"Original header cells:",""]
for x in header_rows:lines.append("- "+str(x["row"])+": "+str(x["cells"]))
lines+=["","Do not promote C01 coverage gate until explicit five-school aggregation audit confirms owner and stage source definitions."]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":now,"pass":direct,"candidate_stages":[g1_6,g7_9],"checks":len(checks),"errors":errors},ensure_ascii=False))
if not direct:raise SystemExit(1)
