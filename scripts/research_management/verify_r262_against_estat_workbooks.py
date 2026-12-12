import json, pathlib, hashlib, collections, sys
import openpyxl
from openpyxl.utils import get_column_letter as col

root=pathlib.Path(sys.argv[1])
plan=json.load(open('sample-plan.json'))
areas=plan['names']
years=plan['timeToYear']
sex={'男女計':'000','男':'001','女':'002'}
ages={'総数':'01000','85歳以上':'04018',**{f'{i*5}～{i*5+4}歳':f'{i+1001:05d}' for i in range(17)}}
orig={}
for time,year in years.items():
 spec=plan['originals'][year]
 file=root/f'{year}.xlsx'
 if not file.exists():file=root/spec['path']
 assert hashlib.sha256(file.read_bytes()).hexdigest()==spec['sha256']
 s=openpyxl.load_workbook(file,read_only=True,data_only=True,keep_links=False)['第10表']
 header=next(s.iter_rows(min_row=7,max_row=7,values_only=True))
 assert header[8:15]==('時点','人口区分','都道府県コード','地域','性別','区分','単位')
 assert set(header[15:34])==set(ages)
 for row, r in enumerate(s.iter_rows(min_row=8,values_only=True),8):
  if r[9]!='総人口' or r[10] not in areas:continue
  assert r[8]==f'{year}年10月1日現在' and str(r[7])==year+'001010' and r[11].strip()==areas[r[10]]
  assert r[12] in sex and r[13]=='人口' and r[14]=='千人'
  for idx in range(15,34):
   k='|'.join((r[10],time,sex[r[12]],ages[header[idx]]))
   assert k not in orig
   orig[k]=(r[idx],f'{col(idx+1)}{row}',year)
assert len(orig)==912
if len(sys.argv)>2:
 repo=pathlib.Path(sys.argv[2])
 source=[]
 for path,sha in plan['candidate']:
  data=(repo/path).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==sha
  for n,line in enumerate(data.decode().splitlines(),1):
   o=json.loads(line);c=o['codes'];k='|'.join(c[q] for q in ['@area','@time','@cat01','@cat02'])
   assert o['item']=='A05-2' and o['table']=='0003448237' and o['population']=='総人口'
   assert c['@tab']==c['@cat03']=='001' and o['unit']==c['@unit']=='千人'
   assert o['area']==areas[c['@area']] and str(o['period'])==years[c['@time']]
   source.append(dict(id=k,raw=o['raw'],value=o['value'],path=path,line=n))
else:
 source=json.load(open('candidate.json'))
data={x['id']:x for x in source}
assert len(data)==len(source)==912 and set(data)==set(orig)
selected=set(plan['selected_ids'])
eligible=set(data)-set(plan['excludedIds'])
assert len(eligible)==plan['N'] and len(selected)==plan['k'] and selected<=eligible
def match(k):
 r=data[k];x,cell,year=orig[k]
 status='MATCH' if type(x) is int and r['raw']==str(x) and r['value']==x else ('INDETERMINATE' if x is None else 'MISMATCH')
 return {**r,'sourceCell':cell,'sourceYear':year,'official':x,'status':status}
out={'rows':[match(k) for k in sorted(selected)]}
out['counts']=dict(collections.Counter(x['status'] for x in out['rows']))
if out['counts'].get('MISMATCH',0):
 out['expanded']=[match(k) for k in sorted(eligible)]
 out['expandedCounts']=dict(collections.Counter(x['status'] for x in out['expanded']))
pathlib.Path('audit-result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(out['counts'],out.get('expandedCounts'))
