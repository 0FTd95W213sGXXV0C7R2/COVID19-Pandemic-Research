import csv, hashlib, json, re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from decimal import Decimal

ROOT = Path('.')
PANEL = 'data/A02_2020_2024_47_PREFECTURE_OUTPATIENT_PANEL_20261205.csv'
DEN = 'data/analysis_ready/priority_population_denominator_20261216.csv'
PAIR = 'data/analysis_unified/rh10/revisions/pair_083_current_boundary_v1.csv'
TABLE = {2020: ('000032191427','0003448222','724595f410dd952ef4765e23ef10538d467dc93e282209e22d6d8c3b024389c1'),
         2021: ('000032233901','0004001644','90c9e6c039b48b2bbcc6ec2a93860b14b7450252adff387a988310f72bc50afa'),
         2022: ('000040103272','0004001644','506ddc1e9d6acfb9d708b6ddf710939e5b2fa60d50b0d75452e5c116f5e8aa54')}
def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def rows(path):
    with (ROOT/path).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def unique(items, key):
    d = {key(x): x for x in items}
    assert len(d) == len(items), 'duplicate key'
    return d
def pref(s):
    s = ''.join(s.split())
    return {'東京都':'東京','京都府':'京都','大阪府':'大阪'}.get(s,s.removesuffix('県'))

panel = unique(rows(PANEL),lambda x:x['areaCode'])
den = unique(rows(DEN),lambda x:(x['region_code'],int(x['year'])))
pair = unique(rows(PAIR),lambda x:(x['region_code'],int(x['period_start'][:4])))
assert len(pair)==141 and len(panel)==47
coords, sources = [], {}
for year,(fileid,statsid,digest) in TABLE.items():
    filepath = f'data/raw/mhlw/hospital_report_prefecture/annual/{year}/T04_{year}.csv'
    statpath = f'data/audits/r165_api/{statsid}.json'
    assert sha(filepath)==digest
    with (ROOT/filepath).open(encoding='cp932',newline='') as f:
        annual = list(csv.reader(f))
    tail = next(i for i,r in enumerate(annual) if r and '指定都市・特別区（再掲）' in r[0])
    top = next(i for i,r in enumerate(annual) if r and pref(r[0])=='全国')
    assert tail-top==48 and annual[top-1][1]=='総数'
    assert '年間' in annual[0] and '外来患者延数' in annual[1][0]
    packed = json.loads((ROOT/statpath).read_text())
    a = packed['data']['GET_STATS_DATA']['STATISTICAL_DATA']
    assert packed['pageAudit']['complete'] and a['TABLE_INF']['@id']==statsid
    cls = {x['@id']:x['CLASS'] for x in a['CLASS_INF']['CLASS_OBJ']}
    assert [cls[k]['@name'] for k in ('tab','cat01','cat02','cat03')]==['人口','人口','男女計','総人口']
    names = {pref(x['@name']):x['@code'] for x in cls['area'] if x['@level']=='2'}
    vals = unique([x for x in a['DATA_INF']['VALUE'] if x['@area']!='00000' and x['@time']==f'{year}001001'],lambda x:x['@area'])
    assert len(names)==len(vals)==47
    assert sum(int(r[1]) for r in annual[top+1:tail])==int(annual[top][1])
    sources[year]={'official_outpatient':f'https://www.e-stat.go.jp/stat-search/file-download?statInfId={fileid}&fileKind=1','file':filepath,'archive_sha256':sha(filepath),'official_population':f'https://www.e-stat.go.jp/dbview?sid={statsid}','population_snapshot':statpath,'snapshot_sha256':sha(statpath),'publisher_reported_api_response_sha256':packed['provenance']['apiResponseSha256']}
    for ix in range(top+1,tail):
        name = pref(annual[ix][0])
        code=names[name]
        o=vals[code]
        assert [o['@'+k] for k in ('tab','cat01','cat02','cat03','unit')]==['008','204','000','001','人']
        visits, pop=int(annual[ix][1]),int(o['$'])
        p,c,d=panel[code],pair[code,year],den[code,year]
        assert pref(p['prefecture'])==name and visits==int(p[str(year)]) and pop==int(d['population']) and d['stats_id']==statsid and d['as_of']==f'{year}-10-01'
        assert c['period_start']==f'{year}-01-01' and c['period_end']==f'{year}-12-31' and c['attribute']=='total' and c['y_unit']=='person_visits_per_100000' and c['y_id']=='A02-1' and c['analysis_permission']=='NOT_AUTHORIZED'
        rate=Decimal(visits)*100000/Decimal(pop)
        delta=abs(rate-Decimal(c['y_value']))
        assert delta <= Decimal('0.000000001')
        coords.append({'key':f'{code}/{year}','prefecture':name,'table4_csv_line_one_based':ix+1,'visits':visits,'population_persons':pop,'rate_per_100000':str(rate),'stored_rate':c['y_value'],'absolute_difference':str(delta),'coverage_note_required':year==2020 and code=='43000'})
assert len(set(x['key'] for x in coords))==141
out={'id':'DOT-AUD-20261217-250','jst':datetime.now(timezone(timedelta(hours=9))).isoformat(),'input_commit':'43f03acd3c9ad9a1433c84ae70ee4ac392f27c1d','pair':83,'method':'Full enumeration of outcome candidates only. Table 4 CP932 calendar-year total against independently read original; all-sex total population at October 1 from saved official e-Stat API envelopes; no current JPSRE calls. API origin digest is server reported, not an independent raw HTTP byte hash.','counts':{'N':141,'k':141,'sampling_fraction':1,'numeric_match':141,'numeric_mismatch':0,'numeric_indeterminate':0,'missing_coverage_annotation':1},'previous_audits':'DOT244 checked exposure only for this pair; DOT243 national monthly Table 13 is a different scope. Population coordinates reused and not counted as newly verified.','max_rate_delta':str(max(Decimal(x['absolute_difference']) for x in coords)),'inputs':{p:sha(p) for p in (PAIR,PANEL,DEN)},'sources':sources,'coverage':'Kumamoto 43000/2020: hospital in Kuma medical area, Jun and Jul 2020 only reported patients aggregated after heavy rainfall. Published count and rate are correct as published; no imputation or proof of complete reporting. Label as source-reported, not unique residents or all medical access. City and support-hospital repost counts not added.','status':'HOLD preserved; READY_FOR_VALIDATION for annotation only; no research analysis/adoption or candidate overwrite. Resume on changed evidence or when coverage annotation is integrated and needs readback.','rows':coords}
print(json.dumps(out,ensure_ascii=False,indent=2))
