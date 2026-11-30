import csv,json,collections,datetime,re
from pathlib import Path
p=Path("data/metadata/a05")
d=json.loads((p/"historical_t3_region_audit.json").read_text())
series=["hospital_facilities","hospital_longterm_facilities","clinic_facilities","clinic_longterm_facilities","dental_facilities","hospital_beds","hospital_longterm_beds","clinic_beds","clinic_longterm_beds"]
g=collections.defaultdict(list)
with (p/"historical_t3_normalized_candidate.csv").open() as f:
 for x in csv.DictReader(f):g[(x["month"],x["series"])].append(x)
out=[]
for m in d["months"]:
 c=m["candidates"][0]; h=m["header"][-1];start=c["region_column"]
 assert any(re.sub(r"\s+","",str(v))=="全国" for v in h)
 for i,s in enumerate(series):
  a=g[(m["month"],s)];assert len(a)==47 and len({x["prefecture"] for x in a})==47
  national=int(str(h[start+i]).replace(",","").strip())
  subtotal=sum(int(x["value"]) for x in a)
  out.append(dict(month=m["month"],series=s,national=national,subtotal=subtotal,delta=national-subtotal))
assert len(out)==666
report=dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),groups=len(out),exact=sum(x["delta"]==0 for x in out),exceptions=[x for x in out if x["delta"]],details=out,status="not_adopted")
(p/"historical_national_reconciliation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print({k:v for k,v in report.items() if k!="details"})
