import json,hashlib,subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_evidence_r360 import ROOT,verify
def main():
 m=json.loads((ROOT/"data/audits/source_first/r361_evidence_manifest.json").read_bytes())
 cache={}; out=[]
 for item in m["items"]:
  for e in item["candidates"]:
   if "sha256" not in e:continue
   if e["url"] not in cache:
    v=verify(e["url"],e["sha256"])
    assert v["status"]=="VERIFIED_BYTES"
    cache[e["url"]]=v
  if item["id"]!="C01-12":continue
  e=next(x for x in item["candidates"] if x.get("path","").endswith("38_C01_12_2024_PREFECTURE_RESULT.json"))
  d=json.loads(subprocess.check_output(["git","cat-file","blob",e["commit"]+":"+e["path"]],cwd=ROOT))
  assert d["N"]==d["k"]==d["matched"]==288 and d["mismatch"]==d["indeterminate"]==0 and d["HOLD"] is True
  assert len(d["rows"])==48 and len({r["code"] for r in d["rows"]})==48
  assert all(len(r["matching"])==6 and all(x is True for x in r["matching"]) for r in d["rows"])
  for n,detail in [(2,d["frame"]),(3,{"stages":d["schoolStages"],"units":d["units"]}),(4,d["source"]),(6,{"audit":e["url"],"sha256":e["sha256"]})]:
   out.append({"item_id":item["id"],"condition":n,"status":"BOUNDED_EVIDENCE_ONLY","detail":detail,"evidence":e["url"]})
 result={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"snapshot_commit":m["snapshot_commit"],"rechecked_candidate_count":len(cache),"hash_basis":"prior manifest observation, not original acquisition hash","bounded_mappings":out,"reused_audit_cells":288,"new_original_comparisons":0,"full_condition_passes":0,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r362_condition_evidence.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
