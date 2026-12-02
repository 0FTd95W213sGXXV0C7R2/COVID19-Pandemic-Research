#!/usr/bin/env python3
"""C01 FY2017-2024: re-verify 16 archived original government XLSX,
and 32 school owner-year denominator reconciliations. No rate inference."""
import csv,hashlib,json,re
from io import BytesIO
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import openpyxl
R=Path(__file__).resolve().parents[1]; M=R/"data/metadata/c01"
J=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OUT=M/"c01_fy2017_2024_highschool_eight_year_original_denominator_integrated_qa_20261202.json"
CSV=M/"c01_fy2017_2024_highschool_eight_year_original_denominator_integrated_20261202.csv"
DOC=R/"docs/C01_FY2017_2024_HIGH_SCHOOL_EIGHT_YEAR_DENOMINATOR_SOURCE_CROSSCHECK_20261202.md"
REG=["c01_fy2017_2019_highschool_135_185_original_denominator_20261202.json",
 "c01_fy2020_2021_highschool_135_185_original_denominator_20261202.json",
 "c01_fy2023_2024_highschool_135_185_original_denominator_20261202.json"]
ALL=["all","national","public","private"]
checks=[];errors=[];records=[];values={}
def qa(ok,name):
 checks.append({"name":name,"passed":bool(ok)})
 if not ok:errors.append(name)
def numeric(v,source):
 if isinstance(v,bool) or not isinstance(v,(int,float)) or int(v)!=v or v<0:
  raise ValueError(f"Invalid original census number {source}: {v!r}")
 return int(v)
def open_source(year,table,path,sha,source_url,identifier):
 f=R/path
 qa(f.is_file(),f"{year} table{table} original archive exists")
 if not f.is_file():return None
 data=f.read_bytes()
 qa(hashlib.sha256(data).hexdigest()==sha,f"{year} table{table} official source SHA256 matches register")
 if hashlib.sha256(data).hexdigest()!=sha:return None
 wb=openpyxl.load_workbook(BytesIO(data),read_only=True,data_only=True)
 qa(any(x.startswith(str(table)+"(") for x in wb.sheetnames),f"{year} table{table} numbered original worksheet")
 records.append({"fiscal_year":year,"table_number":table,"stat_inf_id":identifier,
  "official_original_url":source_url,"archive_path":path,"sha256":sha,
  "original_bytes_reverified":len(data),"original_sheet_names":wb.sheetnames[:9]})
 return wb
