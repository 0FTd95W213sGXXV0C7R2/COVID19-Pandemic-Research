#!/usr/bin/env python3
"""R474: source-first 96-month Saitama MLS regional employment table acquisition.

Preserve original monthly publisher HTML and the two source XLSX employment
tables (>=5 and >=30 workers), extracting source-cell coordinates and raw
values without inferring censored 'x' or mixing national MLS/LFS data.
The official monthly link list is R472, which is the sole locator.
"""
from __future__ import annotations
import hashlib,json,re,time,urllib.request
from concurrent.futures import ThreadPoolExecutor,as_completed
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[2]
INDEX=ROOT/"data/audits/R472_C02_15_SAITAMA_PREFECTURAL_2017_2024_96_MONTH_OFFICIAL_INDEX.json"
OUT=ROOT/"data/audits/R474_C02_15_SAITAMA_96MONTH_2SIZE_SOURCE_CELL_ARCHIVE.json"
ORIG=ROOT/"data/raw/research/r474_c02_15_saitama_96month_source"
CAND=ROOT/"data/provisional/R474_C02_15_SAITAMA_96MONTH_INDUSTRY_SIZE_WORKER_ORIGINAL_CELLS.jsonl"
HEADER="推計常用労働者数"
UA="Mozilla/5.0 (COVID19-research-source-first-prefecture-original/1.0)"
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def sha(b):return hashlib.sha256(b).hexdigest()
def get(url):
 err=None
 for attempt in range(3):
  try:
   req=urllib.request.Request(url,headers={"User-Agent":UA})
   with urllib.request.urlopen(req,timeout=30) as resp:
    if resp.status!=200:raise ValueError("http_"+str(resp.status))
    return resp.read(),resp.geturl()
  except Exception as exc:
   err=exc
   if attempt<2:time.sleep(attempt+1)
 raise RuntimeError(f"{type(err).__name__}: {err}")
def parse_sheet(blob,year,month,size):
 from io import BytesIO
 if blob.startswith(b"PK\x03\x04"):
  wb=load_workbook(BytesIO(blob),read_only=True,data_only=True)
  try:
   ws=wb.worksheets[0]
   values=[[ws.cell(r,c).value for c in range(1,min(ws.max_column,45)+1)] for r in range(1,min(ws.max_row,95)+1)]
   sheet_name=ws.title
  finally:wb.close()
 elif blob.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
  import xlrd
  wb=xlrd.open_workbook(file_contents=blob)
  ws=wb.sheet_by_index(0)
  values=[[ws.cell_value(r,c) for c in range(min(ws.ncols,45))] for r in range(min(ws.nrows,95))]
  sheet_name=ws.name
 else:
  raise ValueError("Unknown XLS/XLSX binary signature")
 def val(r,c):
  if r<1 or c<1 or r>len(values) or c>len(values[r-1]):return None
  return values[r-1][c-1]
 col_candidates=[]
 for r in range(4,min(11,len(values)+1)):
  for c in range(2,46):
   if HEADER in str(val(r,c) or ""):col_candidates.append((r,c))
 if not col_candidates:raise ValueError("Missing source workers heading in old workbook")
 first=col_candidates[0];col=first[1]
 vals=[]
 for r in range(max(9,first[0]+2),len(values)+1):
  industry=val(r,1)
  if industry is None or not str(industry).strip():continue
  raw=val(r,col)
  if raw is None or raw=="":state="BLANK"
  elif isinstance(raw,(int,float)):state="NUMERIC"
  else:state="ORIGINAL_MARKER" if not re.fullmatch(r"[0-9,]+",str(raw).strip()) else "NUMERIC_TEXT"
  vals.append({"year":year,"month":month,"prefecture":"Saitama","size_ge":size,
   "original_industry":str(industry).strip(),"source_sheet":sheet_name,
   "industry_cell":f"A{r}","employment_cell":f"{chr(64+col) if col<=26 else 'AA'}{r}",
   "original_value":raw,"original_value_state":state})
 if not vals:raise ValueError("No original industry-value cells")
 return {"sheet":sheet_name,"employment_column":col,
  "employment_header_coordinate":f"{chr(64+col) if col<=26 else 'AA'}{first[0]}",
  "row_count":len(vals),"values":vals}

