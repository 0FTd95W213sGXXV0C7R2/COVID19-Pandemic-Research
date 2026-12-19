import csv,re,hashlib,math,subprocess,sys
from collections import defaultdict
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
cfg={
'5':('000892299','3670f73c7e3ed503362bb5cde5add1cf9449d385e71a94fed20176f44c9f966f',['all','one_or_more','unvaccinated_or_unknown'],'2021-07-01','2021-10-31','','Ibaraki_Hiroshima_others','NOT_AUTHORIZED',28446),
'6':('000929082','900bfa946f64896f875caee12e768435fd1ae39bf30b14097b9a202beb3607d6',['all','dose3','dose1_or2','unvaccinated'],'2022-01-01','2022-02-28','2022-03-31','Ishikawa_Ibaraki_Hiroshima','NOT_AUTHORIZED_TOTAL_DISCREPANCY',119109)
}
ref={}; totals={}
for wave,(doc,sha,groups,*meta) in cfg.items():
    f=Path(sys.argv[2])/(doc+'.pdf')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==sha
    txt=subprocess.check_output(['pdftotext','-layout',str(f),'-'],text=True).replace(',','')
    assert f"{meta[-1]}人" in txt
    def line(label):
        return [x.split(label,1)[1] for x in txt.splitlines() if label in x]
    ints=lambda t:[int(x) for x in re.findall(r'\d+',t)]
    pct=lambda t:re.findall(r'\d+\.\d+',t)
    ages=[f'{i}-{i+9}' for i in range(0,90,10)]+['90+']+(['under60','60+'] if wave=='5' else [])
    cases=list(map(ints,line('感染者数 (人)')))
    if wave=='5':
        severe=list(map(ints,line('重症者数 (人)')))
        deaths=list(map(ints,line('死亡者数 (人)')))
    else:
        pairs=[re.findall(r'(\d+)\s*/\s*(\d+)',x) for x in line('重症 / 死亡者数 (人)')]
        severe=[[int(x[0]) for x in pr] for pr in pairs]
        deaths=[[int(x[1]) for x in pr] for pr in pairs]
    rate1=list(map(pct,line('重症化率 (%)')))
    rate2=list(map(pct,line('致死率 (%)')))
    data=(cases,severe,deaths,rate1,rate2)
    assert all(len(x)==len(groups) and all(len(z)==len(ages) for z in x) for x in data)
    tots={}
    for n,group in enumerate(groups):
        tots[group]=[sum(x[n][:10]) for x in (cases,severe,deaths)]
        for i,age in enumerate(ages):
            ref[wave,group,age]=tuple(x[n][i] for x in data)
    totals[wave]=tots
p=Path(sys.argv[1]); rows=list(csv.DictReader(p.open()))
seen=set(); c=defaultdict(int); errors=[]; rate_errors=[]; source_rate_errors=[]
for row in rows:
    w=row['wave']; age=row['age_group']; group=row['vaccination_status']; k=w,group,age
    assert k not in seen
    seen.add(k);a,b,d,q1,q2=ref[k]
    if (a,b,d)!=tuple(int(row[name]) for name in ('cases','severe_or_death','deaths')):errors.append(k)
    else:c[w]+=1
    doc,_,_,start,end,asof,region,status,_=cfg[w]
    assert [row[k] for k in ('start_date','end_date','outcome_as_of','region','analysis_status','source_url')]==[start,end,asof,region,status,'https://www.mhlw.go.jp/content/10900000/'+doc+'.pdf']
    for col,value,display in zip(('recomputed_severe_or_death_pct','recomputed_death_pct'),(b,d),(q1,q2)):
        if a:
            if not math.isclose(float(row[col]),100*value/a,abs_tol=1e-12):rate_errors.append((k,col))
            if Decimal(display)!=(Decimal(100)*value/a).quantize(Decimal('.01'),rounding=ROUND_HALF_UP):source_rate_errors.append((k,col,display,str((Decimal(100)*value/a).quantize(Decimal('.01')))))
        else:
            assert row[col]=='' and Decimal(display)==0
assert seen==ref.keys() and not errors and not rate_errors
print('Rows',dict(c),'source_rate_errors',source_rate_errors)
print('Totals',totals,'CSV SHA',hashlib.sha256(p.read_bytes()).hexdigest())
