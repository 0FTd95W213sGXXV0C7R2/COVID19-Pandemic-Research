#!/usr/bin/env python3
"""A04 MHLW service-530 historical-source & 550 ID co-occurrence QA.

Pre-analysis data/source quality only. A same ID in old and new service
publications DOES NOT prove a conversion, movement, or bed count.
The MHLW 2024-03-29 legal notice documents old service termination 2024-03-31.
"""
from __future__ import annotations
import csv
import hashlib
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile
from urllib.error import URLError, HTTPError

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data/metadata/a04/a04_530_550_cross_service_source_identifier_gate_20261202.json"
RAW=ROOT/"data/raw/mhlw/care_information_publication_530"
ART=ROOT/"artifacts/a04_service_530_550_source_qa_20261202"
INDEX="https://www.mhlw.go.jp/stf/kaigo-kouhyou_opendata.html"
NOTICE="https://www.mhlw.go.jp/web/t_doc?dataId=00tc8486&dataType=1&pageNo=1"
JST=timezone(timedelta(hours=9))
SOURCES=[
 {"date":"2023-06-30","file":"jigyosho_530_all_20230703110810.zip","format":"zip","export":"2023-07-03","required":True},
 {"date":"2023-12-31","file":"jigyosho_530_all_20240109195301.zip","format":"zip","export":"2024-01-09","required":True},
 {"date":"2024-06-30","file":"jigyosho_530_all_20240701185348.zip","format":"zip","export":"2024-07-04","required":False},
 {"date":"2024-12-31","file":"jigyosho_530_all_20250106192939.csv","format":"csv","export":"2025-01-06","required":False},
]
KEY_FIELDS=("No","事業所番号","都道府県名","サービスの種類","事業所名","住所","法人の名称","法人番号")
def digest(b):return hashlib.sha256(b).hexdigest()
def get(url):
 req=Request(url,headers={"User-Agent":"COVID19-Pandemic-Research/1.0 source-provenance-only","Accept":"application/zip,text/csv,*/*"})
 with urlopen(req,timeout=50) as resp:
  blob=resp.read(8*1024*1024+1)
  if len(blob)>8*1024*1024 or not blob:raise ValueError("source size outside allowed range")
  return blob
def unzip(blob,kind):
 if kind=="csv":return blob,{"container_kind":"csv"}
 if not blob.startswith(b"PK"):raise ValueError("non ZIP source response")
 with ZipFile(io.BytesIO(blob)) as z:
  members=[m for m in z.infolist() if not m.is_dir() and m.filename.lower().endswith(".csv")]
  if len(members)!=1:raise ValueError("expected exactly one CSV member, found "+str(len(members)))
  if members[0].file_size>8*1024*1024:raise ValueError("unsafe uncompressed size")
  return z.read(members[0]),{"container_kind":"zip","original_member":members[0].filename}
def parse_csv(raw):
 issues=[]
 for enc in ("utf-8-sig","utf-8","cp932","shift_jis"):
  try:
   t=raw.decode(enc,"strict")
   r=list(csv.reader(io.StringIO(t,newline="")))
   if len(r)<1 or not r[0]:raise ValueError("empty CSV")
   if any(len(x)!=len(r[0]) for x in r):raise ValueError("variable number of fields")
   return enc,r
  except (UnicodeDecodeError,ValueError) as e:issues.append(enc+":"+str(e)[:100])
 raise ValueError("source decoding failure: "+"; ".join(issues))
def validate(rows,expected_label,date):
 header=rows[0]
 if len(set(header))!=len(header):raise ValueError(date+": duplicate header")
 missing=set(KEY_FIELDS)-set(header)
 if missing:raise ValueError(date+": missing source columns "+str(sorted(missing)))
 records=[dict(zip(header,x)) for x in rows[1:]]
 ids=[x["事業所番号"].strip() for x in records]
 no=[x["No"].strip() for x in records]
 if any(x["サービスの種類"]!=expected_label for x in records):raise ValueError(date+": wrong service label")
 if any(a and b and a!=b for a,b in zip(no,ids)):raise ValueError(date+": No != 事業所番号")
 if len(set(x for x in ids if x))!=len([x for x in ids if x]):raise ValueError(date+": duplicate nonblank facility ID")
 return header,records,{
  "rows":len(records),"columns":len(header),"nonblank_unique_ids":len(set(x for x in ids if x)),
  "blank_ids":sum(not x for x in ids),"no_equals_facility_id_for_nonblank_both":True,
  "unique_prefecture_labels":len(set(x["都道府県名"] for x in records if x["都道府県名"])),
  "capacity_blank":sum(not x.get("定員","").strip() for x in records),
  "all_service_labels_match":True,
 }
