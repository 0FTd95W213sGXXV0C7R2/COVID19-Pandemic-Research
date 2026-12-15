import json,subprocess,collections,re
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_evidence_r360 import ROOT,verify,PREFIX
from source_first_schema_r363 import inspect
def main():
 m=json.loads((ROOT/"data/audits/source_first/r361_evidence_manifest.json").read_bytes())
 rev=m["snapshot_commit"]; base="https://github.com"+PREFIX+rev+"/"
 cache={}; refs=[]; formats={}
 def check(path,h):
  key=(path,h)
  if key not in cache:cache[key]=verify(base+path,h)
  return cache[key]["status"]
 seen=set()
 for item in m["items"]:
  for e in item["candidates"]:
   if e["url"] in seen:continue
   seen.add(e["url"])
   if verify(e["url"],e.get("sha256"))["status"]!="VERIFIED_BYTES":continue
   try:d=json.loads(subprocess.check_output(["git","cat-file","blob",e["commit"]+":"+e["path"]],cwd=ROOT))
   except (ValueError,UnicodeError):continue
   if not isinstance(d,dict):continue
   if e["path"].endswith("REGISTER_QA_R192_20261208.json"):
    formats[e["path"]]="CONDITION_HASH_LEDGER"
    for row in d["records"]:
     for c in row["conditions"]:
      for path,h in c.get("evidence_sha256",{}).items():
       refs.append({"item":row["id"],"condition":c["id"],"prior_decision":c["decision"],"path":path,"expected_sha256":h,"status":check(path,h),"basis":e["url"]})
   elif isinstance(d.get("official_responses"),list):
    formats[e["path"]]="ACQUISITION_RECEIPTS"
    for r in d["official_responses"]:
     a=r.get("archive")
     if not isinstance(a,dict) or not a.get("path") or not r.get("sha256"):continue
     for item_id in r.get("ids",[]):
      refs.append({"item":item_id,"condition":6,"path":a["path"],"expected_sha256":r["sha256"],"status":check(a["path"],r["sha256"]),"basis":e["url"],"retrieved_at_jst":r.get("retrieved_at_jst")})
   elif "match" in d and "matched" not in d:
    status,_=inspect({**d,"matched":d["match"]})
    if status=="COUNT_SCHEMA":formats[e["path"]]="MATCH_ALIAS_COUNTS"
 result={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"snapshot":rev,"formats":formats,"references":refs,"unique_hash_checks":len(cache),"unique_status_counts":dict(collections.Counter(v["status"] for v in cache.values())),"reference_status_counts":dict(collections.Counter(r["status"] for r in refs)),"full_condition_passes":0,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r364_historical_hashes.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
