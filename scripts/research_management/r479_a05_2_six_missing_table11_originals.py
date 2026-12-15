#!/usr/bin/env python3
"""R479: validate three candidate official e-Stat Table11 XLSX publisher files
for missing 2017-2020, 2022 and 2023 original broad age cells.

A candidate statInfId is NOT proof of publication: only HTTP XLSX bytes,
worksheet title, two-level sex/age header, year and 48 area x 2 population
rows qualify as an original. Keep unresolved files as explicit HOLD.
"""
from __future__ import annotations
import csv, hashlib, json, re, urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from r476_a05_2_table11_japanese_original_audit import header,code_area,population,number,norm,GROUPS,FIELDS,sha256
from r457_a05_2_21432_official_xlsx_panel import ROOT,read_year

SOURCES={
  "2017-2020":{"id":"000032166849","years":[2017,2018,2019,2020]},
  "2022":{"id":"000040045497","years":[2022]},
  "2023":{"id":"000040166083","years":[2023]},
}
R457=ROOT/"data/processed/R457_A05_2_47PREF_2017_2024_T10_ORIGINAL_21432.csv"
R475=ROOT/"data/provisional/R475_A05_2_JAPANESE_47PREF_2017_2024_T10_21432.csv"
R478=ROOT/"data/provisional/R478_A05_2_NATIONAL_TOTAL_JAPANESE_2017_2024_T10_SOURCE_CELLS.csv"
OUT=ROOT/"data/provisional/R479_A05_2_2017_2020_2022_2023_T11_DIRECT_ORIGINAL_CELLS.csv"
AUDIT=ROOT/"data/audits/R479_A05_2_SIX_REMAINING_YEARS_T11_OFFICIAL_SOURCE_QA.json"
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def get(path,stat_id):
 url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={stat_id}&fileKind=0"
 if path.exists():
  raw=path.read_bytes()
  assert raw[:4]==b"PK\x03\x04",("saved XLSX not ZIP",path)
  return url,"REUSED_EXISTING_ARCHIVED_BYTES",len(raw),sha256(path)
 req=urllib.request.Request(url,headers={
    "User-Agent":"Mozilla/5.0 (compatible; research provenance audit)",
    "Referer":"https://www.e-stat.go.jp/stat-search/files",
    "Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/octet-stream,*/*"})
 with urllib.request.urlopen(req,timeout=75) as r:
  http=r.status
  data=r.read(10_000_001)
  content_type=r.headers.get("Content-Type","")
 if http!=200 or not data.startswith(b"PK\x03\x04") or not 10000<len(data)<=10_000_000:
  raise ValueError(f"Not verified XLSX original: HTTP={http}, bytes={len(data)}, MIME={content_type}, first8={data[:8].hex()}")
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_bytes(data)
 return url,"HTTP_200_RAW_XLSX",len(data),sha256(path)
def table10_allage():
 src={}
 def add(path,pop,area_field):
  with path.open(encoding="utf-8",newline="") as f:
   for r in csv.DictReader(f):
    y=int(r["year"])
    if y not in (2017,2018,2019,2020,2022,2023) or r["age_code"]!="01000":continue
    category=pop or r["population"]
    a=r[area_field]
    k=(y,a,r["sex_code"],category)
    assert k not in src,("duplicate original Table10 all-age",k)
    src[k]=int(r["raw_published_value"])
 add(R457,"総人口","prefecture_code")
 add(R475,"日本人人口","prefecture_code")
 add(R478,None,"area_code")
 assert len(src)==6*48*2*3,len(src)
 return src
def parse_workbook(path,source_sha,selected):
 wb=load_workbook(path,read_only=True,data_only=True)
 found=[]
 for sheet in wb.worksheets:
  try:found.append((sheet,header(sheet)))
  except ValueError:continue
 assert len(found)==1,(path.name,wb.sheetnames)
 sheet,(heading,base,measures)=found[0]
 out={}
 rows=Counter()
 for rn,vals in enumerate(sheet.iter_rows(min_row=heading+1,values_only=True),start=heading+1):
  if not vals or len(vals)<=max([*base.values(),*measures.values()]):continue
  area=code_area(vals[base["都道府県コード"]])
  if area is None:continue
  pop=population(vals[base["人口区分"]])
  if pop not in ("総人口","日本人人口"):continue
  date=norm(vals[base["時点"]])
  y=read_year(date)
  if y not in selected:continue
  assert norm(vals[base["単位"]]) in ("千人","千人単位"),(path.name,rn,"bad unit")
  rowkey=(y,area,pop)
  assert rowkey not in rows,("duplicate publisher Table11 row",rowkey)
  rows[rowkey]=1
  for (sx,g),idx in measures.items():
   raw=number(vals[idx])
   assert raw is not None,("non-numeric source",path.name,rn,sx,g,vals[idx])
   k=(y,area,sx,g,pop)
   assert k not in out,("duplicate original coordinate",k)
   out[k]={
    "year":str(y),"area_code":area,"area":str(vals[base["地域"]]).strip(),
    "sex_code":sx,"group_code":g,"group_label":GROUPS[g],
    "population":pop,"raw_published_value":raw,"unit":"千人",
    "reference_date":f"{y}-10-01","source_xlsx":str(path.relative_to(ROOT)),
    "source_sheet":sheet.title,"source_cell":f"{get_column_letter(idx+1)}{rn}",
    "source_sha256":source_sha}
 wb.close()
 expect_rows={(y,f"{a*1000:05d}",p) for y in selected for a in range(48) for p in ("総人口","日本人人口")}
 assert set(rows)==expect_rows,("Table11 original not complete",path.name,len(rows),
       "missing",list(expect_rows-set(rows))[:12],"extra",list(set(rows)-expect_rows)[:12])
 assert len(out)==len(selected)*48*2*3*6,(path.name,len(out))
 return out,dict(Counter(int(k[0]) for k in rows)),sheet.title,heading
