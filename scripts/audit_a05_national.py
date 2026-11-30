import csv,json,collections,datetime
from pathlib import Path
p=Path("data/metadata/a05")
def read(n):
 with (p/n).open(encoding="utf-8") as f:return list(csv.DictReader(f))
g=collections.defaultdict(dict)
for x in read("monthly_api_labeled_cells.csv"):
 k=(x["time_code"],x["tab_code"],x["cat02_code"])
 assert x["cat01_code"] not in g[k]
 g[k][x["cat01_code"]]=x["raw_value"]
out=[]
for k,a in g.items():
 assert set(a)=={str(i) for i in range(1,49)}
 national=a["1"]; vals=[a[str(i)] for i in range(2,49)]
 symbols=collections.Counter(v for v in vals if not v.isdecimal())
 subtotal=sum(int(v) for v in vals if v.isdecimal())
 delta=int(national)-subtotal if national.isdecimal() else None
 out.append(dict(time_code=k[0],tab_code=k[1],category_code=k[2],national=national,numeric_subtotal=subtotal,symbols=dict(symbols),residual=delta,status="exact_numeric" if not symbols and delta==0 else "zero_compatible_not_proven" if set(symbols)=={"-"} and delta==0 else "review"))
assert len(out)==34*9
report=dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),groups=len(out),counts=collections.Counter(x["status"] for x in out),details=out,status="not_adopted")
(p/"monthly_national_reconciliation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report["counts"])
