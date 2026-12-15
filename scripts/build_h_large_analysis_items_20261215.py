import csv, pathlib, datetime, hashlib, json, collections
D=pathlib.Path("data/analysis_items")
D.mkdir(exist_ok=True)
stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
base="https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/"
header="項目ID,指標名,変数分類,観測期間,時間粒度,地域粒度,地域コード,属性,実測値,単位,分母,出典,原本内位置,品質判定,研究上の注意点,記録日時".split(",")
stats={}
def read(p):
    with open(p,encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)
def row(id,name,period,grain,geo,attr,value,unit,den,source,loc,note,cls="疫学"):
    return [id,name,cls,period,grain,geo,"",attr,value,unit,den,source,loc,"HOLD（最新正式QA未照合）",note,stamp]
def write(id,rows,expected=None):
    p=D/(id+".csv")
    if p.exists(): raise RuntimeError("Refusing overwrite "+str(p))
    n=0
    with p.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f);w.writerow(header)
        for a in rows:
            assert len(a)==16
            w.writerow(a);n+=1
    with p.open(encoding="utf-8",newline="") as f:
        r=csv.reader(f);assert next(r)==header
        assert sum(1 for a in r if len(a)==16)==n
    if expected is not None: assert n==expected,(id,n,expected)
    stats[id]={"rows":n,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
def cause():
    p="data/curated/public_source_transcriptions/h01_estat_2024_table_5_13_cause_sex_2017_2024_source_cells_20261207.csv"
    keys=set()
    for r in read(p):
        y=r["calendar_year"];k=(y,r["sex"],r["cause_code"]);assert k not in keys;keys.add(k)
        for name,v,l,s,c,u in [("死因別死亡者数","deaths_persons","deaths_source_literal","deaths_cell_status","original_death_column","人"),("死因別粗死亡率","crude_death_rate_per_100000_published","rate_source_literal","rate_cell_status","original_rate_column","人口10万対")]:
            yield row("H01-2",name,y+"-01-01/"+y+"-12-31","年次","全国",";".join(k[1:])+";"+r["cause_label_original"],r[v] if r[s]=="PUBLISHED_NUMERIC" else "",u,"",r["official_url"]+";"+base+p,"表5-13 行"+r["original_csv_line"]+" 列"+r[c],"死因階層の重複加算禁止。粗率は年齢未調整。原本表記="+r[l]+";"+r[s])
    assert len(keys)==3336
def ghe():
    p="data/curated/H01_WHO_GHE_JPN_2019_2023_660.csv"
    keys=set()
    for i,r in enumerate(read(p),2):
        y=r["DIM_YEAR_CODE"];k=(y,r["DIM_AGEGROUP_CODE"],r["DIM_SEX_CODE"],r["DIM_GHECAUSE_TITLE"]);assert k not in keys;keys.add(k)
        for metric in ("YLL","YLD","DALY"):
            for suffix,unit in [("COUNT_NUMERIC","年"),("RATE100K_NUMERIC","年/人口10万"),("COUNT_HIGH","年"),("COUNT_LOW","年")]:
                col="VAL_"+metric+"_"+suffix
                yield row("H01-12",metric+" "+suffix,y+"-01-01/"+y+"-12-31","年次","全国",";".join(k[1:]),r[col],unit,r["ATTR_POPULATION_NUMERIC"] if suffix=="RATE100K_NUMERIC" else "",r["count_source_url" if suffix=="COUNT_NUMERIC" else "rate_source_url"]+";"+base+p,"保存CSV行"+str(i)+" "+col,"WHOモデル推定。上下限と点推定を区別。年齢・性別総数と内訳の重複加算禁止。2019 COVID値も原値保持。")
        yield row("H01-12","WHO推計人口",y+"-01-01/"+y+"-12-31","年次","全国",";".join(k[1:]),r["ATTR_POPULATION_NUMERIC"],"人","",r["rate_source_url"]+";"+base+p,"保存CSV行"+str(i)+" ATTR_POPULATION_NUMERIC","疾病別に同一人口が反復されるため加算禁止。")
    assert len(keys)==660
def disability():
    p="data/processed/H04_9_REGIONAL_2018_2024_INTEGRATED_20261208.csv"
    for i,r in enumerate(read(p),2):
        y=r["year"];m=r["month"].zfill(2)
        import calendar
        period=f"{y}-{m}-01/{y}-{m}-{calendar.monthrange(int(y),int(m))[1]}"
        yield row("H04-9",r["measure"],period,"月次","全国" if r["area"]=="全国" else "地域別",r["area"]+";"+r["service"],r["value"],"人" if "人" in r["measure"] else "未確認","",base+p+";"+base+"data/audits/"+r["source_audit"],"原本行"+r["source_row"]+" 列"+r["source_column"],"9月のみ。実人員と延人数を区別。地域階層の重複加算禁止。原本表記="+r["raw_value"],"社会")
    p="data/processed/H04_9_SERVICE_USERS_2011_2017_20261207.csv"
    for i,r in enumerate(read(p),2):
        y=r["year"];m=r["month"].zfill(2)
        if int(y)>2017: continue
        yield row("H04-9","利用実人員",f"{y}-{m}-01/{y}-{m}-30","月次","全国",r["service"]+";"+r["subtype"],r["users"],"人","",base+p,"原本行"+r["source_row"]+" 列"+r["source_column"],"9月のみ。サービス内訳と合計の重複加算禁止。原本表記="+r["raw_value"],"社会")
write("H01-2",cause(),6672)
write("H01-12",ghe(),8580)
write("H04-9",disability())
(D/"H_large_migration_audit_20261215.json").write_text(json.dumps({"recorded_at_jst":stamp,"files":stats},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(stats,ensure_ascii=False))
