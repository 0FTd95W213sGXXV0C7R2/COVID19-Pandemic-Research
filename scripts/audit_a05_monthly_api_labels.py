import json,zipfile,csv,hashlib,collections,datetime
from pathlib import Path
p=Path("data/metadata/a05")
zpath=Path("data/raw/a05/monthly/estat-a05-monthly-46359877992.zip")
assert hashlib.sha256(zpath.read_bytes()).hexdigest()=="0ec974bcc007dd38c129b851ef52bea083609f2e1331d3091fc29911231670a9"
with zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None
 meta=json.loads(z.read(next(n for n in z.namelist() if "getMetaInfo" in n)))["GET_META_INFO"]["METADATA_INF"]
 axes=meta["CLASS_INF"]["CLASS_OBJ"]
 values=[]
 for n in z.namelist():
  if "getStatsData" in n:
   d=json.loads(z.read(n))["GET_STATS_DATA"]["STATISTICAL_DATA"]
   values.extend(d["DATA_INF"]["VALUE"])
 lookup={a["@id"]:{str(c["@code"]):c["@name"] for c in (a["CLASS"] if isinstance(a["CLASS"],list) else [a["CLASS"]])} for a in axes}
 keys=set();counts=collections.Counter();out=[]
 for v in values:
  key=tuple(str(v["@"+a]) for a in lookup)
  assert key not in keys;keys.add(key)
  labels={a:lookup[a][str(v["@"+a])] for a in lookup}
  counts[tuple(labels[a] for a in lookup if a not in ("area","time"))]+=1
  out.append(dict(codes={a:v["@"+a] for a in lookup},labels=labels,value=v["$"],unit=v.get("@unit","")))
 report=dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),axes=lookup,cells=len(out),series=[dict(labels=list(k),cells=v) for k,v in counts.items()],status="candidate_not_adopted")
 (p/"monthly_api_label_audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
 with (p/"monthly_api_labeled_cells.csv").open("w",newline="",encoding="utf-8") as f:
  w=csv.writer(f);w.writerow([a+"_code" for a in lookup]+[a+"_label" for a in lookup]+["raw_value","raw_unit"])
  for x in out:w.writerow(list(x["codes"].values())+list(x["labels"].values())+[x["value"],x["unit"]])
 print("cells",len(out),"series",report["series"])
