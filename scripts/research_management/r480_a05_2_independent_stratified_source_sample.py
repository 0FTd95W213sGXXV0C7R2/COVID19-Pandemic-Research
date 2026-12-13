#!/usr/bin/env python3
"""R480: independently and reproducibly audit source-cell samples for the
complete 2017-2024 official Table10 source-first population corpus.

Sampling is without replacement. For every (original workbook x population)
stratum choose the smallest k with hypergeometric zero-detection probability
<= .05 for >=1% corrupted cells; record plan before source reading. Independently
dereference original source coordinate by a separate workbook iteration.
Do not alter full formal research QA.
"""
from __future__ import annotations
import csv, hashlib, json, math, random, re, secrets
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string

ROOT=Path(__file__).resolve().parents[2]
PANELS=[
 ROOT/"data/processed/R457_A05_2_47PREF_2017_2024_T10_ORIGINAL_21432.csv",
 ROOT/"data/provisional/R475_A05_2_JAPANESE_47PREF_2017_2024_T10_21432.csv",
 ROOT/"data/provisional/R478_A05_2_NATIONAL_TOTAL_JAPANESE_2017_2024_T10_SOURCE_CELLS.csv"]
PLAN=ROOT/"data/audits/R480_A05_2_43776_STRATIFIED_SOURCE_SAMPLE_PLAN.json"
AUDIT=ROOT/"data/audits/R480_A05_2_43776_ORIGINAL_XLSX_INDEPENDENT_SAMPLE_QA.json"
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def sha256(path):
 h=hashlib.sha256()
 with path.open("rb") as f:
  for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk)
 return h.hexdigest()
def sample_n(N,p=.01,conf=.95):
 D=math.ceil(N*p);k=0;miss=1.0
 while miss>1-conf:
  if k>=N-D+1:break
  miss*=(N-D-k)/(N-k)
  k+=1
 return k,miss,D
def read_corpus():
 grouped=defaultdict(list)
 unique=set()
 panels=[]
 for p in PANELS:
  count=0
  with p.open(encoding="utf-8",newline="") as f:
   for v in csv.DictReader(f):
    area=v.get("prefecture_code") or v.get("area_code")
    assert area is not None and len(area)==5
    year=int(v["year"]);sx=v["sex_code"];age=v["age_code"];pop=v["population"]
    assert 2017<=year<=2024 and age and sx in ("000","001","002")
    assert pop in ("総人口","日本人人口") and v["unit"]=="千人"
    key=(year,area,pop,sx,age)
    assert key not in unique,("duplicate",key)
    unique.add(key)
    src=v["source_xlsx"]
    assert src.startswith("data/raw/a05/estat/") and v["source_cell"]
    grouped[(src,pop)].append({"key":list(key),"sheet":v["source_sheet"],
      "cell":v["source_cell"],"raw":v["raw_published_value"],
      "source_sha256":v["source_sha256"]})
    count+=1
  panels.append({"path":str(p.relative_to(ROOT)),"sha256":sha256(p),"rows":count})
 assert len(unique)==48*8*2*3*19==43776,("unexpected full key count",len(unique))
 for y in range(2017,2025):
  for region in ["00000"]+[f"{p*1000:05d}" for p in range(1,48)]:
   for population in ("総人口","日本人人口"):
    for sx in ("000","001","002"):
     for age in ["01000"]+[f"010{a:02d}" for a in range(1,18)]+["04018"]:
      assert (y,region,population,sx,age) in unique,("missing original corpus key",y,region,population,sx,age)
 assert len(grouped)==10,len(grouped)
 return grouped,panels