pub={}
with (M/"c01_fy2017_2024_high_school_enrollment_denominator_source_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
 for d in csv.DictReader(f):
  if d["school_type"]=="high_school" and 2017<=int(d["fiscal_year"])<=2024:
   key=(int(d["fiscal_year"]),d["school_ownership"])
   qa(key not in pub,"unique original published C01 "+str(key))
   pub[key]=int(d["enrolled_published_headcount"])
qa(len(pub)==32,"all 8x4 C01 original published enrollment denominator values present")
for reg in REG:
 q=json.loads((M/reg).read_text(encoding="utf-8"))
 qa(q["passed"] and not q["errors"],reg+" previous independent source QA passed")
 owner_cells={(x["fiscal_year"],x["owner"]):x for x in q["reconciliations"]}
 for file in q["originals"]:
  year=file["year"];table=file["table"]
  wb=open_source(year,table,file["original_path"],file["original_sha256"],file["official_url"],file["statInfId"])
  if wb is None:continue
  for owner in ALL:
   item=file["source_cells"][owner]
   original=item["source_main_cell"] if table==135 else item["source_later_cell"]
   sheet,cell=original.rsplit("!",1)
   qa(sheet in wb.sheetnames,f"{year} table{table} {owner} indexed original worksheet exists")
   val=numeric(wb[sheet][cell].value,original)
   expected=item["main"] if table==135 else item["later"]
   qa(val==expected,f"{year} table{table} {owner} original source cell reverified")
   values[year,table,owner]=(val,original,file["original_sha256"],file["statInfId"])
  wb.close()
 for row in q["reconciliations"]:
  qa(row["matched"],f'{row["fiscal_year"]} {row["owner"]} earlier independent C01 source arithmetic preserved')
# Read 2022's two original XLSX files directly: these were retained under a separate audit.
reg2022=json.loads((M/"c01_fy2022_school_basic_stage_original_xlsx_sha_registry_20261201.json").read_text(encoding="utf-8"))
source2022={int(x["table_number"]):x for x in reg2022["entries"]}
qa(135 in source2022 and 185 in source2022,"2022 table135 and 185 original archived registry exists")
for table in (135,185):
 item=source2022[table]
 wb=open_source(2022,table,item["archive_path"],item["sha256"],item["download_url"],item["statInfId"])
 if wb is None:continue
 sheet=str(table)+("(8-1)" if table==135 else "(4-1)")
 qa(sheet in wb.sheetnames,f"FY2022 table{table} original school stage sheet")
 header=re.sub(r"\s","",str(wb[sheet]["A1"].value or ""))
 qa(header.startswith(str(table)),f"FY2022 table{table} original source title")
 for owner,row in zip(ALL,range(7,11)):
  cell=("F" if table==135 else "C")+str(row)
  val=numeric(wb[sheet][cell].value,f"{sheet}!{cell}")
  values[2022,table,owner]=(val,f"{sheet}!{cell}",item["sha256"],item["statInfId"])
 wb.close()
qa(len(records)==16,"all 16 original government XLSX reverified")
qa(len(set((x["fiscal_year"],x["table_number"]) for x in records))==16,"all 16 original source identities unique")
qa(len(set(x["sha256"] for x in records))==16,"all 16 archived originals have distinct SHA256")
rows=[]
for year in range(2017,2025):
 for owner in ALL:
  x=values.get((year,135,owner));y=values.get((year,185,owner))
  if x is None or y is None:
   errors.append(f"missing original component {year}/{owner}")
   continue
  n=x[0]+y[0];p=pub[year,owner]
  qa(n==p,f"{year} {owner} two primary source original components equal C01 published")
  rows.append({"fiscal_year":year,"school_ownership":owner,
   "table135_main_course":x[0],"table185_secondary_later":y[0],
   "original_component_sum":n,"C01_original_published_enrolled":p,
   "match":n==p,"table135_original_cell":x[1],"table185_original_cell":y[1],
   "table135_SHA256":x[2],"table185_SHA256":y[2],
   "table135_stat_inf_id":x[3],"table185_stat_inf_id":y[3],
   "rates_and_causal":"HOLD"})
qa(len(rows)==32 and all(v["match"] for v in rows),"all 8 years x 4 ownership original census reconciliation matches")
for year in range(2017,2025):
 subset={v["school_ownership"]:v for v in rows if v["fiscal_year"]==year}
 if len(subset)!=4:continue
 for key in ("table135_main_course","table185_secondary_later","original_component_sum"):
  qa(subset["all"][key]==sum(subset[q][key] for q in ("national","public","private")),f"{year} owner subtotals equal all for {key}")
if rows:
 with CSV.open("w",newline="",encoding="utf-8-sig") as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
status="PASS_16_ORIGINALS_32_OWNER_YEAR_DENOMINATORS__LONG_ABSENCE_RATES_HOLD" if not errors else "FAIL_PRIMARY_SOURCE_AUDIT"
result={"schema":"c01_highschool_2017_2024_eight_year_original_denominator_complete",
 "recorded_at_jst":J,"passed":not errors,"status":status,"checks":len(checks),
 "errors":errors,"original_count":len(records),"owner_year_count":len(rows),
 "originals":records,"reconciliations":rows,
 "input_registries":REG+["c01_fy2022_school_basic_stage_original_xlsx_sha_registry_20261201.json"],
 "denominator_population":"highschool main course table135 plus secondary upper course table185",
 "census_reference_date":"May 1 of each fiscal year",
 "FY2020_2022_30day_case_definition_discontinuity":"UNRESOLVED",
 "FY2023_2024_original_school_response_forms":"NOT_VERIFIED",
 "rates_computed":False,"causal_results_computed":False,"cross_year_rates":"HOLD"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C01：2017～2024年度高校在籍分母8年・原Excel16件の統合監査","",
 "記録日時（JST）："+J,"判定："+status,"検証項目："+str(len(checks))+"件、エラー："+str(len(errors))+"件。","",
 "## 照合結果",
 "高校本科（学校基本調査表135）と中等教育学校後期課程（表185）を独立原Excelから再読出し、全国・国立・公立・私立を年度別に照合。",
 "| 年度 | 高校本科 | 中等後期 | 合計 | 不登校調査公表在籍者数 | 一致 |",
 "|---:|---:|---:|---:|---:|---|"]
for q in rows:
 if q["school_ownership"]=="all":
  report.append("| "+str(q["fiscal_year"])+" | "+str(q["table135_main_course"])+" | "+str(q["table185_secondary_later"])+" | "+str(q["original_component_sum"])+" | "+str(q["C01_original_published_enrolled"])+" | "+str(q["match"])+" |")
report+=["","## 保存済み原Excelとハッシュ"]
for f in records:report.append("- "+str(f["fiscal_year"])+" 表"+str(f["table_number"])+": "+f["official_original_url"]+" / SHA256 "+f["sha256"]+" / "+f["archive_path"])
report+=["","## 採用上の制限",
 "分母の原セル算術一致（8年度×4設置者）は確認済み。ただし、2020～2022年度のCOVID関連の長期欠席30日判定は他年度と同一ではない。",
 "この監査をもって不登校率の年度横断比較や政策効果の因果推定が可能と判断しない。未調整率・因果推定はHOLD。",
 "2023・2024年度の学校回答原調査票は未取得。","",
 "## QAエラー"]+errors
DOC.write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"JST":J,"status":status,"checks":len(checks),"errors":errors,"originals":len(records),"owner_years":len(rows)},ensure_ascii=False))
if errors:raise SystemExit(1)