def one(item):
 y,m=item["year"],item["month"]
 base=f"{y}{m:02d}"
 htmlpath=ORIG/(base+"_monthly.html")
 if htmlpath.exists():page=htmlpath.read_bytes();resolved=item["url"];method="REUSED"
 else:page,resolved=get(item["url"]);method="HTTP_200"
 soup=BeautifulSoup(page.decode("utf-8","replace"),"html.parser")
 title=soup.title.get_text(" ",strip=True) if soup.title else ""
 options=[]
 for a in soup.find_all("a",href=True):
  label=a.get_text(" ",strip=True)
  if re.search(r"第[12]表",label) and "推計常用労働者数" in label:
   found=re.search(r"第([12])表",label)
   size=5 if int(found.group(1))==1 else 30
   options.append({"size_ge":size,"label":label,"url":urljoin(resolved,a["href"])})
 uniq={x["size_ge"]:x for x in options}
 if set(uniq)!={5,30}:
  return {"year":y,"month":m,"page_url":item["url"],"source_error":"TABLE_LINKS_NOT_BOTH_AVAILABLE",
   "possible":options,"page_title":title},[]
 local=[]
 records=[]
 for size in (5,30):
  info=uniq[size]
  filepath=ORIG/(base+"_table"+str(size)+(".xls" if info["url"].lower().split("?")[0].endswith(".xls") else ".xlsx"))
  if filepath.exists():raw=filepath.read_bytes();method_xlsx="REUSED"
  else:raw,actual=get(info["url"]);method_xlsx="HTTP_200"
  assert raw.startswith(b"PK\x03\x04") or raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")), ("NOT_XLS_OR_XLSX",info["url"],raw[:40])
  parse=parse_sheet(raw,y,m,size)
  info={**info,"path":str(filepath.relative_to(ROOT)),"bytes":len(raw),
   "sha256":sha(raw),"retrieved_at_jst":jst(),"method":method_xlsx,
   "original_sheet":parse["sheet"],"employment_header_coordinate":parse["employment_header_coordinate"],
   "industry_row_count":parse["row_count"]}
  for row in parse["values"]:
   row["original_pdf_or_xlsx_sha256"]=sha(raw)
   row["original_workbook_url"]=info["url"]
  local.append((filepath,raw))
  records.extend(parse["values"])
  if method_xlsx=="HTTP_200":filepath.write_bytes(raw)
  assert sha(filepath.read_bytes())==info["sha256"]
  uniq[size]=info
 if not htmlpath.exists():htmlpath.write_bytes(page)
 assert sha(htmlpath.read_bytes())==sha(page)
 return {"year":y,"month":m,"page_url":item["url"],"page_title":title,
  "page_original_path":str(htmlpath.relative_to(ROOT)),"page_original_sha256":sha(page),
  "page_bytes":len(page),"retrieved_at_jst":jst(),"table_sources":[uniq[s] for s in (5,30)],
  "data_rows":len(records),"page_acquisition_method":method},records
def run():
 ORIG.mkdir(parents=True,exist_ok=True);OUT.parent.mkdir(parents=True,exist_ok=True);CAND.parent.mkdir(parents=True,exist_ok=True)
 index=json.loads(INDEX.read_text(encoding="utf-8"))
 assert index["audit_id"]=="R472" and index["discovered_months"]==96 and not index["missing"]
 items=index["published_months"]
 errors=[];audit=[];rows=[]
 with ThreadPoolExecutor(max_workers=8) as pool:
  futures={pool.submit(one,item):(item["year"],item["month"]) for item in items}
  for done in as_completed(futures):
   year,month=futures[done]
   try:
    result,records=done.result()
    if "source_error" in result:errors.append(result)
    else:audit.append(result);rows.extend(records)
   except Exception as e:errors.append({"year":year,"month":month,"error":f"{type(e).__name__}: {str(e)[:300]}"})
 audit.sort(key=lambda x:(x["year"],x["month"]))
 rows.sort(key=lambda x:(x["year"],x["month"],x["size_ge"],x["industry_cell"]))
 with CAND.open("w",encoding="utf-8") as out:
  for row in rows:out.write(json.dumps(row,ensure_ascii=False,default=str)+"\n")
 candidate_bytes=CAND.read_bytes()
 states=Counter(row["original_value_state"] for row in rows)
 result={"audit_id":"R474","item_id":"C02-15","recorded_at_jst":jst(),
  "original_official_month_index":"data/audits/R472_C02_15_SAITAMA_PREFECTURAL_2017_2024_96_MONTH_OFFICIAL_INDEX.json",
  "source_files_96_months":audit,"required_months":96,"completed_months":len(audit),
  "original_source_workbooks":sum(len(x["table_sources"]) for x in audit),
  "candidate":{"path":str(CAND.relative_to(ROOT)),"sha256":sha(candidate_bytes),
   "rows":len(rows),"bytes":len(candidate_bytes),"states":dict(states)},
  "unresolved_months":errors,
  "limits":["One prefecture Saitama, not all 47.","Only published industry×establishment-size 5+/30+ from primary XLSX, not inferred unavailable cross-categories.",
   "Raw employment value is 推計常用労働者数, not identically 本月末労働者数 from national MLS without formula and population check.",
   "Masked x, dashes, blank and numeric original values remain distinct; do not replace missing with zeros.",
   "Date/headline and industry classification changes across 2017-2024 still require independent semantic verification."],
  "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R474":"SAITAMA_96MONTH_ORIGINAL_CANDIDATES",
  "months":len(audit),"originals":result["original_source_workbooks"],
  "cells":len(rows),"value_types":dict(states),
  "errors":errors[:10],"jst":result["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":run()
