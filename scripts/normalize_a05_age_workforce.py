import zipfile,json,csv,pathlib,datetime,decimal,collections
root=pathlib.Path("data/metadata/a05")
rows=[]; nursing=[]; keys=set()
for p in pathlib.Path("data/raw/a05/workforce").glob("*.zip"):
 with zipfile.ZipFile(p) as z:
  for t in json.loads(z.read("manifest.json"))["tables"]:
   sid=t["id"]
   for f in t["files"]:
    d=json.loads(z.read(f["name"]))["GET_STATS_DATA"]["STATISTICAL_DATA"]
    axes={}
    for a in d["CLASS_INF"]["CLASS_OBJ"]:
     c=a["CLASS"]; c=c if isinstance(c,list) else [c]
     axes[a["@name"]]=(a["@id"],{x["@code"]:x["@name"] for x in c})
    def label(name,v):
     k,m=axes[name];return m[v["@"+k]]
    for v in d["DATA_INF"]["VALUE"]:
     x=decimal.Decimal(v["$"]);assert x.is_finite() and x>=0
     if sid=="0004026841":
      nursing.append([2020,label("都道府県",v),label("表章項目",v),str(x),v.get("@unit",""),sid,json.dumps(v,ensure_ascii=False),"candidate"])
      continue
     year=int(label("時間軸（年月日現在）",v)[:4])
     if year<2017:continue
     if "人口" in axes and label("人口",v)!="総人口":continue
     reg=label("全国・都道府県",v); sex=label("男女別",v); age=label("年齢5歳階級",v)
     k=(year,reg,sex,age);assert k not in keys;keys.add(k)
     rows.append([*k,str(x),v.get("@unit",""),sid,json.dumps(v,ensure_ascii=False),"candidate"])
assert len(rows)==8*48*3*19 and len(nursing)==384
for name,header,values in [("age_population_candidate.csv",["year","region","sex","age","value","raw_unit","source_id","raw_cell","status"],rows),("nursing_2020_candidate.csv",["year","region","indicator","value","raw_unit","source_id","raw_cell","status"],nursing)]:
 with (root/name).open("w",encoding="utf-8",newline="") as f:
  w=csv.writer(f);w.writerow(header);w.writerows(sorted(values))
(root/"age_workforce_normalization.json").write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"population_rows":len(rows),"nursing_rows":len(nursing),"status":"candidate_not_adopted","units":dict(collections.Counter(r[5] for r in rows))},ensure_ascii=False,indent=2))
print(len(rows),len(nursing))