def main():
 groups,panels=read_corpus()
 seed=secrets.token_hex(16)
 rng=random.Random(int(seed,16))
 strata=[]
 selected={}
 for (src,pop),rows in sorted(groups.items()):
  ordered=sorted(rows,key=lambda r:tuple(r["key"]))
  N=len(ordered);k,miss,D=sample_n(N)
  sample=sorted(rng.sample(range(N),k))
  chosen=[ordered[i] for i in sample]
  key=f"{src}|{pop}"
  selected[key]=chosen
  strata.append({"source_xlsx":src,"population":pop,"N":N,
   "D_error_rate_1pct":D,"sample_k":k,"sampling_fraction_percent":100*k/N,
   "hypergeometric_miss_probability":miss,
   "sampled_coordinates":[{"key":r["key"],"sheet":r["sheet"],"cell":r["cell"],
     "expected_raw":r["raw"]} for r in chosen]})
 total_sample=sum(x["sample_k"] for x in strata)
 plan={"audit_id":"R480","item_id":"A05-2","planned_at_jst":jst(),
  "sampling_design":"separate 1% error detection 95% confidence in each of 10 original-workbook x population strata; hypergeometric without replacement",
  "seed_hex_128bit":seed,"population_panels":panels,"source_cell_count":43776,
  "strata_count":len(strata),"sampled_original_cells":total_sample,
  "strata":strata,"research_QA_status":"HOLD"}
 PLAN.parent.mkdir(parents=True,exist_ok=True)
 PLAN.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 plan_sha=sha256(PLAN)
 results=[]
 errors=[]
 source_shas={}
 for src in sorted(set(s for s,pop in groups)):
  file=ROOT/src
  h=sha256(file)
  pinned={r["source_sha256"] for pop in ("総人口","日本人人口") for r in groups[(src,pop)]}
  assert pinned=={h},("publisher original XLSX SHA changed",src,pinned,h)
  source_shas[src]=h
  requested=defaultdict(lambda:defaultdict(list))
  for pop in ("総人口","日本人人口"):
   for rec in selected[(src,pop)]:
    mt=re.fullmatch(r"([A-Z]+)([1-9]\d*)",rec["cell"])
    assert mt,("not Excel source cell",rec)
    col=column_index_from_string(mt.group(1))
    rn=int(mt.group(2))
    requested[rec["sheet"]][rn].append((col,rec))
  wb=load_workbook(file,read_only=True,data_only=True)
  for sheet_name,requests in requested.items():
   assert sheet_name in wb.sheetnames,(src,sheet_name)
   remaining=sum(len(x) for x in requests.values())
   for rn,row in enumerate(wb[sheet_name].iter_rows(values_only=True),start=1):
    if rn not in requests:continue
    for ci,record in requests[rn]:
     val=row[ci-1] if ci-1<len(row) else None
     if isinstance(val,int):raw=str(val)
     elif isinstance(val,float) and val.is_integer():raw=str(int(val))
     else:raw=str(val).strip() if val is not None else ""
     ok=raw==record["raw"]
     if not ok and len(errors)<100:
      errors.append({"key":record["key"],"source":src,
       "sheet":sheet_name,"cell":record["cell"],
       "expected_original_cell_raw":record["raw"],"independently_read_source_cell_raw":raw})
     results.append({"key":record["key"],"source":src,"sheet":sheet_name,"cell":record["cell"],"matches":ok})
     remaining-=1
   assert remaining==0,("not all randomly selected source coordinates dereferenced",src,sheet_name,remaining)
  wb.close()
 assert len(results)==total_sample,len(results)
 assert len({tuple(r["key"]) for r in results})==total_sample
 matched=sum(r["matches"] for r in results)
 audit={
  "audit_id":"R480","item_id":"A05-2","recorded_at_jst":jst(),
  "source_first_table10_total_cells":43776,
  "independent_source_cell_sampling_population":"48 geographical codes x 2017-2024 x total/Japanese x 3 sex x 19 published age groups",
  "strata_by_archived_workbook_and_population":len(strata),
  "plan_path":str(PLAN.relative_to(ROOT)),"plan_sha256":plan_sha,
  "seed_hex_128bit":seed,
  "sampled_original_cells":total_sample,"matched_original_cells":matched,
  "mismatched_original_cells":total_sample-matched,
  "strata_sample_summary":[{k:v for k,v in s.items() if k!="sampled_coordinates"} for s in strata],
  "source_original_sha256":source_shas,
  "source_original_panel_manifests":panels,
  "mismatches":errors,
  "independent_validation_method":"R480 separately opens the XLSX source (read-only), dereferences previously specified source sheet/cell on each sample; samples planned before original-source-value checks",
  "design_confidence":"For each stratum separately: at least 95% chance to detect >=1% erroneous source cells if present, no replacement. Does not guarantee absence of all errors.",
  "result":"BOUNDED_SAMPLE_MATCH" if matched==total_sample else "SAMPLE_MISMATCH_HOLD",
  "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
 AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R480":audit["result"],"source_cells":43776,
  "randomly_compared":total_sample,"source_matches":matched,
  "strata":len(strata),"recorded_at_jst":audit["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":main()
