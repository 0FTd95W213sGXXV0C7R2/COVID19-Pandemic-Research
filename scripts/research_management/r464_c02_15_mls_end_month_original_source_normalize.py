#!/usr/bin/env python3
"""R464: original-byte, non-imputing Monthly Labour Survey (MLS) end-month population extraction.

This is an EXISTING e-Stat-archived establishment source, not Labour Force Survey
household totals. Every derived row preserves raw strings, original row coordinate,
source SHA, dimensions and explicit symbol states. No item-level PASS is inferred.
"""
from __future__ import annotations
import csv,hashlib,io,json,re
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
from decimal import Decimal,InvalidOperation
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[2]
SOURCES=[ROOT/"data/raw/c02/recovery/20261207/000032189776.csv",ROOT/"data/raw/c02/recovery/20261207/000032189777.csv"]
OUT=ROOT/"data/audits/R464_C02_15_MLS_END_MONTH_ARCHIVED_ORIGINAL_SCOPE_QA.json"
CAND=ROOT/"data/provisional/R464_C02_15_MLS_END_MONTH_2017_2024_SOURCE_ROWS.csv"
HEAD=["種別","年","月","産業分類","規模","就業形態"]
INDICATOR="本月末労働者数"
NUM=re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$")
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def sha(data):return hashlib.sha256(data).hexdigest()
def parse(data):
 for enc in ("utf-8-sig","cp932","shift_jis"):
  try:
   s=data.decode(enc,"strict")
   return s,enc
  except UnicodeDecodeError:pass
 raise ValueError("unknown_or_mixed_encoding")
def integer_year(y):
 try:return int(str(y).strip())
 except (TypeError,ValueError):return None
def numeric(value):
 raw=str(value).strip()
 normal=raw.replace(",","").replace("，","")
 if not raw:return "", "BLANK"
 if NUM.fullmatch(normal):
  try:return str(Decimal(normal)),"NUMERIC"
  except InvalidOperation:pass
 return "", "ORIGINAL_MARKER"
