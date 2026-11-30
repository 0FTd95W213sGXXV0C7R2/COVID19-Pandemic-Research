import csv,json,collections,datetime
from pathlib import Path
p=Path("data/metadata/a05")
with (p/"monthly_integrated_versions_candidate.csv").open() as f: rows=list(csv.DictReader(f))
g=collections.defaultdict(dict)
for x in rows:
 k=(x["month"],x["region"],x["series"])
 assert x["version"] not in g[k]
 g[k][x["version"]]=x
assert len(g)==40608 and len(rows)==41454
diff=[];symbols=[];checks=collections.defaultdict(dict)
for k,a in g.items():
 if len(a)>1:
  o=a["original"];r=a["reaggregated"]
  diff.append(dict(month=k[0],region=k[1],series=k[2],original=o["raw_value"],reaggregated=r["raw_value"],changed=o["raw_value"]!=r["raw_value"]))
 for version,x in a.items():
  if not x["value"]:symbols.append(x)
  checks[(k[0],k[1],version)][k[2]]=int(x["value"]) if x["value"] else None
issues=[];skipped=0
for k,a in checks.items():
 for child,parent in [("hospital_longterm_facilities","hospital_facilities"),("clinic_longterm_facilities","clinic_facilities"),("hospital_longterm_beds","hospital_beds"),("clinic_longterm_beds","clinic_beds")]:
  if a[child] is None or a[parent] is None:skipped+=1
  elif a[child]>a[parent]:issues.append(dict(key=k,child=child,parent=parent))
for name,data in [("monthly_revision_comparison.csv",diff),("monthly_symbol_exceptions.csv",symbols)]:
 with (p/name).open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
report=dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),revision_pairs=len(diff),changed=sum(x["changed"] for x in diff),symbols=len(symbols),symbols_by_series=collections.Counter(x["series"] for x in symbols),bounds_issues=issues,bounds_skipped=skipped,status="pending_adoption")
(p/"monthly_quality_gate.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