def main():
 origin=table10_allage()
 all_cells={}
 sources=[]
 failures=[]
 for label,entry in SOURCES.items():
  sid=entry["id"]
  path=ROOT/f"data/raw/a05/estat/{sid}_fileKind0.xlsx"
  when=jst()
  try:
   url,mode,bytesize,digest=get(path,sid)
   parsed,original_rows,sheet,header_row=parse_workbook(path,digest,set(entry["years"]))
   for k,v in parsed.items():
    assert k not in all_cells,k
    all_cells[k]=v
   sources.append({"candidate_statInfId":sid,"official_url":url,"checked_at_jst":when,
      "year_scope":entry["years"],"source":str(path.relative_to(ROOT)),
      "source_sha256":digest,"source_bytes":bytesize,"acquisition_method":mode,
      "verified_sheet":sheet,"header_row":header_row,
      "verified_original_data_rows":original_rows,"verified_original_cells":len(parsed),
      "source_validated":True})
  except Exception as e:
   failures.append({"candidate_statInfId":sid,"years":entry["years"],
     "attempted_at_jst":when,"outcome":"NOT_VERIFIED","error":str(e)[:500]})
 expected_total=6*48*2*3*6
 compared=0
 matched=0
 diffs=[]
 for (y,area,sx,g,pop),v in all_cells.items():
  if g!="000":continue
  compared+=1
  k=(y,area,sx,pop)
  assert k in origin,k
  original=int(v["raw_published_value"])
  if original==origin[k]:matched+=1
  elif len(diffs)<40:diffs.append({"key":list(k),"table11":original,"table10":origin[k]})
 OUT.parent.mkdir(parents=True,exist_ok=True)
 with OUT.open("w",encoding="utf-8",newline="") as f:
  writer=csv.DictWriter(f,fieldnames=list(FIELDS),lineterminator="\n")
  writer.writeheader();writer.writerows(all_cells[k] for k in sorted(all_cells))
 with OUT.open(encoding="utf-8",newline="") as f:
  saved=list(csv.DictReader(f))
 assert len(saved)==len(all_cells)
 assert all(dict(r)==all_cells[k] for r,k in zip(saved,sorted(all_cells)))
 if len(all_cells)==expected_total and compared==1728 and matched==1728 and not failures:
  decision="SIX_MISSING_YEARS_T11_DIRECT_SOURCE_CELLS_COMPLETE; RESEARCH_ITEM_HOLD"
 else:
  decision="T11_ADDITIONAL_SOURCE_PARTIAL; UNVERIFIED_SOURCE_YEARS_HOLD"
 audit={
  "audit_id":"R479","item_id":"A05-2","recorded_at_jst":jst(),
  "decision":decision,"official_source_receipts":sources,
  "unverified_source_candidates":failures,
  "requested_additional_years":[2017,2018,2019,2020,2022,2023],
  "source_cells_expected":expected_total,
  "source_cells_verified":len(all_cells),
  "original_publisher_years_verified":sorted({int(k[0]) for k in all_cells}),
  "direct_allage_table11_vs_table10_compared":compared,
  "direct_allage_table11_vs_table10_matched":matched,
  "bounded_mismatch_examples":diffs,
  "source_first_panel":str(OUT.relative_to(ROOT)),
  "source_first_panel_sha256":sha256(OUT),
  "reference_source_originals":["data/audits/R476_A05_2_2021_2024_T11_DIRECT_XLSX_JAPANESE_TOTAL_QA.json",
     "data/audits/R478_A05_2_2017_2024_NATIONAL_912_ORIGINAL_T10_QA.json"],
  "limitations":[
   "Candidate statInfId URLs only count as official sources after an actual HTTP XLSX receipt, sheet/title/axis and 48-area 2-population rows have been verified.",
   "No summed five-year-age estimates are treated as directly published broad-age original values.",
   "Historical table11 2017-2019 revised/intercensal and 2020 census edition remain separate, and 2022-23 estimated-year vintage preserved.",
   "Full research denomination alignment, individual historical-as-issued versions and seven-condition QA/adoption are separate assessments.",
   "Existing R476 2021 and 2024 Table11 are not re-downloaded."
  ],"formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
 AUDIT.parent.mkdir(parents=True,exist_ok=True)
 AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R479":decision,"verified":len(all_cells),"expected":expected_total,
    "all_age_matches":matched,"all_age_compared":compared,
    "failed_sources":failures,"JST":audit["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":main()
