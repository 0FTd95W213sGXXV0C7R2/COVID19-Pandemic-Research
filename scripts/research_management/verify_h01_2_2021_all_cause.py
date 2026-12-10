import csv,re,json,hashlib,pathlib,collections
def parts(s):
 return s.strip().replace('　',' ').split()
a=pathlib.Path('original.csv').read_bytes()
assert not b'<!DOCTYPE' in a
rs=list(csv.reader(a.decode('cp932').splitlines()))
assert rs[0][:2]==['令和３年','人口動態統計'] and '下巻' in rs[1][0] and '第４表' in rs[1][0]
head=rs[2]
cols=[]
for j,col in enumerate(head):
 m=re.fullmatch(r'(\d{2}) (.+)',col)
 if m and 1<=int(m[1])<=47: cols.append((j,m[1],m[2]))
assert [x[1] for x in cols]==[str(i).zfill(2) for i in range(1,48)]
pdf=pathlib.Path('summary.txt').read_text()
assert '第３表－１' in pdf and re.search(r'死\s+亡\s+数\s*（人）',pdf)
refs={}
for i,l in enumerate(pdf.splitlines(),1):
 f=re.split(r' {2,}',l.strip())
 if len(f)>=11 and re.fullmatch(r'[\d][\d ]*',f[-7]):
  k=''.join(''.join(parts(q)) for q in f[:-10])
  if k=='全国': continue
  if any(k==re.sub(r'[都府県]$','',c[2]) for c in cols):
   assert k not in refs, (k,f)
   refs[k]=(i,[v.replace(' ','') for v in f[-7:-4]])
assert len(refs)==47,(len(refs),list(refs))
sex=['総数','男','女']
slabel=lambda x: ''.join(parts(x))[0]
assert ''.join(parts(rs[3][0]))=='総数'
assert [slabel(rs[i][1]) for i in range(3,6)]==['総','男','女']
e=[]
for j,c,n in cols:
 k=re.sub(r'[都府県]$','',n)
 pi,ref=refs[k]
 for offset in range(3):
  v=rs[3+offset][j]
  e.append(dict(code=c,prefecture=n,sex=sex[offset],csv_row=4+offset,csv_column=j+1,pdf_page=1,pdf_extracted_row=pi,value=v,reference=ref[offset],match=v==ref[offset]))
assert len(e)==141
groups=[r for r in rs[3:] if len(r)==len(head) and r[1] and slabel(r[1]) in '総男女']
assert len(groups)%3==0 and all([slabel(x[1]) for x in groups[i:i+3]]==['総','男','女'] for i in range(0,len(groups),3))
marks=collections.Counter('numeric' if re.fullmatch(r'[0-9]+',r[j]) else r[j] for r in groups for j,c,n in cols)
assert set(marks)<=set(('numeric','-','・','.',' .','．')), marks
print(json.dumps({'matches':sum(x['match'] for x in e),'tested':len(e),'scope':dict(areas=47,causes=len(groups)//3,sex=3,coordinates=sum(marks.values()),literal_counts=marks),'evidence':e},indent=2,ensure_ascii=False))
