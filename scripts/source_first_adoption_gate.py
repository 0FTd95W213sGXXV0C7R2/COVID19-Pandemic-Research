import json
from source_first_approval import item_approval
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
def decision(conditions, evidence, authorized):
 if set(conditions)!=set(range(1,8)) or any(conditions[i]!="PASS" for i in range(1,8)):return "HOLD_QA"
 if not evidence:return "HOLD_EVIDENCE"
 if not authorized:return "HOLD_AUTHORIZATION"
 return "ELIGIBLE_FOR_ADOPTION"
def main():
 ledger=json.loads((ROOT/"data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json").read_text())
 gate=json.loads((ROOT/"data/audits/source_first/research_gate.json").read_text())
 results=[]
 for x in ledger["items"]:
  conditions={c["id"]:c["status"] for c in x["conditions"]}
  # Inherited and bounded statuses are not newly certified by this program.
  authenticity=item_approval(ROOT,x,datetime.now(ZoneInfo("Asia/Tokyo")))
  d=decision(conditions,bool(x.get("source_first_verified_evidence")),authenticity=="AUTHENTIC_SIGNATURE")
  results.append({"id":x["id"],"existing_qa":x["item_qa"],"approval_authenticity":authenticity,"decision":d,"formal_adoption":x["formal_adoption"],"analysis_permission":False})
 assert len(results)==109 and len({x["id"] for x in results})==109
 assert all(not x["analysis_permission"] for x in results)
 good={i:"PASS" for i in range(1,8)}
 assert decision(good,True,True)=="ELIGIBLE_FOR_ADOPTION"
 assert decision(good,True,False)=="HOLD_AUTHORIZATION"
 assert decision(good,False,True)=="HOLD_EVIDENCE"
 for i in good:
  for status in ("HOLD","PASS_BOUNDED","PASS_INHERITED"):
   assert decision({**good,i:status},True,True)=="HOLD_QA"
 assert decision({i:"PASS" for i in range(1,7)},True,True)=="HOLD_QA"
 test=json.loads((ROOT/"data/audits/source_first/register_update_test.json").read_text())
 assert test["repeat_idempotent"],"expected idempotent repeat"
 out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"results":results,"synthetic_tests":25,"register_repeat_idempotent":True,"formal_adoption_mutated":False,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/adoption_gate.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
