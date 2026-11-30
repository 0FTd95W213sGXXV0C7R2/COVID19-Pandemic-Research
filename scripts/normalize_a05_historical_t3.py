import csv,json,collections,re,unicodedata,datetime
from pathlib import Path
p=Path("data/metadata/a05")
d=json.loads((p/"historical_t3_region_audit.json").read_text())
def n(v):return re.sub(r"\s+","",unicodedata.normalize("NFKC",str(v)))
labels=["病院","療養病床を有する病院(再掲)","一般診療所","療養病床を有する一般診療所(再掲)","歯科診療所","病院","療養病床(再掲)","一般診療所","療養病床(再掲)"]
ids=["hospital_facilities","hospital_longterm_facilities","clinic_facilities","clinic_longterm_facilities","dental_facilities","hospital_beds","hospital_longterm_beds","clinic_beds","clinic_longterm_beds"]
maps={}; issues=[]; dates={}
for m in d["months"]:
 c=m["candidates"][0]; start=c["region_column"]; h=m["header"][:-1]
 rows=[[n(v) for v in row] for row in h]
 k=next(i for i,row in enumerate(rows) if row[start]=="病院" and row[start+2]=="一般診療所")
 actual=["".join(row[j] for row in rows[k:]) for j in range(start,start+9)]
 if actual!=labels:raise ValueError((m["month"],actual))
 if not any(row[start]=="施設数" and row[start+5]=="病床数" for row in rows):raise ValueError(m["month"])
 maps[m["month"]]={start+i+1:ids[i] for i in range(9)}
 yr,mo=map(int,m["month"].split("-"))
 found=[]
 for row in rows:
  for v in row:
   a=re.search(r"(平成|令和)(元|\d+)年(\d+)月末",v)
   if a:found.append(( (1988 if a[1]=="平成" else 2018)+(1 if a[2]=="元" else int(a[2])),int(a[3])))
 dates[m["month"]]="matched" if found and set(found)=={(yr,mo)} else "missing" if not found else "mismatch"
rows=list(csv.DictReader((p/"historical_t3_candidate_cells.csv").open()))
assert len(rows)==31302
seen=set();counts=collections.Counter();out=[]
for x in rows:
 key=(x["month"],x["prefecture"],maps[x["month"]][int(x["column"])])
 assert key not in seen;seen.add(key)
 v=n(x["raw_value"]).replace(",","")
 status="numeric" if re.fullmatch(r"\d+",v) else "unresolved_symbol"
 counts[status]+=1
 out.append(dict(**x,series=key[2],unit="床" if key[2].endswith("_beds") else "施設",value=v if status=="numeric" else "",value_status=status,date_status=dates[x["month"]],adoption="pending"))
assert len(seen)==74*47*9
with (p/"historical_t3_normalized_candidate.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
report=dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),months=len(maps),cells=len(out),value_counts=counts,date_counts=collections.Counter(dates.values()),date_exceptions={k:v for k,v in dates.items() if v!="matched"},symbols=collections.Counter(x["raw_value"] for x in out if x["value_status"]!="numeric"),status="not_adopted")
(p/"historical_t3_semantic_audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
