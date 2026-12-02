#!/usr/bin/env python3
"""Independently audit FY2017/FY2018/FY2019 government e-Stat high school census cells.
Two original XLSX per year (table135 and table185) archived unmodified.
Never calculate absenteeism rates or treat enrolment alignment as a cross-year
absence-definition comparability decision.
"""
import csv,hashlib,json,re,time,zipfile
from io import BytesIO
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests,openpyxl
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
M=R/"data/metadata/c01";RAW=R/"data/raw/education/c01/school_basic_2017_2019"
RAW.mkdir(parents=True,exist_ok=True)
J=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
JSON=M/"c01_fy2017_2019_highschool_135_185_original_denominator_20261202.json"
CSV=M/"c01_fy2017_2019_highschool_135_185_original_denominator_20261202.csv"
DOC=R/"docs/C01_FY2017_2019_HIGH_SCHOOL_DENOMINATOR_ORIGINAL_135_185_20261202.md"
IDENTITIES=[(2017,135,"000031656765","学年別生徒数"),(2017,185,"000031656815","後期課程の学年別生徒数"),(2018,135,"000031776450","学年別生徒数"),(2018,185,"000031776500","後期課程の学年別生徒数"),(2019,135,"000031893810","学年別生徒数"),(2019,185,"000031893860","後期課程の学年別生徒数")]
# These are six individually linked official file IDs, verified against e-Stat
# FY2017-19 dated listings. Never infer IDs from numeric adjacency.

OWN={"all":7,"national":8,"public":9,"private":10}
tests=[];errors=[];originals=[];owner_values={}
def check(ok,msg):
 tests.append({"check":msg,"passed":bool(ok)})
 if not ok:errors.append(msg)
def num(sh,cell,year,table):
 value=sh[cell].value
 if isinstance(value,bool) or not isinstance(value,(int,float)) or int(value)!=value or value<0:
  raise ValueError(f"{year}/{table}/{sh.title}/{cell}: noninteger source {value!r}")
 return int(value)
published={}
with (M/"c01_fy2017_2024_high_school_enrollment_denominator_source_cells_20261201.csv").open(encoding="utf-8",newline="") as fh:
 for d in csv.DictReader(fh):
  if d["fiscal_year"] in ("2017","2018","2019"):published[int(d["fiscal_year"]),d["school_ownership"]]=int(d["enrolled_published_headcount"])
check(len(published)==12,"original published high-school denominator 3 years x 4 owners exists")
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 C01 primary-source-audit"})
for year,table,ident,title in IDENTITIES:
 if ident is None:
  try:ident=discover(year,table,title)
  except Exception as ex:
   errors.append(f"{year}/{table} discovery original ID failed: {ex}");continue
 url="https://www.e-stat.go.jp/stat-search/file-download?statInfId="+ident+"&fileKind=0"
 data=None;failure=None
 for attempt in range(2):
  try:
   resp=s.get(url,timeout=27);resp.raise_for_status()
   if not resp.content.startswith(b"PK") or not 10000<len(resp.content)<6000000:
    raise ValueError("invalid original OOXML bytes")
   data=resp.content;break
  except Exception as exc:
   failure=str(exc)
   if attempt==0:time.sleep(1)
 if data is None:
  errors.append(f"{year}/{table}: failed to obtain official source: {failure}");continue
 try:
  with zipfile.ZipFile(BytesIO(data)) as z:
   check(z.testzip() is None,f"{year}/{table} original ZIP checksum valid")
  wb=openpyxl.load_workbook(BytesIO(data),read_only=True,data_only=True)
  name=next((n for n in wb.sheetnames if n.startswith(str(table)+"(")),None)
  check(name is not None,f"{year}/{table} original worksheet found")
  if name is None:raise ValueError("unexpected original worksheet names "+str(wb.sheetnames[:8]))
  ws=wb[name]
  canon=lambda t:re.sub(r"\s|　","",t)
  header=("".join(str(ws.cell(row=2,column=k).value or "") for k in range(1,26)) if year<=2019 else str(ws["A1"].value or ""))
  check(canon(header).startswith(str(table)) and canon(title) in canon(header),f"{year}/{table} official source original header and number verified")
  if not (canon(header).startswith(str(table)) and canon(title) in canon(header)):
   raise ValueError(f"{year}/{table} original title mismatch: {header[:100]}")
  cols=({"main":"I","all":"F","later":"I"} if year<=2019 else {"main":"F","all":"C","later":"C"})
  places=({"all":10,"national":12,"public":13,"private":14} if year<=2019 else OWN)
  def v(col,row):return num(ws,col+str(row),year,table)
  cells={}
  for owner,row in places.items():
   if table==135:
    cells[owner]={"main":v(cols["main"],row),"all_courses":v(cols["all"],row),"source_main_cell":name+"!"+cols["main"]+str(row)}
    check(cells[owner]["main"]<=cells[owner]["all_courses"],f"{year}/135/{owner} main subset of all courses")
   else:
    cells[owner]={"later":v(cols["later"],row),"source_later_cell":name+"!"+cols["later"]+str(row)}
  for key in (("main","all_courses") if table==135 else ("later",)):
   check(cells["all"][key]==sum(cells[o][key] for o in ("national","public","private")),f"{year}/{table} {key} owner subtotals")
  source=RAW/f"{year}_school_basic_table_{table}_statInfId_{ident}_original.xlsx"
  source.write_bytes(data)
  sha=hashlib.sha256(data).hexdigest()
  check(hashlib.sha256(source.read_bytes()).hexdigest()==sha,f"{year}/{table} SHA256 archive readback")
  owner_values[year,table]=cells
  originals.append({"year":year,"table":table,"statInfId":ident,"official_url":url,"original_sha256":sha,
    "original_path":str(source.relative_to(R)),"original_bytes":len(data),"original_A1":header,
    "verified_sheet":name,"source_cells":cells})
  wb.close()
 except Exception as exc:
  errors.append(f"{year}/{table} original cell audit exception {type(exc).__name__}: {exc}")
