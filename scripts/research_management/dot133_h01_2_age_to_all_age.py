import collections,hashlib,json,re,pathlib,datetime
p=json.load(open("plan.json"))
def read(e):
 b=pathlib.Path(e["path"].split("/")[-1]).read_bytes()
 assert hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==e["sha"],e["path"]
 sha[e["path"]]=hashlib.sha256(b).hexdigest()
 return json.loads(b)
sha={}
meta=read(p["metadata"])["data"]["GET_META_INFO"]["METADATA_INF"]
assert meta["TABLE_INF"]["UPDATED_DATE"]=="2026-11-30"
ax={x["@id"]:x["CLASS"] if isinstance(x["CLASS"],list) else [x["CLASS"]] for x in meta["CLASS_INF"]["CLASS_OBJ"]}
codes=lambda name: {x["@code"] for x in ax[name]}
ages={x["@code"] for x in ax["cat01"] if x.get("@parentCode")=="00100"}
assert len(ages)==22 and "00450" in ages
sex=codes("cat02");month=codes("cat04");areas={f"{i:02d}000" for i in range(1,48)}
assert len(sex)==3 and len(month)==13 and areas<=codes("area")
def records(e):
 d=read(e); q=d["provenance"]
 assert q["parameters"]["statsDataId"]=="0003412077" and q["upstreamStatus"]==0
 if "VALUE" in d: return d["VALUE"],d.get("NOTE")
 d=d["data"]["GET_STATS_DATA"]
 assert d["PARAMETER"]["STATS_DATA_ID"]=="0003412077"
 s=d["STATISTICAL_DATA"]
 assert s["TABLE_INF"]["@id"]=="0003412077" and s["TABLE_INF"]["UPDATED_DATE"]=="2026-11-30"
 return s["DATA_INF"]["VALUE"],s["DATA_INF"]["NOTE"]
def key(r):
 assert (r["@tab"],r["@cat03"],r["@unit"],r["@time"])==("10100","00000","人","2017000000")
 k=(r["@area"],r["@cat02"],r["@cat04"])
 assert k[0] in areas and k[1] in sex and k[2] in month
 return k
def assure_note(n):
 assert n is not None and any(x["@char"]=="-" and x["$"]=="計数のない場合" for x in n)
a=collections.defaultdict(dict);sym=collections.Counter()
for e in p["age_files"]:
 rows,n=records(e);assure_note(n);assert len(rows)==858
 for r in rows:
  k=key(r);g=r["@cat01"];v=r["$"]
  assert g in ages and g not in a[k]
  assert v=="-" or re.fullmatch(r"[0-9]+",v)
  a[k][g]=v
  if v=="-":sym[g]+=1
t={}
for e in p["total_files"]:
 rows,n=records(e);assure_note(n)
 for r in rows:
  if r["@time"]!="2017000000" or r["@area"]=="00000":continue
  k=key(r);assert k not in t and r["@cat01"]=="00100" and re.fullmatch(r"[0-9]+",r["$"])
  t[k]=int(r["$"])
expected={(i,j,k) for i in areas for j in sex for k in month}
assert set(a)==set(t)==expected
out=[]
for k in sorted(expected):
 assert set(a[k])==ages
 raw=a[k];v=sum(int(x) for x in raw.values() if x!="-")
 out.append([*k,v,t[k],sum(x=="-" for x in raw.values()),v-t[k]])
r={"audit_id":p["id"],"start_jst":p["start_jst"],"finished_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"plan_commit":"0ba132f3056e6376c70e476fe2e1df7672c43e49","input_commit":p["input_commit"],"scope":p["scope"],"sources":{"official_metadata":"https://www.e-stat.go.jp/dbview?sid=0003412077","input_sha256":sha,"table_id":"0003412077","release":"2026-11-30","total_date_basis":"死亡月（年計と12か月）","same_table_distinct_slices":True},"n":len(out),"k":len(out),"sampling":"census, not random","fraction":1,"matching":sum(x[-1]==0 for x in out),"differing":sum(x[-1]!=0 for x in out),"indeterminate":0,"age_input_coordinates":sum(len(v) for v in a.values()),"dash_coordinates":sum(sym.values()),"age_categories":[x for x in ax["cat01"] if x["@code"] in ages],"fields":["prefecture","sex","death_month","age_sum","published_all_age","dash_count_arithmetic_only","difference"],"rows":out,"limitations":["Same-table age-to-total reconciliation, not cross-table independent original value QA of the 40,326 input records.","GitHub original-response artifact SHA-256, not upstream e-Stat transport bytes; flattened R414 total pages do not separately retain TABLE_INF; 4 R413 pages do.","No formal QA or adoption change; other years and causes outside scope."]}
open("result.json","w").write(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n")
print({k:r[k] for k in ("n","matching","differing","indeterminate","age_input_coordinates","dash_coordinates")})
print([x for x in out if x[-1]][:20])
from pathlib import Path
b=Path("result.json").read_bytes()
rows=r.pop("rows")
r["coordinate_matrix_sha256"]=hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
r["coordinate_matrix_digest_encoding"]="UTF-8 compact JSON of rows array, no LF, rows sorted by area, sex and death_month code; field order above"
r["differences"]=[x for x in rows if x[-1]]
r["by_area"]={area:{"n":sum(x[0]==area for x in rows),"matched":sum(x[0]==area and x[-1]==0 for x in rows)} for area in sorted(areas)}
Path("evidence.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
