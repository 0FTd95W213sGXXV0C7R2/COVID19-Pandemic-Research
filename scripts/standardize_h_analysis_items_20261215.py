import csv,json,pathlib,datetime,hashlib,collections
D=pathlib.Path("data/analysis_items")
stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def read(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
cross=read(pathlib.Path("data/metadata/a05/population_region_crosswalk.csv"))
mapping=collections.defaultdict(set)
for r in cross:
    code=r["population_code"]
    if len(code)==5 and code.endswith("000") and code[:2].isdigit() and 1<=int(code[:2])<=47:
        mapping[r["population_label"]].add(code)
        mapping[r["facility_label"]].add(code)
report={}
for p in sorted(D.glob("H*.csv")):
    rows=read(p);before=hashlib.sha256(p.read_bytes()).hexdigest()
    changes=collections.Counter();unknown=collections.Counter()
    for r in rows:
        old=r.copy()
        if r["地域粒度"]=="全国" and not r["地域コード"]:
            r["地域コード"]="JPN";changes["national_code"]+=1
        elif p.stem=="H04-9" and not r["地域コード"]:
            area=r["属性"].split(";")[0]
            codes=mapping.get(area,set())
            if len(codes)==1:
                r["地域コード"]=next(iter(codes));r["地域粒度"]="都道府県";changes["prefecture_candidate"]+=1
                r["研究上の注意点"]+=";地域コードは既存人口対応表の名称一致候補。独立照合未実施。"
            else: unknown[area]+=1
        units={"persons":"人","percent":"%","thousand_persons":"千人","percentage_points":"%"}
        if r["単位"] in units:
            # Vision source labels percentage_points but values are published proportions; preserve until semantic gate.
            if r["単位"]!="percentage_points":
                r["単位"]=units[r["単位"]];changes["unit_label"]+=1
        if p.stem=="H01-11" and not r["観測期間"] and "2024年度調査" in r["属性"]:
            r["観測期間"]="2024年度";r["時間粒度"]="調査年度";changes["survey_year"]+=1
        if old!=r:r["記録日時"]=stamp
        assert old["実測値"]==r["実測値"]
    if changes:
        with p.open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    actual=read(p);assert actual==rows
    keys=collections.Counter(tuple(r[k] for k in ["指標名","観測期間","時間粒度","地域粒度","地域コード","属性","単位"]) for r in actual)
    report[p.stem]={"rows":len(rows),"changes":dict(changes),"unmapped_areas":dict(unknown),"blank_region":sum(not r["地域コード"] for r in rows),"blank_period":sum(not r["観測期間"] for r in rows),"duplicate_keys":sum(v-1 for v in keys.values()),"before_sha256":before,"after_sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
assert len(report)==19
(D/"H_standardization_audit_20261215.json").write_text(json.dumps({"recorded_at_jst":stamp,"national_code_convention":"JPN ISO alpha-3; prefectures e-Stat 5 digits, candidate name match; municipalities existing codes retained","items":report},ensure_ascii=False,indent=2),encoding="utf-8")