check(len(originals)==6,"six independently identified original government XLSX archived")
check(len({x["original_sha256"] for x in originals})==6,"six unique original byte hashes")
rows=[]
for year in (2017,2018,2019):
 if (year,135) not in owner_values or (year,185) not in owner_values:continue
 for owner in ("all","national","public","private"):
  high=owner_values[year,135][owner];secondary=owner_values[year,185][owner]
  result=high["main"]+secondary["later"]
  expected=published.get((year,owner))
  ok=expected==result
  check(ok,f"{year}/{owner}: high-school main plus secondary upper equals C01 enrolled")
  rows.append({"fiscal_year":year,"owner":owner,"main_course_135":high["main"],"secondary_later_185":secondary["later"],
   "source_sum":result,"C01_published_enrolled":expected,"matched":ok,"cell_135":high["source_main_cell"],
   "cell_185":secondary["source_later_cell"],"rates":"HOLD"})
check(len(rows)==12,"all twelve within-year owners reconciled")
check(len(rows)==12 and all(d["matched"] for d in rows),"all twelve year-owner original-source cell sums equal published C01")
if rows:
 with CSV.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
status="PASS_ORIGINAL_HIGH_SCHOOL_DENOMINATORS_2017_2019_12_12__CROSS_YEAR_HOLD" if not errors else "FAIL_ORIGINAL_SOURCE_QA"
obj={"schema":"C01_highschool_2017_2019_main_plus_secondary_upper_origins_v1",
 "recorded_at_jst":J,"status":status,"passed":not errors,"checks":len(tests),"errors":errors,
 "originals":originals,"reconciliations":rows,
 "reference_original_published_denominators":"data/metadata/c01/c01_fy2017_2024_high_school_enrollment_denominator_source_cells_20261201.csv",
 "source_discovery":"Official e-Stat dated original Excel listing and individual file link IDs 2017-2019",
 "census_reference_date":"May 1 within-year (e-Stat basic census)",
 "2017_2019_school_questionnaires":"NOT_OBTAINED",
 "rates_and_causal":"HOLD",
 "FY2020_2022_cross_year_30_day_threshold_discontinuity":"NOT_RESOLVED"}
JSON.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01：2017～2019年度高校在籍分母・学校基本調査原Excel直接照合",
"","監査日時（JST）："+J,"QA："+status+" / "+str(len(tests))+"件、不一致"+str(len(errors))+"件。",
"","## 原表の対応",
"表135の本科（I列）と中等教育学校後期課程の表185（I列）を原表同士で加算。不登校調査の原報告書在籍者欄と照合。高等学校全課程C列を本科と誤認しない。",
"","## 原資料とSHA256"]
for f in originals:md.append("- "+str(f["year"])+" 表"+str(f["table"])+" "+f["official_url"]+" SHA256 "+f["original_sha256"]+" "+f["original_path"])
md+=["","## 年度・設置者別照合","| 年度 | 設置者 | 高校本科 | 中等後期 | 合計 | 公表在籍数 | 一致 |",
"|---:|---|---:|---:|---:|---:|---|"]
for q in rows:md.append("| "+str(q["fiscal_year"])+" | "+q["owner"]+" | "+str(q["main_course_135"])+" | "+str(q["secondary_later_185"])+" | "+str(q["source_sum"])+" | "+str(q["C01_published_enrolled"])+" | "+str(q["matched"])+" |")
md+=["","## 採用制約","今回の成果は2017～2019年度の分母に関する独立原Excel同士の算術一致のみ。2020～2022年度の不登校・長期欠席30日判定断絶は解消しない。横断率・因果分析はHOLD。"]
md+=["","## 検証エラー"]+errors
DOC.write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":J,"status":status,"originals":len(originals),"checks":len(tests),"errors":errors,"owner_rows":len(rows)},ensure_ascii=False))
if errors:raise SystemExit(1)
