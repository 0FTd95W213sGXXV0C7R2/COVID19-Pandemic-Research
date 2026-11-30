import json,zipfile,hashlib,datetime,re
from pathlib import Path
from collections import Counter
results=[]
def arr(x): return x if isinstance(x,list) else [x]
for p in sorted(Path("data/raw/a05").rglob("*.zip")):
    if any(part in {"population","monthly"} for part in p.relative_to(Path("data/raw/a05")).parts[:-1]): continue
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        names=z.namelist()
        if not any("getMetaInfo" in n for n in names): continue
        m=json.loads(z.read("manifest.json"))
        for x in m:
            if "file" in x: assert hashlib.sha256(z.read(x["file"])).hexdigest()==x["sha256"]
        for n in names:
            if "_getMetaInfo_" not in n: continue
            label=n.split("_getMetaInfo_")[0]
            meta=json.loads(z.read(n))["GET_META_INFO"]["METADATA_INF"]
            axes={a["@id"]: {c["@code"]:c for c in arr(a["CLASS"])} for a in arr(meta["CLASS_INF"]["CLASS_OBJ"])}
            seen=set(); unknown=Counter(); values=Counter(); totals=set(); regions={k:set() for k in axes}; units=set(); count=dup=0
            for f in names:
                if not f.startswith(label+"_getStatsData_"): continue
                d=json.loads(z.read(f))["GET_STATS_DATA"]["STATISTICAL_DATA"]
                totals.add(int(d["RESULT_INF"]["TOTAL_NUMBER"]))
                for v in arr(d["DATA_INF"]["VALUE"]):
                    count+=1
                    key=tuple(v.get("@"+k) for k in axes)
                    dup+=key in seen;seen.add(key)
                    for k,c in zip(axes,key):
                        if c not in axes[k]: unknown[k]+=1
                        else: regions[k].add(c)
                    val=str(v.get("$",""))
                    values["numeric" if re.fullmatch(r"-?\d+(\.\d+)?",val) else val]+=1
                    units.add(str(v.get("@unit","")))
            results.append(dict(archive=str(p),label=label,table=meta["TABLE_INF"],cells=count,totals=sorted(totals),duplicates=dup,unknown=dict(unknown),values=dict(values),units=sorted(units),axes={k:{"definitions":list(a.values()),"observed_codes":sorted(regions[k])} for k,a in axes.items()},structural_pass=totals=={count} and not dup and not unknown))
assert len(results)==24, len(results)
out=Path("artifacts/a05-qa");out.mkdir(parents=True,exist_ok=True)
(out/"audit.json").write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"tables":results},ensure_ascii=False,indent=2))
print([(r["label"],r["cells"],r["structural_pass"]) for r in results])
print("Total cells",sum(r["cells"] for r in results))

import csv,unicodedata
rows=[]
for t in results:
    label=t["label"]
    year,series=label.split("_",1) if "_" in label else ("2020",label)
    if series=="E39": series="T7"
    roles={"T7":["region","owner","bed"],"T14":["size","region","hospital_type"],"T24":["owner","region","bed"]}[series]
    if label=="2017_E39": roles=["bed","owner","region"]
    for i,role in enumerate(roles,1):
        axis="cat%02d"%i
        defs=t["axes"][axis]["definitions"]
        norm=lambda s:unicodedata.normalize("NFKC",s).strip()
        lookup={d["@code"]:norm(d["@name"]) for d in defs}
        assert len(set(lookup.values()))==len(lookup)
        for d in defs:
            if role=="region" and not (d.get("@level")=="2" and d.get("@parentCode")=="00100"): continue
            rows.append([year,series,axis,role,d["@code"],d["@name"],norm(d["@name"]),d.get("@level",""),lookup.get(d.get("@parentCode"),""),"label_match_only"])
with (out/"category_crosswalk.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["year","series","axis","role","code","raw_label","normalized_label","level","parent_label","status"]);w.writerows(rows)
print("Crosswalk rows",len(rows))
