import csv,re,json,hashlib
from pathlib import Path
def numbers(t):return [int(x.replace(',','')) for x in re.findall(r'\d{1,3},\d{3}',t)]
src={}
pages=[('2021np.pdf',30,[(2021,m) for m in range(4,11)]),('2022np.pdf',31,[(2021,m) for m in range(10,13)]+[(2022,m) for m in range(1,4)]),('2022np.pdf',32,[(2022,m) for m in range(4,11)])]
weeks={}
for f,p,months in pages:
 lines=Path(f'{f}.{p}.txt').read_text().splitlines()
 ns=[numbers(l) for l in lines[31:34]]
 assert all(len(x)==len(months) for x in ns)
 src[f'{f}#{p}']=dict(sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest(),text_lines='32-34',months=months,cells=ns)
 weeks.update({f'{y}-{m:02}-01':dict(zip(('0-14','15-64','65+','0-64'),(*v,v[0]+v[1]))) for (y,m),v in zip(months,zip(*ns))})
y23='\n'.join(Path('2023gaiyou.pdf.4.txt').read_text().splitlines()[:16])
vals=[]
for label in ['15歳未満人口は','15～64歳人口は','65歳以上人口は']:
 v=re.search(label+r'\s*(\d+)万(\d+)千人',re.sub(r'\s+','',y23))
 assert v; vals.append(int(v[1])*10+int(v[2]))
weeks['2023-10-01']=dict(zip(('0-14','15-64','65+','0-64'),(*vals,sum(vals[:2]))))
src['2023gaiyou.pdf#4']=dict(sha256=hashlib.sha256(Path('2023gaiyou.pdf').read_bytes()).hexdigest(),text_lines='11-13',cells=vals)
issues=[]; counts={}
for f in ['monthly','annual']:
 rows=list(csv.DictReader(open(f+'.csv')))
 assert len({(r['date'],r['age_group']) for r in rows})==len(rows)
 counts[f]=len(rows)
 for r in rows:
  assert [r[k] for k in ['region','unit','population_scope','analysis_status']]==['Japan','thousand_persons','all_residents','NOT_AUTHORIZED']
  v=weeks[r['date']][r['age_group']]
  if v!=int(r['value']): issues.append([f,r['date'],r['age_group'],int(r['value']),v])
print(json.dumps(dict(counts=counts,issues=issues,source_data=src),ensure_ascii=False))
