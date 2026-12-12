#!/usr/bin/env python3
"""Repository-local bulk evidence reconciliation. Never auto-promote unresolved QA."""
import csv, datetime, hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
OUTPUT=ROOT/"data/audits/QA_EVIDENCE_BULK_RECONCILIATION_20261213.json"
def iso_jst():
 return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def digest(data):
 return hashlib.sha256(data).hexdigest()
def main():
 raw=BASE.read_bytes()
 source=json.loads(raw)
 items=source["items"]
 register=ROOT/"data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
 with register.open(encoding="utf-8-sig",newline="") as f:
  rows=list(csv.DictReader(f))
 by_id={row["変数ID"]:row for row in rows}
 assert len(items)==len(by_id)==109 and len(set(i["id"] for i in items))==109
 assert {i["id"] for i in items}==set(by_id)
 ledger=[]
 path_status={}
 for item in items:
  paths=list(dict.fromkeys(item.get("integrated_candidate_evidence",item.get("evidence",[]))))
  for p in paths:
   if p in path_status:continue
   if p.startswith("/") or ".." in Path(p).parts or not p.startswith(("data/","docs/")):
    path_status[p]={"status":"INVALID_PATH"}
    continue
   target=ROOT/p
   if not target.is_file():
    path_status[p]={"status":"MISSING"}
    continue
   b=target.read_bytes()
   res={"status":"EXISTS","sha256":digest(b),"bytes":len(b)}
   if target.suffix==".json":
    try:
     obj=json.loads(b)
     res["status"]="VALID_JSON"
     res["object_type"]=type(obj).__name__
     res["declared_qa"]=str(obj.get("item_qa",obj.get("qa_status",obj.get("status",""))))[:120] if isinstance(obj,dict) else ""
    except (ValueError,UnicodeDecodeError) as exc:
     res["status"]="INVALID_JSON"
     res["error"]=type(exc).__name__
   if target.suffix==".jsonl":
    try:
     records=[json.loads(line) for line in b.splitlines() if line.strip()]
     res["status"]="VALID_JSONL"
     res["parsed_records"]=len(records)
    except (ValueError,UnicodeDecodeError) as exc:
     res["status"]="INVALID_JSONL"
     res["error"]=type(exc).__name__
   path_status[p]=res
 for item in items:
  paths=list(dict.fromkeys(item.get("integrated_candidate_evidence",item.get("evidence",[]))))
  available=[p for p in paths if path_status[p]["status"] in ("EXISTS","VALID_JSON","VALID_JSONL")]
  missing=[p for p in paths if path_status[p]["status"] not in ("EXISTS","VALID_JSON","VALID_JSONL")]
  qa=item["item_qa"]
  gaps=[{"condition":c["id"],"status":c["status"],"reason":c.get("reason","")} for c in item["conditions"] if c["status"] not in ("PASS","PASS_INHERITED")]
  assert len(item["conditions"])==7
  assert (qa=="PASS")== (len(gaps)==0),"QA / seven conditions mismatch: "+item["id"]
  ledger.append({"id":item["id"],"title":item.get("title"),"qa":qa,
     "formal_adoption":"ADOPTED" if qa=="PASS" else "NOT_ADOPTED",
     "evidence_paths":paths,"verified_present_paths":available,"missing_paths":missing,
     "remaining_qa_conditions":gaps,"remaining_scope":item.get("remaining"),
     "official_source_urls_count":len(item.get("source_urls",[])),
     "register_scope":by_id[item["id"]].get("統合対象範囲",""),
     "decision":"RETAIN_PASS_AND_ADOPT" if qa=="PASS" else "HOLD_UNTIL_SEVEN_CONDITIONS_SOURCE_VERIFIED"})
 counts={key:sum(i["qa"]==key for i in ledger) for key in ("PASS","HOLD")}
 report={"recorded_at_jst":iso_jst(),"source_qa_sha256":digest(raw),
  "register_sha256":digest(register.read_bytes()),"items":ledger,
  "summary":{"items":len(items),"qa":counts,"formal_adopted":counts["PASS"],
   "unique_evidence_paths":len(path_status),
   "present":sum(x["status"] in ("EXISTS","VALID_JSON","VALID_JSONL") for x in path_status.values()),
   "missing_or_invalid":{k:v for k,v in path_status.items() if v["status"] not in ("EXISTS","VALID_JSON","VALID_JSONL")},
   "verified_json":sum(x["status"]=="VALID_JSON" for x in path_status.values()),
   "verified_jsonl":sum(x["status"]=="VALID_JSONL" for x in path_status.values())},
  "files":path_status,
  "limitations":["Content validation establishes file presence, JSON parseability and cryptographic hashes; does NOT verify stated source values, dates, unit, scope or provenance.",
                 "No QA promotion for HOLD; existing QA PASS retained and user-authorized adoption applied.",
                 "Manual or independent official-source audit required before resolving the documented seven QA conditions.",
                 "Analysis is NOT_RUN."]}
 OUTPUT.parent.mkdir(parents=True,exist_ok=True)
 OUTPUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report["summary"],ensure_ascii=False))
 assert len(ledger)==109 and sum(counts.values())==109
 return report
if __name__=="__main__":
 main()
