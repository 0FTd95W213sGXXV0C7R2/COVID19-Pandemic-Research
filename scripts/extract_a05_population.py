import csv, json, hashlib, zipfile, re, datetime
from pathlib import Path
p=Path("data/raw/a05/population/estat-a05-population-46357554591.zip")
assert hashlib.sha256(p.read_bytes()).hexdigest()=="f637bb59480bbdbc4b5ee8d18ee31d528de8cda5d752792f99a13e9160c63ce3"
rows=[]
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    m=json.loads(z.read("manifest.json"))
    for x in m:
        b=z.read(x["file"])
        assert len(b)==x["bytes"] and hashlib.sha256(b).hexdigest()==x["sha256"]
    for x in m:
        if x["endpoint"]!="getStatsData": continue
        meta=next(a for a in m if a["table"]==x["table"] and a["endpoint"]=="getMetaInfo")
        classes=json.loads(z.read(meta["file"]))["GET_META_INFO"]["METADATA_INF"]["CLASS_INF"]["CLASS_OBJ"]
        maps={a["@id"]:{c["@code"]:c["@name"] for c in (a["CLASS"] if isinstance(a["CLASS"],list) else [a["CLASS"]])} for a in classes}
        d=json.loads(z.read(x["file"]))["GET_STATS_DATA"]["STATISTICAL_DATA"]
        vals=d["DATA_INF"]["VALUE"]
        assert len(vals)==int(d["RESULT_INF"]["TOTAL_NUMBER"])
        assert len({tuple(sorted((k,v) for k,v in a.items() if k.startswith("@") and k!="@unit")) for a in vals})==len(vals)
        for a in vals:
            if maps["cat01"][a["@cat01"]]!="男女計" or maps["cat02"][a["@cat02"]]!="総人口": continue
            year=int(re.match(r"\d{4}",maps["time"][a["@time"]]).group())
            if not 2017<=year<=2024: continue
            assert a["@unit"]=="千人" and a["$"].isdigit()
            rows.append(dict(year=year,area_code=a["@area"],area=maps["area"][a["@area"]],population_thousands=int(a["$"]),source_id=x["statsDataId"],reference_date=f"{year}-10-01",status="candidate"))
assert {(a["year"],a["area_code"]) for a in rows}=={(y,f"{i:02d}000") for y in range(2017,2025) for i in range(48)}
assert len(rows)==384
out=Path("data/metadata/a05");out.mkdir(parents=True,exist_ok=True)
rows.sort(key=lambda a:(a["year"],a["area_code"]))
with (out/"population_candidate.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(a for a in rows if a["area_code"]!="00000")
audit={str(y):{"national_thousands":next(a["population_thousands"] for a in rows if a["year"]==y and a["area_code"]=="00000"),"prefecture_sum_thousands":sum(a["population_thousands"] for a in rows if a["year"]==y and a["area_code"]!="00000")} for y in range(2017,2025)}
(out/"population_audit.json").write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"rows":376,"annual":audit,"status":"candidate_not_adopted","source_archive":str(p)},ensure_ascii=False,indent=2))
print(audit)
