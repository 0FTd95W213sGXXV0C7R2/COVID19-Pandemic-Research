#!/usr/bin/env python3
"""Audit all 109 item evidence graphs, source receipts, and reproducible R414 original-value joins.
A reported technical or subset PASS is NOT whole-item research QA PASS.
"""
import collections
import csv
import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AUD=ROOT/"data/audits"
LEDGER=AUD/"CODEX_ISSUE20_QA_ADOPTION_109.json"
PREV=AUD/"QA_EVIDENCE_BULK_RECONCILIATION_20261213.json"
OUTPUT=AUD/"QA_SOURCE_SCOPE_RECONCILIATION_20261213.json"
PASSED={"PASS","PASS_INHERITED"}
HASH=re.compile(r"^[0-9a-fA-F]{64}$")
def clock():
 return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def filehash(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def validpath(s):
 if not isinstance(s,str) or not s or s.startswith(("/", "http:","https:")):return None
 p=Path(s)
 if p.is_absolute() or ".." in p.parts:return None
 q=(ROOT/p).resolve()
 if ROOT not in q.parents:return None
 return q
def check_receipt(obj,ref,audit_path):
 """Only a source path paired *in the same object* with explicit SHA256 is independently testable."""
 found=[]
 stack=[(obj,0)]
 while stack:
  node,depth=stack.pop()
  if depth>13:continue
  if isinstance(node,dict):
   p=node.get("path") or node.get("raw_path") or node.get("source_path") or node.get("file_path")
   # The sha256 field must refer to this path; do not reinterpret Git blob SHA or API wrapper SHA.
   val=node.get("sha256")
   if isinstance(p,str) and isinstance(val,str) and HASH.fullmatch(val):
    qp=validpath(p)
    if qp is not None and p.startswith("data/"):
     git_blob_state=None
     if qp.is_file():
      actual=ref.setdefault(p,filehash(qp))
      state="MATCH" if actual.lower()==val.lower() else "MISMATCH"
      # Prior audits of JPSRE responses record an upstream response hash beside the
      # Git blob of the wrapper file. Those are different byte streams.
      expected_blob=node.get("blob")
      if state=="MISMATCH" and isinstance(expected_blob,str) and len(expected_blob)==40:
       raw=qp.read_bytes()
       git_blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
       try:wrapper=json.loads(raw)
       except (ValueError,UnicodeError):wrapper={}
       provenance=wrapper.get("provenance",{}) if isinstance(wrapper,dict) else {}
       marker=provenance.get("apiResponseSha256") or provenance.get("sha256")
       if git_blob==expected_blob and marker==val:
        state="GIT_WRAPPER_BLOB_MATCH_UPSTREAM_HASH_UNVERIFIED"
        git_blob_state="MATCH"
      if state=="MISMATCH" and p.endswith("/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"):
       state="REGISTER_RECORDED_SHA_DIFFERS_FROM_CURRENT_VERSION"
     else:actual=None;state="MISSING"
     found.append({"path":p,"expected":val,"actual":actual,"result":state,"evidence":audit_path,"git_blob_verification":git_blob_state})
   for v in node.values():
    if isinstance(v,(dict,list)):stack.append((v,depth+1))
  elif isinstance(node,list):
   for v in node:
    if isinstance(v,(dict,list)):stack.append((v,depth+1))
 return found
def r414_fullcheck():
 monthly=ROOT/"data/provisional/source_first/r414_h01_2_allcause_monthly_2017_2024.csv"
 annuals={y:ROOT/f"data/provisional/source_first/{'r407' if y in (2017,2018,2023,2024) else 'r409'}_h01_2_{y}.csv" for y in range(2017,2025)}
 if not monthly.exists() or any(not p.exists() for p in annuals.values()):
  return {"status":"MISSING_INPUT","inputs":[str(monthly.relative_to(ROOT))]+[str(p.relative_to(ROOT)) for p in annuals.values()]}
 with monthly.open(newline="",encoding="utf-8") as f:rows=list(csv.DictReader(f))
 if len(rows)!=14976:return {"status":"WRONG_NUMBER_ROWS","observed":len(rows)}
 month_values={};duplicate=0
 for row in rows:
  k=(int(row["year"]),row["area_code"],row["sex_code"],row["month_code"],row["cause_code"],row["age_code"])
  if k in month_values:duplicate+=1
  try:month_values[k]=int(row["raw_value"])
  except ValueError:return {"status":"NONINTEGER","key":str(k)}
 errors=[];sex={"00100":("00110","00120")}
 years=set(k[0] for k in month_values)
 areas=set(k[1] for k in month_values)
 for y in sorted(years):
  for area in sorted(areas):
   for sx in ("00100","00110","00120"):
    annual=month_values.get((y,area,sx,"00100","00000","00100"))
    months=[month_values.get((y,area,sx,f"{m:03d}"+ "0","00000","00100")) for m in []]
    # e-Stat monthly time codes are 00110 ... 00220 (12 successive codes).
    month_codes=[f"{110+10*m:05d}" for m in range(12)]
    vals=[month_values.get((y,area,sx,m,"00000","00100")) for m in month_codes]
    if annual is None or any(v is None for v in vals) or sum(vals)!=annual:
     errors.append({"kind":"MONTH_SUM","key":[y,area,sx],"annual":annual,"months":vals})
    for mc in ["00100"]+month_codes:
     if sx=="00100":
      t=month_values.get((y,area,"00100",mc,"00000","00100"))
      a=month_values.get((y,area,"00110",mc,"00000","00100"))
      b=month_values.get((y,area,"00120",mc,"00000","00100"))
      if None in (t,a,b) or t!=a+b:errors.append({"kind":"SEX_SUM","key":[y,area,mc],"values":[t,a,b]})
 # Original-value comparison with 8 independently archived regional annual sheets.
 sxmap={"total":"00100","male":"00110","female":"00120"}
 cross=0;missing=[];mismatch=[];duplicates_annual=0
 for y,p in annuals.items():
  seen=set()
  with p.open(encoding="utf-8",newline="") as f:
   for row in csv.DictReader(f):
    if (row.get("cause_code") or row.get("cause")) not in ("TOTAL","ALL"):continue
    sx=sxmap.get(row["sex"])
    if not sx:continue
    area=(row.get("prefecture_code") or row.get("prefecture")).zfill(2)+"000"
    k=(y,area,sx,"00100","00000","00100")
    if k in seen:duplicates_annual+=1
    seen.add(k)
    try:raw=int(row.get("numeric_value") or row.get("raw_value"))
    except (ValueError,TypeError):missing.append(str(k));continue
    v=month_values.get(k)
    if v is None:missing.append(str(k))
    elif v!=raw:mismatch.append({"key":k,"monthly":v,"annual_source":raw})
    else:cross+=1
 result={"status":"PASS_TECHNICAL_OBSERVED_SCOPE" if not (errors or missing or mismatch or duplicate or duplicates_annual) and cross==1128 else "HOLD_DISCREPANCY",
 "monthly_rows":len(rows),"duplicate_keys":duplicate,"unique_years":sorted(years),
 "annual_vs_12_months_checks":8*48*3,"sex_sum_checks":8*48*13,
 "annual_original_values_matched":cross,"annual_original_values_expected":1128,
 "missing_count":len(missing),"mismatch_count":len(mismatch),
 "monthly_or_sex_sum_errors":len(errors),"duplicates_annual":duplicates_annual,
 "first_errors":(errors+missing+mismatch)[:12],
 "inputs":{str(p.relative_to(ROOT)):filehash(p) for p in [monthly]+list(annuals.values())},
 "limitations":["These checks independently recompute existing saved regional annual vs monthly values, not new official upstream HTTP original bytes.",
 "Only all-cause and all-age 2017-2024, nationwide and 47 prefectures. No death-cause crosswalk or missing-symbol semantics verified.",
 "An observed-scope technical PASS must not promote H01-2 research QA."]}
 return result

def r265_direct_jsonl_check(reg):
 matrix_path=ROOT/"data/audits/R265_PRIORITY_109_DENOMINATOR_COMPATIBILITY_MATRIX.jsonl"
 witness_path=ROOT/"data/audits/R265_P01_20_POLICY_INTERVAL_POPULATION_177_JOIN_WITNESS.jsonl"
 with matrix_path.open(encoding="utf-8") as f:matrix=[json.loads(s) for s in f if s.strip()]
 with witness_path.open(encoding="utf-8") as f:witness=[json.loads(s) for s in f if s.strip()]
 ids=[r.get("item") for r in matrix]
 issues=[]
 if len(matrix)!=109 or len(set(ids))!=109 or set(ids)!=set(reg):issues.append("109_ITEM_MATRIX_ID_MISMATCH")
 for r in matrix:
  item=r.get("item")
  if item not in reg:continue
  if r.get("registered_granularity")!=reg[item]["粒度"]:issues.append(f"GRANULARITY:{item}")
  if r.get("registered_period")!=reg[item]["対象期間"]:issues.append(f"PERIOD:{item}")
 interval_ids=[r.get("interval_id") for r in witness]
 if len(witness)!=177 or len(set(interval_ids))!=177:issues.append("177_POLICY_INTERVAL_ID_MISMATCH")
 unverified_checks=0
 for r in witness:
  checks=r.get("checks",{})
  if not checks or not all(v is True for v in checks.values()):unverified_checks+=1
  if not str(r.get("population_as_of","")).startswith(str(r.get("population_reference_year",""))+"-10-01"):
   issues.append("REFERENCE_DATE_MISMATCH:"+str(r.get("interval_id")))
 result={"status":"PASS_SAVED_STRUCTURAL_ONLY" if not (issues or unverified_checks) else "HOLD_SAVED_STRUCTURAL_DISCREPANCY",
 "matrix_rows":len(matrix),"matrix_unique_items":len(set(ids)),
 "policy_rows":len(witness),"policy_unique_intervals":len(set(interval_ids)),
 "policy_saved_checks_not_all_true":unverified_checks,"discrepancy_count":len(issues),"first_issues":issues[:20],
 "input_sha256":{str(p.relative_to(ROOT)):filehash(p) for p in (matrix_path,witness_path)},
 "limitations":["Recomputes JSONL item IDs, register scope strings and existing policy/annual-population witness flags, not original official upstream data.",
 "Annual October-1 reference population is not day-of-policy exposed population; no automatic epidemiological denominator approval.",
 "The two formerly missing .json references must be corrected to the existing .jsonl paths."] }
 return result

def main():
 j=json.loads(LEDGER.read_bytes())
 prev=json.loads(PREV.read_bytes())
 with (ROOT/"data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv").open(encoding="utf-8-sig",newline="") as f:
  reg={r["変数ID"]:r for r in csv.DictReader(f)}
 assert len(j["items"])==len(reg)==109
 evidence=prev["files"]
 metadata={}
 sha_cache={}
 for p,v in evidence.items():
  q=validpath(p)
  if q and q.exists() and q.suffix==".json":
   try:metadata[p]=json.loads(q.read_bytes())
   except (ValueError,UnicodeError):pass
 receipts_by_path={}
 comparisons={}
 for p,obj in metadata.items():
  comparisons[p]=check_receipt(obj,sha_cache,p)
 peritem=[]
 discrepancy=collections.Counter()
 all_refs=[]
 for i in j["items"]:
  id=i["id"]
  itempaths=list(dict.fromkeys(i.get("integrated_candidate_evidence",i.get("evidence",[]))))
  known=[p for p in itempaths if p in metadata]
  matched_urls=[];declared_urls=set(i.get("source_urls") or [])
  for url in declared_urls:
   if url and url in (reg[id].get("ソースURL") or ""):matched_urls.append(url)
  checks=[r for p in known for r in comparisons[p]]
  exact=[r for r in checks if r["result"]=="MATCH"]
  mismatches=[r for r in checks if r["result"]!="MATCH"]
  for c in mismatches:discrepancy[c["result"]]+=1
  gaps=[dict(id=c["id"],status=c["status"],reason=c.get("reason","")) for c in i["conditions"] if c["status"] not in PASSED]
  assert len(i["conditions"])==7
  assert (i["item_qa"]=="PASS") == (not bool(gaps)), id
  # Reconcile mislabelled ".json" references without changing raw source or inventing a new file.
  recovery=[]
  for p in itempaths:
   if evidence.get(p,{}).get("status")=="MISSING":
    alt=p+"l" if p.endswith(".json") else None
    if alt and (ROOT/alt).is_file():
     recovery.append({"broken_reference":p,"actual_path":alt,"sha256":sha_cache.setdefault(alt,filehash(ROOT/alt))})
  claim_counts=collections.Counter()
  for p in known:
   obj=metadata[p]
   if isinstance(obj,dict):
    statuses=[obj.get(k) for k in ("qa","qa_item","item_qa","research_qa","status","result")]
    for s in statuses:
     if isinstance(s,str) and s.upper() in ("HOLD","PASS","TECHNICAL_PASS","SCOPE_TECHNICAL_PASS"):
      claim_counts[s.upper()]+=1
  row={"id":id,"title":i.get("title"),"qa":i["item_qa"],"formal_adoption":"ADOPTED" if i["item_qa"]=="PASS" else "NOT_ADOPTED",
   "evidence_paths":len(itempaths),"evidence_json_parsed":len(known),
   "register_scope":reg[id].get("統合対象範囲",""),"target_period":i.get("period",""),
   "target_granularity":i.get("granularity",""),"observed_scope":i.get("observed_scope",""),
   "source_url_exact_register_matches":len(matched_urls),"source_urls_in_qa":len(declared_urls),
   "direct_raw_sha256_receipt_matches":len(exact),"raw_sha256_receipt_unresolved":mismatches[:25],
   "evidence_status_claim_counts":dict(claim_counts),"reference_repairs":recovery,
   "remaining_conditions":gaps,"remaining":i.get("remaining",""),
   "decision":"RETAIN_ADOPTED" if not gaps else "HOLD_SCOPE_OR_SOURCE_GAPS",
   "note":"Official-source, full-target-coverage and definition verification not implied by existing audit JSON claims."}
  peritem.append(row)
  all_refs+=checks
 observed=r414_fullcheck()
 r265=r265_direct_jsonl_check(reg)
 res={"recorded_at_jst":clock(),"base_qa_blob_sha256":filehash(LEDGER),
  "evidence_inventory_blob_sha256":filehash(PREV),
  "items":peritem,"source_receipt_checks":all_refs,
  "specialized_independent_comparison":{"H01-2-R414-allcause":observed,"R265-policy-denominator":r265},
  "summary":{"items":109,"adopted":sum(x["qa"]=="PASS" for x in peritem),
   "hold":sum(x["qa"]=="HOLD" for x in peritem),
   "json_evidence_objects_parsed":len(metadata),
   "direct_path_sha256_receipts_checked":len(all_refs),
   "direct_sha256_matches":sum(x["result"]=="MATCH" for x in all_refs),
   "direct_sha256_unresolved":dict(discrepancy),
   "recovered_mislabelled_references":sum(len(x["reference_repairs"]) for x in peritem),
   "source_url_exact_register_matches":sum(x["source_url_exact_register_matches"] for x in peritem),
   "new_qa_promotions":0,
   "H01_2_monthly_annual_result":observed["status"],"R265_saved_denominator_result":r265["status"]},
  "limitations":["This is a complete automated inventory and explicit saved-source SHA/coordinate comparison of the available repository data, not a complete independently certified verification of all 109 scientific research scopes.",
 "A statement of PASS in an audit or its presence is not sufficient for whole-series QA. Seven conditions remain mandatory.",
 "URLs appearing both in the register and QA ledger are cross-references only, not independent proof the source supplies the required indicators.",
 "Unresolved item-level gaps remain HOLD, even if a technical comparison passes.",
 "The user approved adopting all QA PASS items, not weakening QA conditions. No analysis performed."]}
 OUTPUT.write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 assert len(peritem)==109 and res["summary"]["adopted"]+res["summary"]["hold"]==109
 print(json.dumps(res["summary"],ensure_ascii=False))
 return res
if __name__=="__main__":
 main()
