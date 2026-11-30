import json,datetime,re,unicodedata,collections
from pathlib import Path
p=Path("data/metadata/a05")
d=json.loads((p/"historical_workbook_inventory.json").read_text())
def norm(s): return re.sub(r"\s+","",unicodedata.normalize("NFKC",str(s)))
months=collections.defaultdict(list)
for x in d["sheets"]:
 if x.get("error"): continue
 t=norm(" ".join(str(v) for row in x.get("preview",[]) for v in row))
 name=norm(x["sheet"])
 score=bool(re.search(r"第?3表",name))*2+bool(re.search(r"第3表",t))*2+bool("都道府県" in t)+bool("病床" in t)+bool("施設" in t)
 if score>=3: months[x["month"]].append(dict(file=x["file"],url=x["url"],sheet=x["sheet"],shape=x["shape"],score=score,header=[row for row in x["preview"][:10]]))
expected=[f"{y}-{m:02d}" for y in range(2017,2024) for m in range(1,13) if (y,m)<(2023,3)]
result=[]
for m in expected:
 a=sorted(months[m],key=lambda x:-x["score"])
 best=[x for x in a if x["score"]==a[0]["score"]] if a else []
 result.append(dict(month=m,status="unique_candidate" if len(best)==1 else "ambiguous" if best else "missing",candidates=[{k:v for k,v in x.items() if k!="header"} for x in best]))
counts=collections.Counter(x["status"] for x in result)
(p/"historical_t3_candidates.json").write_text(json.dumps(dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),counts=counts,months=result,read_errors=[{k:x.get(k) for k in ("month","file","error")} for x in d["sheets"] if x.get("error")],status="candidate_only"),ensure_ascii=False,indent=2))
print(dict(counts))
# Retain representative headers by layout, not all 444 previews.
layouts={}
for m in expected:
 for x in months[m]:
  key=(x["sheet"],x["shape"][1],tuple(norm(v) for row in x["header"][:6] for v in row if v))
  if key not in layouts: layouts[key]=dict(month=m,sheet=x["sheet"],header=x["header"],shape=x["shape"])
(p/"historical_t3_layout_examples.json").write_text(json.dumps(list(layouts.values()),ensure_ascii=False,indent=2))
