import csv,io,zipfile,sys,json,hashlib
from collections import defaultdict,Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path
src,region,national=map(Path,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=="b0d8ae4a1a80439d75dbb4f938a279e1ac07d89465a840be425198208277f0b0"
variables={f'i12_health_{i}' for i in (1,2,3,4,5,6,7,8,12,13,14,15)}
valid={'Always','Frequently','Sometimes','Rarely','Not at all'}
R=defaultdict(list); seen=set()
with zipfile.ZipFile(src) as z:
 assert z.namelist()==['japan.csv'] and z.testzip() is None
 for x in csv.DictReader(io.TextIOWrapper(z.open('japan.csv'),encoding='utf-8-sig')):
    assert None not in x and x['RecordNo'] not in seen
    seen.add(x['RecordNo'])
    day=datetime.strptime(x['endtime'].split()[0],'%d/%m/%Y').date()
    w=Decimal(x['weight'])
    assert w.is_finite() and w>0
    row=(day,w,{v:x[v].strip() for v in variables})
    R[x['qweek'],'Japan'].append(row)
    R[x['qweek'],x['region']].append(row)
out={}
for f,isnational in [(region,False),(national,True)]:
 hits=Counter(); misses=[]; keys=set(); suppressed=0; maxdiff=Decimal(0)
 for x in csv.DictReader(f.open(encoding='utf-8-sig',newline='')):
    wave,rg,var=x['wave_label'],x['region'],x['variable']; key=(wave,rg,var)
    assert key not in keys and var in variables
    keys.add(key)
    rows=R[wave,rg]; assert rows
    count=Counter(vs[var] for _,_,vs in rows)
    V=[(w,vs[var]) for _,w,vs in rows if vs[var] in valid]
    sw=sum(w for w,_ in V)
    days=defaultdict(Decimal)
    for dt,w,_ in rows:days[dt]+=w
    exp=dict(survey_n=len(rows),valid_n=len(V),missing_n=count[''])
    a='survey_weight' if isnational else 'weight'
    exp[a+'_sum_valid']=sw
    u='survey_weighted' if isnational else 'weighted'
    L=list(sorted(days))
    exp['survey_window_first_response_date' if isnational else 'response_min_date']=L[0].isoformat()
    exp['survey_window_last_response_date' if isnational else 'response_max_date']=L[-1].isoformat()
    if isnational:
        exp.update(actual_respondent_days=len(L),actual_respondent_dates_semicolon=';'.join(str(i) for i in L),actual_min_day_weight=min(days.values()),actual_max_day_weight=max(days.values()),survey_window_calendar_days=(L[-1]-L[0]).days+1)
    else:
        exp.update(weight_sum_all=sum(days.values()),unknown_n=sum(n for k,n in count.items() if k and k not in valid))
    if len(V)<30:suppressed+=1
    for suffix,S in [('always',{'Always'}),('always_or_frequently',{'Always','Frequently'})]:
        exp[u+'_'+suffix+'_pct']=100*sum(w for w,v in V if v in S)/sw if len(V)>=30 else ''
    if not isnational:
        exp['unweighted_always_or_frequently_pct']=100*Decimal(count['Always']+count['Frequently'])/len(V) if len(V)>=30 else ''
    for field,e in exp.items():
        a=x[field]
        if isinstance(e,Decimal):
            delta=abs(Decimal(a)-e) if a else Decimal('Infinity')
            maxdiff=max(maxdiff,delta) if delta.is_finite() else maxdiff
            ok=delta<=Decimal('0.000000501')
        else:ok=a==str(e)
        hits['matched' if ok else 'mismatched']+=1
        if not ok:misses.append([wave,rg,var,field,a,str(e)])
 assert keys=={(w,r,v) for w,r in R for v in variables if not isnational or r=='Japan'}
 out['national' if isnational else 'all_regions']={'rows':len(keys),'matched':hits['matched'],'mismatched':hits['mismatched'],'suppressed_rows':suppressed,'max_numeric_diff':str(maxdiff),'examples':misses[:20],'mismatch_fields':dict(Counter(m[3] for m in misses))}
print(json.dumps(dict(respondents=len(seen),waves=len({w for w,r in R}),results=out),ensure_ascii=False))
