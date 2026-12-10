import re,json,hashlib,unicodedata,pathlib
targets={'10601','10602','10603','22200'}
anchors={'00000','10600','22000','22100','02113','02114','02115','15000'}
data=[]
for y,f in [(2019,'r01c11a_2'),(2020,'r02c11a_2'),(2021,'r03c11a_2'),(2022,'r04c11a')]:
 parsed={}
 for page,p in enumerate(pathlib.Path(f+'.txt').read_text().split('\f'),1):
  if not p.strip(): continue
  assert 'R0'+str(y-2018) in unicodedata.normalize('NFKC',p) and re.search(r'C-\s*11',p) and '市町村別' in p
  m=re.search(r'^総\s*数[^\S\n]+(\S.*)$',p,re.M)
  assert m,(y,page)
  hdr=p[:m.start()]
  codes=[unicodedata.normalize('NFKC',v) for v in re.findall(r'(?<!\d)[０-９]{5}(?!\d)',hdr)]
  if page==1: codes=['00000']+codes
  vals=re.sub(r'(?<=\d),[ \t]+(?=\d{3}(?:\D|$))',',',m[1]).split()
  assert len(vals)==3*len(codes) and re.search(r'総\s*数\s+男\s+女',hdr),(y,page,len(vals),codes)
  for j,k in enumerate(codes):
    assert k not in parsed
    parsed[k]=dict(page=page,display=vals[j*3:j*3+3])
 blob=pathlib.Path(f+'.pdf').read_bytes()
 data.append(dict(year=y,publisher_url='https://www.pref.osaka.lg.jp/documents/4370/'+f+'.pdf',sha256=hashlib.sha256(blob).hexdigest(),bytes=len(blob),observed_codes=len(parsed),target_codes_present=sorted(targets&parsed.keys()),target_codes_absent=sorted(targets-parsed.keys()),anchors={k:v for k,v in parsed.items() if k in anchors|targets}))
print(json.dumps(data,ensure_ascii=False,indent=2))
