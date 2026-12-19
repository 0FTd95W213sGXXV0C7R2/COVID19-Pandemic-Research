import csv,io,zipfile,re,json,sys
from datetime import datetime
from collections import defaultdict,Counter
from pathlib import Path
z,src,out=map(Path,sys.argv[1:])
days=defaultdict(set)
with zipfile.ZipFile(z) as f:
 for r in csv.DictReader(io.TextIOWrapper(f.open('japan.csv'),encoding='utf-8-sig')):
    day=datetime.strptime(r['endtime'].split()[0],'%d/%m/%Y').date().isoformat()
    for g in (r['region'],'Japan'):days[r['qweek'],g].add(day)
contents=src.read_bytes(); lines=contents.splitlines(keepends=True)
change=Counter();affected=set();result=[lines[0]]
for b in lines[1:]:
 x=next(csv.reader([b.decode('utf-8')]))
 key=(x[1],x[4]); expected=(min(days[key]),max(days[key]))
 assert (x[2],x[3])==(min(days[x[1],'Japan']),max(days[x[1],'Japan']))
 m=re.match(rb'^([^,]+,[^,]+,)(\d{4}-\d{2}-\d{2}),(\d{4}-\d{2}-\d{2})(,.*)',b,re.S)
 assert m and tuple(q.decode('ascii') for q in m.group(2,3))==tuple(x[2:4])
 for idx,date in enumerate(expected,2):
    if x[idx]!=date:change[idx]+=1;affected.add(key)
 result.append(m[1]+expected[0].encode()+b','+expected[1].encode()+m[4])
out.write_bytes(b''.join(result))
print(json.dumps(dict(fields=change,affected_region_waves=len(affected),affected_waves=len({w for w,r in affected}))))
