import sys
import csv, json, pathlib, hashlib, unicodedata as U, re, collections, decimal, datetime
p=pathlib.Path
# Usage: python verify_h02_11_fy2020_industry_csv.py CANDIDATE COUNTS RATES PRIOR_OCCUPATION_RESULT OUTPUT
candidate,counts,rates,prior,output=map(p,sys.argv[1:])
assert hashlib.sha1(f'blob {len(candidate.read_bytes())}\0'.encode()+candidate.read_bytes()).hexdigest()=='c13c2b14331cf5588fbd8f87f57ed12552c5b373'
def simple(s):
 s=U.normalize('NFKC',s).replace(' ','')
 return re.sub(r'(?<=[歳])Years$|(?<=[上])andover$|(?<=[数])Total(?:ofmaleandfemale)?$|(?<=[業])(?:Primary|Secondary|Tertiary)$|(?<=詳)Sectorofindustrynotstated$|(?<=[職])Non-employed$|(?<=詳)Notstated$|(?<=\))Employed$|(?<=[男女])(?:Male|Female)$','',s)
def label(s): return re.sub(r'^([A-T])_?',r'\1',simple(s))
ref={}
sources=[]
for id,rate in [('000040024837',False),('000040024838',True)]:
 fn=rates if rate else counts; raw=fn.read_bytes()
 rows=list(csv.reader(raw.decode('cp932').splitlines()))
 assert rows[0][0]=='令和２年度 FY2020' and '15歳以上' in rows[1][0] and '性・産業' in rows[1][0]
 hdr=rows[13 if rate else 9]; start=rows.index(['Se34 自殺'])
 for i,row in enumerate(rows[start+1:],start+2):
  if len(row)==1:
   sex=simple(row[0]); assert sex in ('総数','男','女'),(i,row)
   continue
  assert len(row)==16
  for col,value in enumerate(row[1:],1):
   adjusted=rate and col==1
   measure='年齢調整死亡率' if adjusted else '死亡率' if rate else '死亡数'
   age='総数' if adjusted else simple(hdr[col]).replace('~','～')
   key=(measure,age,label(row[0]),sex)
   assert key not in ref,key
   ref[key]=(id,i,col+1,value)
 sources.append(dict(id=id,sha256=hashlib.sha256(raw).hexdigest(),size=len(raw),blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()))
cand=[json.loads(x) for x in candidate.read_text().splitlines()]
assert len(cand)==2340
evidence=[]; seen=set()
for r in sorted(cand,key=lambda r:tuple(r['codes'][k] for k in ('@time','@cat04','@tab','@cat01','@cat02','@cat03'))):
 assert r['item']=='H02-11' and r['table']=='0004012626' and r['period']=='2020年度' and r['cause']=='Se34_自殺'
 assert r['unit']==('人' if r['indicator']=='死亡数' else '人口10万対') and r['unit']==r['codes']['@unit']
 key=(r['indicator'],r['age'],label(r['category']),r['sex'])
 assert key not in seen,key
 seen.add(key)
 c=ref.get(key); a=r['raw']
 if c:
  b=c[-1]
  num=lambda s:re.fullmatch(r'-?\d+(?:\.\d+)?',s)
  if num(a) and num(b): status='MATCH_NUMERIC' if decimal.Decimal(a)==decimal.Decimal(b) and decimal.Decimal(str(r['value']))==decimal.Decimal(b) else 'MISMATCH'
  elif a==b: status='MATCH_MARKER_LEXICAL'
  elif not num(a) and not num(b): status='INDETERMINATE_MARKER'
  else: status='MISMATCH'
 else: status='INDETERMINATE_ABSENT_COORDINATE'
 evidence.append([*key,a,c,status])
print('ref',len(ref),'unreviewed_comparator',len(set(ref)-seen))
print('counts',collections.Counter((r[0],r[-1]) for r in evidence))
print('marker pair',collections.Counter((r[4],r[5][-1] if r[5] else None) for r in evidence if r[-1]!='MATCH_NUMERIC'))
print('diff', [r for r in evidence if r[-1] in ('MISMATCH','INDETERMINATE_ABSENT_COORDINATE')][:8])
out=dict(sources=sources,candidate_count=len(cand),ref_count=len(ref),counts=dict(collections.Counter(r[-1] for r in evidence)),checked_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds'),columns=['measure','age','normalized_occupation_label','sex','db_raw','csv [file_id,row,column,raw]','verdict'],evidence=evidence)
prior_rows=json.loads(prior.read_text())['evidence']
prior_keys={(j[0],j[1],j[2],j[3]):j for j in prior_rows if j[2] in ('総数','就業者総数(有職)','無職','不詳')}
dups=[j for j in evidence if tuple(j[:4]) in prior_keys]
assert all(j[4]==prior_keys[tuple(j[:4])][4] for j in dups), 'republication aggregate conflict'
out['repeated_occupation_aggregates']={'rows':len(dups),'numeric':sum(x[-1]=='MATCH_NUMERIC' for x in dups),'markers':sum(x[-1]=='MATCH_MARKER_LEXICAL' for x in dups),'keys':[x[:4] for x in dups]}
out['candidate_table']='0004012626'
out['source_role']='Publisher files independent of archived API projection; not API original response bytes.'
print('repeated',len(dups),out['repeated_occupation_aggregates']['numeric'])
output.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
