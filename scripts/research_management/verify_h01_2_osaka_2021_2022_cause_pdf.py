#!/usr/bin/env python3
# Place both saved CSV originals and both publisher PDFs/text renderings in h01-osaka-2021-2022; use pdftotext -layout for the text.
from pathlib import Path
import csv,io,re,unicodedata,collections,json,hashlib
p=Path('h01-osaka-2021-2022')
jobs=[[2021,"000032235986","r03c08_2","6f883754cc9866e1faa4d8e973fe10b86017636b0279ee6e736905138af17e9b"],[2022,"000040098343","r04c08","46642d69b03af902282f4b4a329c71f5ce9c721b9f34f04c1cd32e15d99ed3da"]]
result=[]
for y,f,pdf,pinned in jobs:
 b=(p/(f+'_fileKind1.csv')).read_bytes()
 assert hashlib.sha256(b).hexdigest()==pinned
 rows=list(csv.reader(io.StringIO(b.decode('cp932'))))
 col,=[i for i,x in enumerate(rows[2]) if x.startswith('27 ') and '大阪' in x]
 a={}
 for i in range(3,len(rows),3):
  block=rows[i:i+3]
  assert [x[1] for x in block]==['総数','男　Ｍ．','女　Ｆ．']
  m=re.match(r'^(\d{5})',block[0][0])
  k=m[1] if m else '00000'
  assert k not in a
  a[k]=[i+1,[x[col] for x in block]]
 assert len(a)==137
 lines=(p/(pdf+'.txt')).read_text().split('\f')
 cm={}
 for pg,s in enumerate(lines,1):
  if not s.strip(): continue
  assert 'R0'+str(y-2018) in unicodedata.normalize('NFKC',s) and re.search(r'C-\s*8',s) and '死因別死亡数' in s
  m=re.search(r'^総\s*数[^\S\n]+(\S.*)$',s,re.M)
  assert m
  hdr=s[:m.start()]
  codes=[unicodedata.normalize('NFKC',v) for v in re.findall(r'(?<!\d)[０-９]{5}(?!\d)',hdr)]
  if pg==1: codes=['00000']+codes
  vals=re.sub(r'(?<=\d),[ \t]+(?=\d{3}(?:\D|$))',',',m[1]).split()
  assert len(vals)==3*len(codes) and re.search(r'総\s*数\s+男\s+女',hdr)
  for j,k in enumerate(codes):
   assert k not in cm
   cm[k]=[pg,vals[j*3:j*3+3]]
 assert a['00000'][1]==[v.replace(',','') for v in cm['00000'][1]]
 ev=[]
 for k,(row,vs) in a.items():
  if k=='00000': continue
  pg,ws=cm.get(k,[None,[None]*3])
  for m,(v,w) in enumerate(zip(vs,ws)):
   if w is None: s='NO_COLUMN'
   elif v.isascii() and v.isdecimal() and re.fullmatch(r'[0-9,]+',w):
    s='NUMERIC_MATCH' if v==w.replace(',','') else 'NUMERIC_DIFF'
   elif v=='-' and w=='-': s='DASH_MATCH'
   elif v.strip() in ('.','・') and w=='-': s='MARKER_NOT_EQUIVALENT'
   else: s='UNEXPLAINED'
   ev.append([k,['総数','男','女'][m],row+m,col+1,pg,v,w,s])
 result.append({'year':y,'pdfPages':sum(bool(s.strip()) for s in lines),'source':{'url':'https://www.pref.osaka.lg.jp/documents/4370/'+pdf+'.pdf','sha256':hashlib.sha256((p/(pdf+'.pdf')).read_bytes()).hexdigest(),'bytes':(p/(pdf+'.pdf')).stat().st_size},'counts':dict(collections.Counter(x[-1] for x in ev)),'extraComparatorCodes':sorted(cm.keys()-a.keys()),'allCauseForIdentityOnly':a['00000'][1],'cases':ev})
print(json.dumps(result,ensure_ascii=False,separators=(',',':')))

