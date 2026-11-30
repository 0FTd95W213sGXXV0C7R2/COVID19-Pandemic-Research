import csv,json,re,collections,datetime
from pathlib import Path
p=Path("data/metadata/a05")
def read(n):
 with (p/n).open(encoding="utf-8") as f:return list(csv.DictReader(f))
mapping=dict(zip(["23:100","23:110","23:130","23:140","23:170","61:100","61:120","61:130","61:150"],["hospital_facilities","hospital_longterm_facilities","clinic_facilities","clinic_longterm_facilities","dental_facilities","hospital_beds","hospital_longterm_beds","clinic_beds","clinic_longterm_beds"]))
old=read("historical_t3_normalized_candidate.csv")
regions={x["prefecture"] for x in old}
assert len(regions)==47
out=[]
for x in old:
 out.append(dict(month=x["month"],region=x["prefecture"],series=x["series"],value=x["value"],raw_value=x["raw_value"],unit=x["unit"],source=x["url"],locator=x["file"]+":"+x["sheet"]+":"+x["row"]+":"+x["column"],version="historical",status="pending"))
for x in read("monthly_api_labeled_cells.csv"):
 region=re.sub(r"\s+","",x["cat01_label"])
 if region=="全国":continue
 assert region in regions
 m=re.fullmatch(r"(\d+)年(\d+)月(.*)",x["time_label"]);assert m
 month=f"{int(m[1]):04d}-{int(m[2]):02d}"
 if not "2023-03"<=month<="2024-12":continue
 series=mapping[x["tab_code"]+":"+x["cat02_code"]]
 v=x["raw_value"]
 out.append(dict(month=month,region=region,series=series,value=v if re.fullmatch(r"\d+",v) else "",raw_value=v,unit="床" if x["tab_code"]=="61" else "施設",source="https://www.e-stat.go.jp/dbview?sid=0004011640",locator=":".join(x[k] for k in ["tab_code","cat01_code","cat02_code","time_code"]),version="reaggregated" if "再集計後" in m[3] else "original",status="pending"))
groups=collections.defaultdict(list)
for x in out:groups[(x["month"],x["region"],x["series"])].append(x)
expected={(f"{y}-{m:02d}",r,s) for y in range(2017,2025) for m in range(1,13) for r in regions for s in mapping.values()}
assert set(groups)==expected
for k,a in groups.items():assert len({x["version"] for x in a})==len(a)
with (p/"monthly_integrated_versions_candidate.csv").open("w",encoding="utf-8",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
report=dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),keys=len(groups),rows=len(out),version_counts=collections.Counter(x["version"] for x in out),symbols=collections.Counter(x["raw_value"] for x in out if not x["value"]),multi_version_keys=sum(len(a)>1 for a in groups.values()),status="not_adopted")
(p/"monthly_integration_audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report)
