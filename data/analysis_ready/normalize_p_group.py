import csv,json,datetime,pathlib
ROOT=pathlib.Path("data/analysis_ready")
IDS="P01-2 P01-6 P01-7 P01-8 P01-10 P01-12 P01-18 P01-20 P01-22 P01-23 P02-1 P02-13 P03-1 P03-3 P03-4 P03-5 P03-6 P03-9 P03-10 P03-12 P03-13".split()
FIELDS="item_id record_type time_start time_end time_grain geography geography_code geography_grain metric value unit lower upper interval_type source_url source_path source_locator quality adoption research_note original_record_json normalized_jst".split()
def normalize(id,r,stamp):
    def g(*ks): return next((r[k] for k in ks if r.get(k) not in (None,"")),"")
    typ="published_estimate" if id.startswith("P03") or id=="P02-13" else "policy_condition"
    if id in ("P01-2","P01-8","P01-12","P02-1"): typ="observation"
    if id in ("P01-6","P01-7"): typ="policy_interval"
    if id=="P01-20": typ="population_proxy"
    if id in ("P03-3","P03-4","P03-9"): typ="missing_evidence"
    if id=="P03-13": typ="model_context"
    geo=g("geography","prefecture","region","treated_prefecture")
    grain="national" if id in ("P01-2","P01-8","P01-12","P01-18") else "prefecture" if id in ("P01-6","P01-7","P01-20","P02-1","P01-10","P01-22","P01-23") else "study_defined"
    if id=="P03-12": grain="prefecture_pair"
    metric=g("metric","series","type","original_outcome") or id
    value=g("value","estimate","published_estimate_percent","population_persons","days")
    if typ in ("missing_evidence","model_context"): value=""
    unit=g("unit") or ("persons" if id=="P01-20" else "percent" if id=="P03-12" else "days" if id=="P01-18" and value else "")
    return dict(zip(FIELDS,[id,typ,g("date","start_date","start","effective_from"),g("date","end_date","end","effective_until"),g("time_grain","grain") or "study_defined",geo,g("prefecture_id","area_code"),grain,metric,value,unit,g("lower","ci95_lower_percent"),g("upper","ci95_upper_percent"),g("interval_type") or ("95% CI" if id=="P03-12" else ""),g("source_url","source"),g("source_path","original_path"),g("source_cell","source_row","source_locator","locator","source_lines"),g("quality","quality_state") or "NOT_ASSESSED","NOT_AUTHORIZED",g("research_note"),json.dumps(r,ensure_ascii=False,separators=(",",":")),stamp]))
def main():
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
    out=ROOT/"normalized";out.mkdir(exist_ok=True)
    for id in IDS:
        with (ROOT/"items"/(id+".csv")).open(encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
        assert all(None not in r for r in rows),id
        target=out/(id+".csv")
        with target.open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(normalize(id,r,stamp) for r in rows)
        with target.open(encoding="utf-8",newline="") as f: back=list(csv.DictReader(f))
        assert [json.loads(r["original_record_json"]) for r in back]==rows,id
        print(id,len(rows))
if __name__=="__main__": main()
