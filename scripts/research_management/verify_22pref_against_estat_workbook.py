import pathlib,json,openpyxl,re,collections,hashlib,sys
from openpyxl.utils import get_column_letter
P=pathlib.Path('.')
plan=json.load(open('sample-plan.json'));selected=set(plan['selected_ids'])
wb=openpyxl.load_workbook(open('original','rb'),read_only=True,data_only=True,keep_links=False)
assert hashlib.sha256(P.joinpath('original').read_bytes()).hexdigest()==plan['original']['sha256']
assert wb.sheetnames==['第10表']
sheet=wb['第10表']; rows=sheet.iter_rows(values_only=True)
title=[next(rows) for _ in range(3)]
assert [r[1] for r in title]==['人口推計','第10表','都道府県，年齢（５歳階級），男女別人口']
headers=next(rows)
sex={'男女計':'000','男':'001','女':'002'}
areas=json.load(open('names.json'))
assert set(areas)==set(plan['eligiblePrefectures'])
ages={'総数':'01000','85歳以上':'04018',**{f'{i*5}～{i*5+4}歳':f'{i+1+1000:05d}' for i in range(17)}}
assert set(headers[8:27])==set(ages)
original={};notes=[]
for n,r in enumerate(rows,5):
 if r[0] is None and any(isinstance(x,str) and x.strip() for x in r):notes.append([n,*[x for x in r if isinstance(x,str) and x.strip()]])
 if r[3] not in areas or r[2]!='総人口':continue
 t=re.fullmatch(r'(20\d\d)年10月1日現在',str(r[1]))
 if not t or t[1] not in {'2017','2018','2019','2020'}:continue
 y=t[1]
 assert str(r[0])==y+'001010' and r[4].strip()==areas[r[3]] and r[5] in sex and r[6]=='人口' and r[7]=='千人'
 for j in range(8,27):
  k='|'.join((r[3],y,sex[r[5]],ages[headers[j]]))
  assert k not in original
  original[k]=(r[j],n,j+1)
# Optional repository checkout path: rederive inputs from all pinned candidate blobs.
if len(sys.argv)>1:
 root=pathlib.Path(sys.argv[1])
 inputs=[]
 seen=set()
 for rel,sha in plan['candidate']:
  buf=(root/rel).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(buf)).encode()+b'\x00'+buf).hexdigest()==sha
  for line,text in enumerate(buf.decode('utf-8').splitlines(),1):
   o=json.loads(text);c=o['codes'];k='|'.join(c[x] for x in ['@area','@time','@cat01','@cat03'])
   assert k in original and k not in seen
   assert o['item']=='A05-2' and o['table']=='0004021109' and c['@cat02']==c['@tab']=='001'
   assert o['unit']==c['@unit']=='千人' and o['area']==areas[c['@area']] and o['period']==c['@time']
   seen.add(k)
   if k in selected:
    inputs.append(dict(id=k,raw=o['raw'],value=o['value'],path=rel,line=line))
 assert seen==set(original)
else:
 inputs=json.load(open('sample-input.json'))
assert len(original)==plan['N'] and len(inputs)==len(selected)==plan['k'] and selected=={t['id'] for t in inputs}
result=[]
for it in sorted(inputs,key=lambda x:x['id']):
 v,n,j=original[it['id']]
 status='MATCH' if type(v) is int and it['raw']==str(v) and it['value']==v else ('INDETERMINATE' if v is None else 'MISMATCH')
 result.append({**it,'official':v,'sourceCell':f'{get_column_letter(j)}{n}','status':status})
out=dict(N=plan['N'],k=plan['k'],counts=dict(collections.Counter(r['status'] for r in result)),rows=result,workbookSha256=plan['original']['sha256'],workbookNotes=notes,sampleByPrefecture=dict(collections.Counter(k.split('|')[0] for k in sorted(selected))),sampleByYear=dict(collections.Counter(k.split('|')[1] for k in sorted(selected))))
P.joinpath('audit-result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='rows'},ensure_ascii=False))
