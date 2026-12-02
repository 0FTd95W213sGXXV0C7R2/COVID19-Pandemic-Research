#!/usr/bin/env python3
"""Exact-source-row persistence and source ID quality for MHLW service 530.

Counts published record overlap ONLY, not continued authorization, closure,
opening, conversion of institution or beds or any longitudinal study outcome.
"""
import csv,hashlib,json
from pathlib import Path
from datetime import datetime,timedelta,timezone
ROOT=Path(__file__).resolve().parents[2]
META=ROOT/"data/metadata/a04/a04_530_550_cross_service_source_identifier_gate_20261202.json"
OUT=ROOT/"data/metadata/a04/a04_530_legacy_publication_row_persistence_20261202.json"
DATES=("2023-06-30","2023-12-31","2024-06-30","2024-12-31")
JST=timezone(timedelta(hours=9))
def require(condition,reason):
 if not condition:raise AssertionError(reason)
def read(date,meta):
 item=next((e for e in meta["sources"] if e["source_date_as_published"]==date),None)
 require(item is not None and item.get("status")=="PASS",date+": source not acquired")
 path=ROOT/item["transcoded_path"];data=path.read_bytes()
 require(hashlib.sha256(data).hexdigest()==item["transcoded_sha256"],date+": CSV SHA mismatch")
 with path.open(encoding="utf-8",newline="") as h:
  reader=csv.DictReader(h);cols=reader.fieldnames or [];rows=list(reader)
 require(cols==item["original_headers"],date+": schema mismatch")
 require(len(rows)==item["rows"],date+": source row count mismatch")
 require(all(r["サービスの種類"]=="介護療養型医療施設" for r in rows),date+": service label incorrect")
 require(all(r["No"]==r["事業所番号"] for r in rows),date+": No not equal to facility ID")
 ids=[r["事業所番号"].strip() for r in rows]
 require(all(ids) and len(set(ids))==len(ids),date+": ID missing or duplicated")
 return cols,{r["事業所番号"]:r for r in rows}
def main():
 base=json.loads(META.read_text(encoding="utf-8"))
 by={}
 for d in DATES:
  headers,items=read(d,base);by[d]=items
  print("530_ARCHIVE_QA_PASS",d,len(items),"records",len(headers),"columns")
 rows=[]
 for left,right in zip(DATES,DATES[1:]):
  a,b=by[left],by[right];common=set(a)&set(b)
  all_col=[k for k in a[next(iter(a))]]
  detail={
   "previous_published_snapshot":left,
   "later_published_snapshot":right,
   "previous_source_published_rows":len(a),
   "later_source_published_rows":len(b),
   "same_exact_service_530_business_identifier_in_both_sources":len(common),
   "later_source_rows_with_id_also_present_in_previous":len(common),
   "later_source_rows_not_present_by_same_id_in_previous":len(set(b)-set(a)),
   "of_shared_id_full_24_column_rows_exactly_equal":
    sum(all(a[k][col]==b[k][col] for col in all_col) for k in common),
   "of_shared_id_name_exact_equal":sum(a[k]["事業所名"]==b[k]["事業所名"] for k in common),
   "of_shared_id_address_exact_equal":sum(a[k]["住所"]==b[k]["住所"] for k in common),
   "of_shared_id_corporate_number_exact_equal_including_blank":
    sum(a[k]["法人番号"]==b[k]["法人番号"] for k in common),
   "of_shared_id_phone_exact_equal":sum(a[k]["電話番号"]==b[k]["電話番号"] for k in common),
   "of_shared_id_capacity_cell_exact_equal":sum(a[k]["定員"]==b[k]["定員"] for k in common),
   "comparison_is":"SOURCE_RECORD_CARRYOVER_QA_NOT_LEGAL_SERVICE_OPERATION_OR_CONVERSION",
  }
  rows.append(detail)
  print("530_PUBLIC_ROW_PERSISTENCE_PASS",left,right,"shared_IDs",len(common),
        "all_cells_identical",detail["of_shared_id_full_24_column_rows_exactly_equal"])
 result={
  "schema":"A04_MHLW_530_CROSS_SNAPSHOT_ROW_PERSISTENCE_SOURCE_QA_V1",
  "recorded_at_jst":datetime.now(JST).isoformat(timespec="seconds"),
  "source_index":base["source_registry"],
  "source_gate":str(META.relative_to(ROOT)),
  "all_4_source_hashes_and_headers_verified":True,
  "published_records_per_observation_date":{d:len(by[d]) for d in DATES},
  "consecutive_snapshots_source_id_and_full_row_comparison":rows,
  "legal_abolition_effective_2024_03_31":"YES_DOCUMENTED_SEPARATELY",
  "post_abolition_530_rows_are_NOT_proof_of_active_legacy_facilities":True,
  "later_snapshot_missing_IDs_are_NOT_verified_closures_or_conversions":True,
  "reason_for_post_abolition_publication":"UNKNOWN_NOT_IN_SOURCE",
  "no_facility_linkage_claim_to_new_550":True,
  "no_changes_or_flows_estimated":True,
  "no_missing_data_imputation":True,
  "no_statistical_analysis":True,
 }
 OUT.parent.mkdir(parents=True,exist_ok=True)
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print("GATE_PASS_SOURCE_RECORD_PERSISTENCE_ONLY",result["recorded_at_jst"])
if __name__=="__main__":main()
