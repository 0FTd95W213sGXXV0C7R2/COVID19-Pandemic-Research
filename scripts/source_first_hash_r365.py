import json,subprocess,hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_evidence_r360 import ROOT,verify,PREFIX
def main():
 d=json.loads((ROOT/"data/audits/source_first/r364_historical_hashes.json").read_bytes())
 rev=d["snapshot"]; base="https://github.com"+PREFIX+rev+"/"
 pairs={(r["path"],r["expected_sha256"]) for r in d["references"]}
 results=[]
 for path,h in sorted(pairs):
  v=verify(base+path,h)
  results.append({"path":path,"expected_sha256":h,**v})
 doc=next(r for r in results if r["path"].startswith("docs/"))
 assert verify(base+doc["path"],"0"*64)["status"]=="HOLD_HASH_MISMATCH"
 assert verify(base+"docs/../"+doc["path"],doc["expected_sha256"])["status"]=="HOLD_UNPINNED_OR_PATH"
 assert verify(base+"docs/%2e%2e/"+doc["path"],doc["expected_sha256"])["status"]=="HOLD_UNPINNED_OR_PATH"
 assert verify(base+"scripts/source_first_evidence_r360.py")["status"]=="HOLD_UNPINNED_OR_PATH"
 out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"snapshot":rev,"unique_total":len(results),"unique_verified":sum(r["status"]=="VERIFIED_BYTES" for r in results),"references_total":len(d["references"]),"references_verified":sum(next(v["status"] for v in results if v["path"]==r["path"] and v["expected_sha256"]==r["expected_sha256"])=="VERIFIED_BYTES" for r in d["references"]),"results":results,"regression_checks":4,"full_condition_passes":0,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r365_hash_completion.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
