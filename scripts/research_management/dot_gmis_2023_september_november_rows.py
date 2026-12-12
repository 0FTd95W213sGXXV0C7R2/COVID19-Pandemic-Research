# Run in a directory containing official 001170005.csv and 001183713.csv.
import csv,collections as c,json,hashlib,pathlib
o={}; m={}
for d,f,raw_date in [('2023-09-06','001170005','2023/9/6'),('2023-11-01','001183713','2023/11/1')]:
 p=pathlib.Path(f+'.csv'); b=p.read_bytes(); rows=list(csv.reader(p.open(encoding='cp932',newline=''))); h=rows[20]
 assert len(h)==12 and h[4:11]==['医療機関コード','医療機関名','報告状況','実績日','確保病床数','即応病床数','入院中'], h
 data=rows[21:]; a={}; status=c.Counter(); dates=c.Counter(); fields=c.defaultdict(c.Counter); codeonly=c.Counter(); nonzero_no=0;key_anomaly=c.Counter(); exempt=0
 for ri,r in enumerate(data,22):
  assert len(r)==12
  pref,code,st,date=r[0],r[4],r[6],r[7]
  status[st]+=1;dates[date]+=1
  if (pref,code) in a: key_anomaly['duplicate']+=1
  if not pref or not code: key_anomaly['blank']+=1
  if not code.isdigit(): key_anomaly['nonnumeric']+=1
  if not pref.isdigit(): key_anomaly['prefecture_label']+=1
  a[(pref,code)]=(st,ri);codeonly[code]+=1
  if st=='未報告' and any(x.isdigit() and int(x)>0 for x in r[8:11]): nonzero_no+=1
  if st=='報告済み' and all(x=='0' for x in r[8:11]): exempt+=1
  for v,metric in zip(r[8:11],h[8:11]):
   v=v.strip(); cls='blank' if not v else 'zero' if v.isdigit() and int(v)==0 else 'positive' if v.isdigit() and int(v)>0 else 'symbol:'+v
   fields[metric][st+'/'+cls]+=1
 o[d]={'sourceBytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'gitBlob':hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest(),'N':len(data),'byStatus':status,'dates':dates,'keyAnomalies':key_anomaly,'duplicateCodeWithoutPrefecture':sum(v-1 for v in codeonly.values()),'nonreportWithPositiveHistoricalValue':nonzero_no,'reportedWithThreeZeroes':exempt,'fields':fields,'prefectureCount':len({k[0] for k in a})}
 m[d]=a
a,b=m.values(); both=set(a)&set(b)
pc={}
for pref in sorted({k[0] for k in a}|{k[0] for k in b}):
 x={k for k in a if k[0]==pref};y={k for k in b if k[0]==pref}
 pc[pref]=[len(x),len(y),len(x&y),len(x-y),len(y-x)]
print(json.dumps({'snapshots':o,'sameKeyOverlap':len(both),'septemberOnly':len(set(a)-set(b)),'novemberOnly':len(set(b)-set(a)),'commonReportedBoth':sum(a[k][0]==b[k][0]=='報告済み' for k in both),'prefecturesColumnOrder':['September','November','common','SeptemberOnly','NovemberOnly'],'byPrefecture':pc},ensure_ascii=False))
