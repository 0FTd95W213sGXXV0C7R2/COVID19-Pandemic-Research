import json,re,hashlib,pathlib,collections
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
m=json.load(open('manifest.json')); book=pathlib.Path('book.xlsx')
assert hashlib.sha256(book.read_bytes()).hexdigest()==m['sha256']
w=load_workbook(book,data_only=True,read_only=False)[m['sheet']]
p=pathlib.Path('tables.txt').read_text().split('\f')
assert '第２表' in p[0] and '第３表' in p[1] and '日本人人口' in p[0].splitlines()[0]
assert all('2023年10月１日' in pg.splitlines()[0] and re.search(r'単位\s+千人',pg) for pg in p[:2])
def extract(pg,n):
 result={}
 for i,s in enumerate(pg.splitlines(),1):
  mat=re.fullmatch(r'\s*(\d{2})\s+([^\d]+?)\s+([\d,. ]+?)\s*',s)
  if not mat:continue
  code,name,vals=mat.groups()
  vs=vals.split()
  assert len(vs)==n and code not in result,(code,vs)
  result[code]=(i,re.sub(r'\s','',name),[v.replace(',','') for v in vs])
 assert sorted(result)==[f'{x:02}' for x in range(1,48)]
 return result
t2,t3=extract(p[0],8),extract(p[1],12)
sex=['男女計','男','女']; groups=[('15歳未満',17,19),('15～64歳',20,29),('65歳以上',30,34),('75歳以上',32,34)]
anchors=[]; rounding=[]
for code,name,pop,s,row in m['keys']:
 assert [w.cell(row,j).value for j in [9,10,11,13,15]]==['2023年10月1日現在',pop,code,s,'千人']
 assert w.cell(row,12).value.strip()==name
 k=code[:2]; sidx=sex.index(s)
 line,n,vals=t2[k]
 assert n==name,(k,n,name)
 value=w.cell(row,16).value
 official=int(vals[(0 if pop=='総人口' else 4)+sidx])
 anchors.append(dict(code=code,place=name,population=pop,sex=s,coordinate=f'P{row}',pdfPage=3,pdfTextRow=line,value=value,official=official,match=value==official))
 if pop!='総人口':continue
 line,n,vals=t3[k]; assert n==name,(k,n,name)
 for idx,(age,start,end) in enumerate(groups):
  raw=[w.cell(row,j).value for j in range(start,end+1)]
  ref=int(vals[4*sidx+idx]);summed=sum(raw)
  rounding.append(dict(code=code,place=name,sex=s,age=age,coordinates=f'{get_column_letter(start)}{row}:{get_column_letter(end)}{row}',pdfPage=4,pdfTextRow=line,summed=summed,published=ref,difference=summed-ref))
assert len(anchors)==len({(a['code'],a['population'],a['sex']) for a in anchors})==282 and len(rounding)==564
print(json.dumps(dict(matches=sum(x['match'] for x in anchors),absolute_differences=collections.Counter(abs(x['difference']) for x in rounding),anchors=anchors,rounding=rounding),ensure_ascii=False))