def main():
 OUT.parent.mkdir(parents=True,exist_ok=True);CAND.parent.mkdir(parents=True,exist_ok=True)
 sources=[];records=[];all_keys=set();duplicate_keys=[];status=Counter();axis=defaultdict(set)
 coverage=defaultdict(lambda:{"records":0,"numeric":0,"blank":0,"marker":0,"industry":set(),"size":set(),"type":set()})
 for p in SOURCES:
  blob=p.read_bytes()
  original_sha=sha(blob)
  s,enc=parse(blob)
  it=csv.reader(io.StringIO(s,newline=""))
  allrows=list(it)
  heads=[i for i,row in enumerate(allrows) if len(row)>=len(HEAD) and [v.strip() for v in row[:6]]==HEAD]
  if len(heads)!=1:raise ValueError(f"Header not unambiguous in {p.name}: {heads[:10]}")
  head_idx=heads[0]
  columns=[x.strip() for x in allrows[head_idx]]
  if INDICATOR not in columns:
   sources.append({"path":str(p.relative_to(ROOT)),"sha256":original_sha,"bytes":len(blob),"encoding":enc,
    "header_source_row":head_idx+1,"source_data_rows":len(allrows)-head_idx-1,
    "target_2017_2024_rows":0,"target_monthly_rows":0,"target_numeric":0,
    "row_width_exceptions":0,"source_month_labels":{},"original_marker_examples":{},
    "excluded_reason":"TARGET_END_MONTH_WORKERS_COLUMN_NOT_PRESENT",
    "column_names":columns})
   continue
  pos={name:columns.index(name) for name in HEAD+[INDICATOR]}
  info={"path":str(p.relative_to(ROOT)),"sha256":original_sha,"bytes":len(blob),
    "encoding":enc,"header_source_row":head_idx+1,"source_data_rows":0,
    "target_2017_2024_rows":0,"target_monthly_rows":0,"target_numeric":0,
    "row_width_exceptions":0,"source_month_labels":Counter(),"original_marker_examples":Counter(),
    "other_indicator_names":columns[6:]}
  for idx,row in enumerate(allrows[head_idx+1:],start=head_idx+2):
   if not any(str(x).strip() for x in row):continue
   info["source_data_rows"]+=1
   if len(row)!=len(columns):
    info["row_width_exceptions"]+=1
    continue
   d={name:row[pidx].strip() for name,pidx in pos.items()}
   year=integer_year(d["年"])
   if year is None or year<2017 or year>2024:continue
   info["target_2017_2024_rows"]+=1
   label=d["月"]
   info["source_month_labels"][label]+=1
   if not re.fullmatch(r"0?[1-9]|1[012]",label):continue
   info["target_monthly_rows"]+=1
   month=int(label)
   key=(p.name,d["種別"],year,month,d["産業分類"],d["規模"],d["就業形態"])
   if key in all_keys:duplicate_keys.append({"path":p.name,"row":idx,"key":key})
   all_keys.add(key)
   number,state=numeric(d[INDICATOR])
   info["target_numeric"]+=state=="NUMERIC"
   if state=="ORIGINAL_MARKER":info["original_marker_examples"][d[INDICATOR]]+=1
   status[state]+=1
   v=coverage[(year,month,p.name)]
   v["records"]+=1;v[state.lower() if state!="ORIGINAL_MARKER" else "marker"]+=1
   v["industry"].add(d["産業分類"]);v["size"].add(d["規模"]);v["type"].add(d["就業形態"])
   for k in ("産業分類","規模","就業形態","種別"):axis[(p.name,k)].add(d[k])
   records.append([p.name,original_sha,idx,d["種別"],year,month,d["産業分類"],
                   d["規模"],d["就業形態"],d[INDICATOR],number,state])
  info["source_month_labels"]=dict(info["source_month_labels"])
  info["original_marker_examples"]=dict(info["original_marker_examples"].most_common(25))
  sources.append(info)
 assert records,"No end-month workers extracted"
 columns=["source_file","source_sha256","original_csv_line","statistic_kind","year","month",
          "industry","establishment_size","employment_type","end_month_workers_original_raw",
          "end_month_workers_decimal","original_value_status"]
 with CAND.open("w",newline="",encoding="utf-8") as f:
  out=csv.writer(f);out.writerow(columns);out.writerows(records)
 candidate=CAND.read_bytes()
 # Independent parser readback from derived candidate with fixed header+coordinates
 with CAND.open(encoding="utf-8",newline="") as f:
  read=list(csv.DictReader(f))
 assert len(read)==len(records) and len({(d["source_file"],d["original_csv_line"]) for d in read})==len(read)
 for i in (0,len(read)//2,len(read)-1):
  assert read[i]["end_month_workers_original_raw"]==records[i][9]
  assert read[i]["source_sha256"]==records[i][1]
 panel=[{"year":y,"month":m,"source_file":p,"rows":v["records"],"numeric":v["numeric"],
         "blank":v["blank"],"marker":v["marker"],"industry_categories":len(v["industry"]),
         "sizes":sorted(v["size"]),"employment_types":sorted(v["type"])}
         for (y,m,p),v in sorted(coverage.items())]
 audit={"audit_id":"R464","item_id":"C02-15","recorded_at_jst":jst(),
   "source_kind":"Monthly Labour Survey establishment based; archived original files, not LFS household person estimates",
   "source_official_listing":"https://www.e-stat.go.jp/stat-search/files?stat_infid=000032189776",
   "source_originals":sources,"candidate":{"path":str(CAND.relative_to(ROOT)),
     "sha256":sha(candidate),"bytes":len(candidate),"rows":len(records),
     "columns":columns,"csv_roundtrip_rows":len(read)},
   "observed_monthly_coordinates":panel,"unique_source_row_keys":len(all_keys),
   "duplicate_keys":duplicate_keys[:30],"duplicate_count":len(duplicate_keys),
   "end_month_indicator_value_types":dict(status),
   "axis":{p+":"+k:sorted(v) for (p,k),v in axis.items()},
   "verification":[
    "Archived original bytes rehashed before UTF-8 candidate extraction.",
    "All candidate rows contain precise CSV original line and original file sha256.",
    "Candidate CSV independently parsed and its first/middle/last rows checked.",
    "This is ORIGINAL-VALUE PRESERVATION and internal structural QA; a separate publisher publication/vintage audit is still required.",
    "No release-time publication download in this audit, no region data presumed if not in source axes."],
   "research_gaps":[
    "Target C02-15 regional, establishment-size, employment-type and all-industry intersections must be compared to original published table axis availability.",
    "Year and monthly dimensions are not interchangeable; monthly rows alone are extracted here.",
    "Not all missing region/industry/size/type coordinates may be publicly released; explicit original publication metadata is needed.",
    "2017-2024 calendar year publication vintages and classification changes not fully independent source-verified.",
    "LFS and MLS must remain separate study series and not be joined without validated denominators and definitions."],
   "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R464":"MLS_ARCHIVED_ORIGINAL_TO_END_MONTH_CANDIDATE",
   "source_files":len(sources),"source_details":[{"file":z["path"],"target_rows":z["target_2017_2024_rows"],
   "monthly":z["target_monthly_rows"],"numeric":z["target_numeric"],"bad_width":z["row_width_exceptions"]} for z in sources],
   "candidate_rows":len(records),"types":dict(status),"duplicate_keys":len(duplicate_keys),
   "panel_source_months":len(panel),"jst":audit["recorded_at_jst"]},ensure_ascii=False))
 if duplicate_keys or any(z["row_width_exceptions"] for z in sources):
  raise SystemExit("Source table structural exceptions; HOLD and review partial output")
if __name__=="__main__":main()
