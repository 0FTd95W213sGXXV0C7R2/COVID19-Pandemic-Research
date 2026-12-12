from pathlib import Path
from decimal import Decimal
import re,json,hashlib
codes={'平成29':2017,'平成30':2018,'令和元':2019,'令和2':2020,'令和3':2021,'令和4':2022,'令和5':2023,'令和6':2024}
classes=['zero','1_to_lt60','60_to_lt420','ge420']
sources=[]
for label,page in [('R6',6),('R7',8)]:
 path=Path(label+'.pdf')
 lines=Path(label.lower()+'page.txt').read_text().splitlines()
 found={};group=0;chart=False
 for i,line in enumerate(lines):
  if '総運動時間の経年変化' in line:chart=True
  if not chart:continue
  if re.match(r'^\s*中学校\s*●男子',line):group=1
  if group and 'との関連' in line and ('８' in line or '8' in line):break
  if not re.match(r'^\s*(平成\d+|令和[元\d]+)年度',line):continue
  ms=list(re.finditer(r'(平成\d+|令和[元\d]+)年度',line))
  if not ms or ms[0][1] not in codes:continue
  assert len(ms)==2 and ms[0][1]==ms[1][1],(label,i+1,line)
  year=codes[ms[0][1]]
  a=re.findall(r'\d+\.\d+',line[ms[0].end():ms[1].start()])
  b=re.findall(r'\d+\.\d+',line[ms[1].end():])
  callout=None
  if year==2020:
   assert a==b==[]; a=b=[None]*4
  elif group:
   assert len(a)==3 and len(b)==4,(label,i+1,a,b)
   mm=re.fullmatch(r'\s*(\d+\.\d+)\s*',lines[i-1]); assert mm,(label,i+1)
   # Right-side annotation leader points to the second segment (1–<60 min).
   a.insert(1,mm[1]);callout=i
  else: assert len(a)==len(b)==4,(label,i+1,a,b)
  for sex, vals in [('M',a),('F',b)]:
   for j,(k,x) in enumerate(zip(classes,vals)):
    key=f"{year}|{['ES5','JHS2'][group]}{sex}|{k}";assert key not in found
    found[key]=dict(value=x,line=i+1,callout_line=callout if sex=='M' and j==1 else None)
 assert len(found)==128,(label,len(found))
 sources.append(dict(year=label,pdf_page=page,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,records=found))
a,b=[s['records'] for s in sources];assert set(a)==set(b)
vals=[];sums={}
for k in sorted(a):
 y,g,cat=k.split('|');z,t=a[k],b[k]
 same=z['value']==t['value'];v=t['value']
 assert (int(y)==2020)==(v is None)
 vals.append(dict(id=k,fiscal_year=int(y),group=g,band=cat,value=v,state='SURVEY_NOT_CONDUCTED' if v is None else 'PUBLISHED',same=same,r6_layout_line=z['line'],r7_layout_line=t['line'],r6_callout_line=z['callout_line'],r7_callout_line=t['callout_line']))
 if v is not None:
  q=y+'|'+g
  sums[q]=sums.get(q,Decimal(0))+Decimal(v)
assert all(abs(x-100)<=Decimal('0.2') for x in sums.values())
print(json.dumps(dict(records=vals,sources=[{k:v for k,v in a.items() if k!='records'} for a in sources],sums={k:str(v) for k,v in sums.items()}),ensure_ascii=False))