def main():
 ART.mkdir(parents=True,exist_ok=True)
 SOURCE_REPORT=[]
 old_by_date={}
 for spec in SOURCES:
  d=spec["date"];url="https://www.mhlw.go.jp/content/12300000/"+spec["file"]
  obj={"source_date_as_published":d,"download_url":url,"page_export_date":spec["export"],"required":spec["required"],"source_format":spec["format"]}
  try:
   blob=get(url);raw,archive=unzip(blob,spec["format"]);enc,rows=parse_csv(raw)
   header,rec,quality=validate(rows,"介護療養型医療施設",d)
   obj.update(archive);obj.update(quality)
   obj.update({"status":"PASS","archive_or_csv_sha256":digest(blob),"original_inner_csv_sha256":digest(raw),"original_encoding":enc,"original_headers":header})
   ext=".zip" if spec["format"]=="zip" else ".csv"
   (ART/("530_"+d+"_original"+ext)).write_bytes(blob)
   target=RAW/d/"530_former_nursing_care_medical_facility_transcoded_utf8.csv"
   target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("w",encoding="utf-8",newline="") as fh:
    w=csv.writer(fh,lineterminator="\n");w.writerows(rows)
   obj["transcoded_path"]=str(target.relative_to(ROOT))
   obj["transcoded_sha256"]=digest(target.read_bytes())
   old_by_date[d]=rec
   print("SOURCE_PASS",d,quality["rows"],"rows",quality["columns"],"columns",obj["archive_or_csv_sha256"])
  except (OSError,ValueError,URLError,HTTPError,UnicodeError) as e:
   obj["status"]="FAIL";obj["error"]=type(e).__name__+": "+str(e)[:600]
   print("SOURCE_FAIL",d,obj["error"])
  SOURCE_REPORT.append(obj)
 required_ok=all(x["status"]=="PASS" for x in SOURCE_REPORT if x["required"])
 new_by_date={}
 new_meta_path=ROOT/"data/metadata/a04/a04_kaigo_open_data_550_source_acquisition_20261202.json"
 manifest=json.loads(new_meta_path.read_text("utf-8"))
 for entry in manifest["source_files"]:
  d=entry["observation_date_as_labeled"]
  file=ROOT/entry["transcoded_path"];blob=file.read_bytes()
  if digest(blob)!=entry["transcoded_sha256"]:raise ValueError("550 source SHA mismatch for "+d)
  enc,rows=parse_csv(blob)
  header,records,quality=validate(rows,"介護医療院",d)
  new_by_date[d]=records
  print("550_REFERENCE_PASS",d,quality["rows"],"rows")
 # Preserve only concordance QA counts. Never extract a "converted" subset.
 comparisons=[]
 for od,nd in (("2023-06-30","2024-06-30"),("2023-12-31","2024-06-30"),
               ("2023-12-31","2024-12-31"),("2024-06-30","2024-06-30"),
               ("2024-12-31","2024-12-31")):
  if od not in old_by_date or nd not in new_by_date:continue
  old={r["事業所番号"].strip():r for r in old_by_date[od] if r["事業所番号"].strip()}
  new={r["事業所番号"].strip():r for r in new_by_date[nd] if r["事業所番号"].strip()}
  keys=set(old)&set(new)
  name_same=sum(old[k]["事業所名"]==new[k]["事業所名"] for k in keys)
  address_same=sum(old[k]["住所"]==new[k]["住所"] for k in keys)
  corp_same=sum(bool(old[k]["法人番号"].strip()) and old[k]["法人番号"]==new[k]["法人番号"] for k in keys)
  comparisons.append({
   "old_service":"530","old_source_date":od,"new_service":"550","new_source_date":nd,
   "same_exact_facility_id_in_both_service_publications":len(keys),
   "of_same_id_exact_name_text_match":name_same,
   "of_same_id_exact_address_text_match":address_same,
   "of_same_id_exact_nonblank_corporate_number_match":corp_same,
   "old_id_rows_count":len(old),"new_id_rows_count":len(new),
   "interpretation":"IDENTIFIER_COOCCURRENCE_ONLY_NOT_CONVERSION_NOT_PATIENT_TRANSFER_NOT_BED_TRANSFER",
   "individual_facility_ids_published_in_QA_report":False,
  })
  print("CROSS_SERVICE_KEY_COOCCURRENCE_QA",od,nd,len(keys),"text_id_overlap_not_conversions")
 now=datetime.now(JST).isoformat(timespec="seconds")
 report={
  "schema":"A04_MHLW_SERVICE_530_550_PUBLIC_SOURCE_ID_QA_V1",
  "recorded_at_jst":now,"source_registry":INDEX,"legal_termination_notice":NOTICE,
  "old_service_terminated_effective":"2024-03-31",
  "sources":SOURCE_REPORT,
  "checked_550_source_manifest":str(new_meta_path.relative_to(ROOT)),
  "cross_service_id_cooccurrence_qa":comparisons,
  "required_530_historical_download_gate":"PASS" if required_ok else "HOLD",
  "post_abolition_service_530_export_interpretation":"DATA_PUBLICATION_DOES_NOT_ESTABLISH_LEGAL_SERVICE_CONTINUATION",
  "no_facility_conversion_event_classification":True,
  "no_opening_or_closure_counts":True,"no_bed_or_patient_flow":True,
  "no_missing_data_imputation":True,"no_statistical_analysis":True,
  "raw_distribution_files_retained_in_workflow_artifact":True,
 }
 OUT.parent.mkdir(parents=True,exist_ok=True)
 OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 (ART/"530_550_source_key_gate.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print("SOURCE_GATE",report["required_530_historical_download_gate"],"JST",now)
 return 0 if required_ok else 1
if __name__=="__main__":raise SystemExit(main())
