import pathlib,json,openpyxl,re,collections,hashlib
from openpyxl.utils import get_column_letter
P=pathlib.Path('.')
plan=json.load(open('sample-plan.json'));selected=set(plan['selected_ids'])
wb=openpyxl.load_workbook(open('original','rb'),read_only=True,data_only=True,keep_links=False)
assert hashlib.sha256(P.joinpath('original').read_bytes()).hexdigest()==plan['official']['sha256']
assert wb.sheetnames==['第10表']
sheet=wb['第10表']; rows=sheet.iter_rows(values_only=True)
title=[next(rows) for _ in range(3)]
assert [r[1] for r in title]==['人口推計','第10表','都道府県，年齢（５歳階級），男女別人口']
headers=next(rows)
sex={'男女計':'000','男':'001','女':'002'}
areas={'11000':'埼玉県','12000':'千葉県','13000':'東京都','14000':'神奈川県'}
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
target={}
for path in sorted(P.glob('R251_A05_2_*.jsonl')):
 for n,l in enumerate(path.read_text().splitlines(),1):
  o=json.loads(l);c=o['codes'];assert o['table']=='0004021109' and c['@cat02']==c['@tab']=='001' and o['unit']==c['@unit']=='千人' and o['area']==areas[c['@area']] and o['period']==c['@time']
  k='|'.join(c[x] for x in ['@area','@time','@cat01','@cat03']);assert k not in target
  target[k]=(o['raw'],o['value'],path.name,n)
assert set(original)==set(target) and len(target)==912 and len(selected)==235 and selected.issubset(target)
def cmp(k):
 v,n,j=original[k]; raw,value,f,ln=target[k]
 status='MATCH' if type(v) is int and raw==str(v) and value==v else ('INDETERMINATE' if v is None else 'MISMATCH')
 return {'id':k,'sourceCell':f'{get_column_letter(j)}{n}','official':v,'targetRaw':raw,'targetValue':value,'targetFile':f,'targetLine':ln,'status':status}
rows=[cmp(k) for k in sorted(selected)]; counts=dict(collections.Counter(r['status'] for r in rows));out={'sheet':sheet.title,'sourceSha256':hashlib.sha256(P.joinpath('original').read_bytes()).hexdigest(),'sourceBytes':P.joinpath('original').stat().st_size,'scopeExpected':912,'sampleExpected':235,'counts':counts,'rows':rows,'workbookFootnotes':notes,'samplingByYear':dict(collections.Counter(k.split('|')[1] for k in selected)),'samplingByPrefecture':dict(collections.Counter(k.split('|')[0] for k in selected))}
if counts.get('MISMATCH',0):out['expanded']=[cmp(k) for k in sorted(target)];out['expandedCounts']=dict(collections.Counter(r['status'] for r in out['expanded']))
P.joinpath('audit-result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('rows','expanded')},ensure_ascii=False))
