import csv, pathlib, datetime as dt, collections, calendar, re, json, math
D=pathlib.Path("data/analysis_items")
P=pathlib.Path("data/policy/verified/oxcgrt_jpn_compact_national_v1.csv")
stamp=dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat()
def read(p):
    with p.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
policy={}
for r in read(P):
    if r["CountryCode"]=="JPN" and r["Jurisdiction"]=="NAT_TOTAL":
        day=dt.datetime.strptime(r["Date"],"%Y%m%d").date()
        assert day not in policy
        policy[day]=r
assert len(policy)==1096
cols=["StringencyIndex_Average","GovernmentResponseIndex_Average","ContainmentHealthIndex_Average","EconomicSupportIndex"]
def dates(s):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}/\d{4}-\d{2}-\d{2}",s): return None
    a,b=map(dt.date.fromisoformat,s.split("/"))
    return a,b
def complete_period(r):
    z=dates(r["観測期間"])
    if not z:return None
    a,b=z;g=r["時間粒度"]
    if g=="週次" and a.weekday()==0 and (b-a).days==6:return z
    if g=="月次" and a.day==1 and b==dt.date(a.year,a.month,calendar.monthrange(a.year,a.month)[1]):return z
    if g=="年次" and (a.month,a.day,b.month,b.day,a.year)==(1,1,12,31,b.year):return z
    if g=="年度" and (a.month,a.day,b.month,b.day,b.year)==(4,1,3,31,a.year+1):return z
    return None
out={}
for p in sorted(D.glob("H*.csv")):
    groups=collections.defaultdict(set);reasons=collections.Counter();eligible=0
    for r in read(p):
        if r["地域粒度"]!="全国" or r["地域コード"]!="JPN":reasons["non_national"]+=1;continue
        if p.stem in {"H01-3","H01-12"}:reasons["model_estimate_separate"]+=1;continue
        if p.stem=="H04-9":reasons["service_definition_gate"]+=1;continue
        z=complete_period(r)
        if not z:reasons["not_exact_calendar_period"]+=1;continue
        try:
            v=float(r["実測値"])
            if not math.isfinite(v):raise ValueError()
        except ValueError:reasons["missing_or_non_numeric"]+=1;continue
        a,b=z
        days=[a+dt.timedelta(days=i) for i in range((b-a).days+1)]
        if not all(day in policy for day in days):reasons["outside_complete_policy_coverage"]+=1;continue
        if not all(all(policy[day][c].strip() for c in cols) for day in days):reasons["policy_missing"]+=1;continue
        key=(r["指標名"],r["属性"],r["単位"],r["時間粒度"])
        groups[key].add(r["観測期間"]);eligible+=1
    sizes=collections.Counter(len(v) for v in groups.values())
    out[p.stem]={"candidate_rows":eligible,"series_count":len(groups),"series_n_distribution":dict(sorted(sizes.items())),"max_n":max(sizes,default=0),"exclusions":dict(reasons),"series":[{"indicator":k[0],"attribute":k[1],"unit":k[2],"grain":k[3],"n":len(v),"periods":sorted(v)} for k,v in sorted(groups.items())]}
report={"recorded_at_jst":stamp,"policy_source":str(P),"policy_period":"2020-01-01/2022-12-31","policy_columns":cols,"scope":"provisional ISO week boundaries; structural overlap only; not adoption or actual correlation; no replication of annual outcomes; fiscal years require full coverage; no geographic extrapolation","items":out}
(D/"H_policy_join_weekly_provisional_20261215.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
