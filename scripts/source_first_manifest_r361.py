import json,hashlib,subprocess,collections
from source_first_evidence_r360 import ROOT,verify,PREFIX
from datetime import datetime
from zoneinfo import ZoneInfo
def main():
 ledger=ROOT/"data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
 raw=ledger.read_bytes(); items=json.loads(raw)["items"]
 rev=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
 cache={}; out=[]
 for item in items:
  candidates=[]
  for path in dict.fromkeys(item.get("evidence",[])):
   if not isinstance(path,str) or not path.startswith("data/"):continue
   if path not in cache:
    url="https://github.com"+PREFIX+rev+"/"+path
    cache[path]={"url":url,**verify(url)}
   candidates.append(cache[path])
  conditions=[{"id":c["id"],"criterion":c["criterion"],"existing_status":c["status"],"reason":c["reason"],"candidate_evidence_paths":[x["path"] for x in candidates if "path" in x],"validated_evidence":[],"decision":"HOLD_MAPPING"} for c in item["conditions"]]
  assert len(conditions)==7 and {c["id"] for c in conditions}==set(range(1,8))
  out.append({"id":item["id"],"existing_qa":item["item_qa"],"candidates":candidates,"conditions":conditions})
 assert len(out)==len({x["id"] for x in out})==109
 assert sum(len(x["conditions"]) for x in out)==763
 counts=collections.Counter(x["status"] for x in cache.values())
 result={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"snapshot_commit":rev,"ledger_sha256":hashlib.sha256(raw).hexdigest(),"unique_candidate_counts":dict(counts),"items":out,"condition_count":763,"validated_condition_count":0,"formal_adoption_mutated":False,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r361_evidence_manifest.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
