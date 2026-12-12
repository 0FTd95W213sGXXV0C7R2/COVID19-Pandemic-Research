import csv, hashlib, json, pathlib, re, sys, unicodedata as U
# Usage: verify_h02_11_fy2020_region_csv.py plan.json candidate.jsonl official_csv_dir result.json
plan_path,cand_path,csv_dir,out=map(pathlib.Path,sys.argv[1:])
plan=json.loads(plan_path.read_text())
raw=cand_path.read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==plan['candidate_blob']
rows=[json.loads(x) for x in raw.decode().splitlines()]
ids=plan['ids']
assert len(rows)==plan['full_population']==213
def cell(x): return (x['codes']['@area'],x['codes']['@cat03'])
lookup={cell(x):x for x in rows}
assert len(lookup)==len(rows) and len(ids)==len({tuple(i) for i in ids})==21
def slim(s): return re.sub(r'\s+','',U.normalize('NFKC',s).replace('‐','-'))
sex={'総数Total':'100','総数Totalofmaleandfemale':'100','男Male':'110','女Female':'120'}
result=[]; sources=[]
for area,(file,officialname) in sorted(plan['source_map'].items()):
 f=csv_dir/(file+'.csv')
 raw=f.read_bytes()
 data=list(csv.reader(raw.decode('cp932').splitlines()))
 assert data[0][0]=='令和２年度 FY2020' and '15歳以上' in data[1][0]
 if area=='00000':
  assert '第2表-1' in slim(data[1][0])
 else:
  assert re.search(r'【\d+'+re.escape(officialname)+r'】$',slim(data[1][0]))
 ind=data.index(['Se34 自殺'])
 a={}
 if area=='00000':
  assert slim(data[9][1])=='総数Total'
  for i in (ind+1,ind+18,ind+35):
   assert len(data[i])==1 and slim(data[i+1][0])=='総数Total'
   a[sex[slim(data[i][0])]]=(i+2,2,data[i+1][1])
 else:
  hdr=next(row for row in data[:12] if len(row)==17 and 'Occupation' in row[0])
  assert slim(hdr[2])=='総数Total'
  for i in (ind+1,ind+17,ind+33):
   row=data[i]
   assert len(row)==17 and slim(row[1])=='総数Total'
   a[sex[slim(row[0])]]=(i+1,3,row[2])
 assert set(a)=={'100','110','120'}
 sources.append(dict(area_code=area,official_area=officialname,file=file,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),url=f'https://www.e-stat.go.jp/stat-search/files?stat_infid={file}',reused=area=='00000'))
 for sx,(row,column,b) in sorted(a.items()):
  assert [area,sx] in ids
  v=lookup[(area,sx)]
  assert (v['period'],v['table'],v['unit'],v['indicator'],v['age'],v['category'],v['cause'])==('2020年度','0004012624','人','死亡数','総数','総数','Se34_自殺')
  assert v['codes']['@time']=='2020100000' and v['codes']['@cat04']=='450' and v['codes']['@cat01']=='100' and v['codes']['@cat02']=='102'
  x=v['raw']
  if b.isdecimal() and x.isdecimal():
   verdict='MATCH_NUMERIC' if int(x)==int(b) and v['value']==int(b) else 'MISMATCH'
  else:
   verdict='MATCH_MARKER_LEXICAL' if b==x and b=='-' else 'MISMATCH'
  result.append(dict(area_code=area,area=v['area'],sex=v['sex'],file=file,row=row,column=column,db_value=x,publisher_value=b,verdict=verdict,prior_national_reprint=area=='00000'))
assert len(result)==len(ids)
out.write_text(json.dumps(dict(plan=plan['id'],sources=sources,results=result,population=213,checked=21,unreviewed=192),ensure_ascii=False,indent=2)+'\n')
print({k:sum(x['verdict']==k for x in result) for k in ('MATCH_NUMERIC','MATCH_MARKER_LEXICAL','MISMATCH')})
