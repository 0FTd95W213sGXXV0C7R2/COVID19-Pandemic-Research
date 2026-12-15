import csv, pathlib, datetime, collections, json, hashlib
root=pathlib.Path(".")
dest=root/"data/analysis_items"
dest.mkdir(parents=True,exist_ok=True)
stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
header="項目ID,指標名,変数分類,観測期間,時間粒度,地域粒度,地域コード,属性,実測値,単位,分母,出典,原本内位置,品質判定,研究上の注意点,記録日時".split(",")
base="https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/"
stats={}
def write(id, rows):
    p=dest/(id+".csv")
    if p.exists(): raise RuntimeError("Refusing overwrite: "+str(p))
    n=0
    with p.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f);w.writerow(header)
        for row in rows:
            assert len(row)==16
            w.writerow(row);n+=1
    with p.open(encoding="utf-8",newline="") as f:
        r=csv.reader(f);assert next(r)==header
        assert sum(1 for row in r if len(row)==16)==n
    stats[id]={"rows":n,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
def read(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)
gmis="data/metadata/mhlw/gmis_bed_candidate_cells.csv"
def gmis_rows(id, indicator, name, unit):
    for r in read(gmis):
        if r["indicator"]!=indicator: continue
        yield [id,name,"社会" if indicator=="inpatient" else "その他",r["observation_date"],"観測時点","医療機関","",r["prefecture"]+";施設コード="+r["facility_code"]+";"+r["report_status"],r["raw_value"],unit,"",base+r["source_path"]+";"+base+gmis,r["source_row"],"HOLD（候補セル・正式QA未照合）","公表スナップショット="+r["snapshot"]+";候補値。重複・未報告・定義を要検証。欠測をゼロにしない。",stamp]
fdma="data/processed/fdma/emergency_transport/weekly_long.csv"
def fdma_rows():
    for r in read(fdma):
        yield ["A01-1","救急搬送困難事案件数","社会",r["period_start_date"]+"/"+r["period_end_date"],"週次",r["aggregation_level"],"",r["prefecture"]+";"+r["fire_department"]+";"+r["metric_label"]+";"+r["series_role"],r["value"],r["unit"],"",base+fdma,r["source_sheet"]+"!"+r["source_cell"],"HOLD（正式QA未照合）","比較系列・集計階層の重複加算禁止。"+r["source_series_phase"]+";"+r["observation_status"]+";"+r["date_header_status"]+";原本SHA256="+r["source_file_sha256"],stamp]
write("A01-1",fdma_rows())
write("A04-1",gmis_rows("A04-1","inpatient","COVID-19実入院患者数","人"))
write("A04-3",gmis_rows("A04-3","immediate","即応病床数","床"))
(dest/"migration_large_items_audit.json").write_text(json.dumps({"recorded_at_jst":stamp,"files":stats},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(stats,ensure_ascii=False))
