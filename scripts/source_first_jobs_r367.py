import json,collections,subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_evidence_r360 import ROOT,verify,PREFIX
def main():
 m=json.loads((ROOT/"data/audits/source_first/r366_condition_matrix.json").read_bytes())
 jobs={}; blocked=[]
 for item in m["items"]:
  for c in item["conditions"]:
   key=[item["id"],c["id"]]
   if not c["references"]:
    blocked.append({"condition":key,"reason":"NO_EXPECTED_HASH_REFERENCE"})
    continue
   for r in c["references"]:
    k=(r["path"],r["expected_sha256"])
    if k not in jobs:jobs[k]={"path":k[0],"sha256":k[1],"conditions":[]}
    if key not in jobs[k]["conditions"]:jobs[k]["conditions"].append(key)
 results=[]
 for j in jobs.values():
  url="https://github.com"+PREFIX+m["snapshot"]+"/"+j["path"]
  results.append({**j,"operation":"VERIFY_SAVED_EVIDENCE","result":verify(url,j["sha256"])})
 assert len(blocked)==m["condition_counts"]["NO_HISTORICAL_REFERENCE"]
 assert len({tuple(k) for j in results for k in j["conditions"]})+len(blocked)==763
 out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"snapshot":m["snapshot"],"executed_jobs":results,"blocked_conditions":blocked,"job_counts":dict(collections.Counter(j["result"]["status"] for j in results)),"new_original_acquisitions":0,"full_condition_passes":0,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r367_jobs.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
