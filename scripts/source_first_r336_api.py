#!/usr/bin/env python3
"""R336: reproducible extraction and structural QA of saved JPSRE/e-Stat JSON receipts.

IMPORTANT: JSON bundles are *saved plugin response wrappers*, not necessarily upstream
raw HTTP response bytes. Validate the wrapper byte hash and API page structure,
but never assert original upstream-byte SHA verification from these wrappers.
"""
import argparse
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]

def canonical_key(table_id, value):
    return (str(table_id),tuple(sorted((k,str(v)) for k,v in value.items() if k.startswith("@") and k!="@unit")))

def typed(raw):
    if raw is None:
        return None,"NULL"
    s=str(raw)
    if s in {"","-","…","...","***","X","x"}:
        return None,"SUPPRESSED_OR_MISSING"
    try:
        v=Decimal(s)
    except InvalidOperation:
        return None,"NON_NUMERIC"
    if not v.is_finite():
        return None,"NON_FINITE"
    return str(v),"NUMERIC"

def main(config):
    cfg=json.loads((ROOT/config).read_text(encoding="utf-8"))
    items=cfg["source_items"]
    output=ROOT/cfg["output"]
    audit=ROOT/cfg["audit"]
    output.parent.mkdir(parents=True,exist_ok=True)
    audit.parent.mkdir(parents=True,exist_ok=True)
    seen=set()
    reports=[]
    states=Counter()
    temp=output.with_suffix(output.suffix+".tmp")
    try:
        with temp.open("w",encoding="utf-8") as dest:
            for source in items:
                path=ROOT/source["path"]
                raw=path.read_bytes()
                wrapper_sha=hashlib.sha256(raw).hexdigest()
                wrapper=json.loads(raw.decode("utf-8"))
                for key in source["keys"]:
                    item=wrapper[key]
                    prov=item["provenance"]
                    response=item["data"]["GET_STATS_DATA"]
                    status=int(response["RESULT"]["STATUS"])
                    upstream_status=int(prov["upstreamStatus"])
                    if prov["operation"]!="getStatsData" or status!=0 or upstream_status!=0:
                        raise ValueError("API response not successful: "+str((path,key)))
                    data=response["STATISTICAL_DATA"]
                    values=data["DATA_INF"]["VALUE"]
                    if isinstance(values,dict):
                        values=[values]
                    if not isinstance(values,list):
                        raise ValueError("VALUE array missing")
                    page=prov.get("pagination") or {}
                    start,end,total=(int(page.get(k,-1)) for k in ("FROM_NUMBER","TO_NUMBER","TOTAL_NUMBER"))
                    page_audit=item.get("pageAudit") or {}
                    if start!=1 or end!=len(values) or total!=len(values) or not page_audit.get("complete") or page_audit.get("rows")!=len(values):
                        raise ValueError("incomplete API response/page: "+str((path,key,start,end,total,len(values))))
                    table_id=str(data["TABLE_INF"]["@id"])
                    numeric=0
                    missing=0
                    for pos,value in enumerate(values,start=1):
                        if not isinstance(value,dict) or "$" not in value:
                            raise ValueError("VALUE payload invalid")
                        coord=canonical_key(table_id,value)
                        if coord in seen:
                            raise ValueError("duplicate full source coordinates: "+str((path,key,pos)))
                        seen.add(coord)
                        raw_val=value["$"]
                        number,state=typed(raw_val)
                        states[state]+=1
                        numeric+=int(state=="NUMERIC")
                        missing+=int(state!="NUMERIC")
                        record={"source_bundle":source["path"],"source_bundle_sha256":wrapper_sha,
                                "source_section":key,"table_id":table_id,"source_position":pos,
                                "coordinates":{k:v for k,v in value.items() if k.startswith("@")},
                                "raw_value":raw_val,"numeric_value":number,"value_state":state,
                                "source_api_sha256_claim_unverified":prov.get("apiResponseSha256"),
                                "research_status":"NOT_ADOPTED"}
                        dest.write(json.dumps(record,ensure_ascii=False,separators=(",",":"))+"\n")
                    reports.append({"path":source["path"],"receipt":key,"table_id":table_id,
                                   "bundle_sha256":wrapper_sha,"api_sha256_claim":prov.get("apiResponseSha256"),
                                   "raw_http_sha_independently_verified":False,
                                   "rows":len(values),"numeric":numeric,"non_numeric":missing,
                                   "page_complete":True,"duplicates":0})
        temp.replace(output)
    finally:
        if temp.exists():temp.unlink()
    if len(reports)!=sum(len(x["keys"]) for x in items):
        raise ValueError("missing response")
    audit_json={"schema":"saved_api_wrapper_validation_v1","recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
        "receipts":len(reports),"rows":sum(x["rows"] for x in reports),"numeric_rows":states["NUMERIC"],
        "non_numeric_rows":sum(v for k,v in states.items() if k!="NUMERIC"),
        "value_states":dict(states),"duplicate_coordinates":0,"incomplete_pages":0,"network_requests":0,
        "results":reports,"output":cfg["output"],"output_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
        "technical":"PASS_FOR_WRAPPER_STRUCTURE_ONLY","original_upstream_http_bytes":"NOT_ARCHIVED_IN_THIS_BUNDLE",
        "research_qa":"HOLD","semantic_validation":"NOT_PERFORMED"}
    audit.write_text(json.dumps(audit_json,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in audit_json.items() if k!="results"},ensure_ascii=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("config",type=Path)
    main(p.parse_args().config)
