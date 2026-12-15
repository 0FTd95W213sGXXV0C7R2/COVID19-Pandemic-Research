import base64,csv,hashlib,json,io
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
p=Path('data/audits/R331_NEW_SOURCE_TRIAL.json')
j=json.loads(p.read_text())
r=json.loads(j['original_readback']['content'])
b=base64.b64decode(r['base64'],validate=True)
sha=hashlib.sha256(b).hexdigest()
assert sha==j['original_sha256']==r['chunkSha256'] and len(b)==658
raw=Path('data/raw/estat/000040166001.csv')
raw.parent.mkdir(parents=True,exist_ok=True)
if raw.exists(): assert raw.read_bytes()==b
else: raw.write_bytes(b)
rows=list(csv.reader(io.StringIO(raw.read_bytes().decode('cp932'),newline=''),strict=True))
page=json.loads(j['parsed_page']['text'])
assert len(rows)==10 and all(len(x)==8 for x in rows)
assert rows==[x['cells'] for x in page['items']]
assert '2023' in rows[0][0] and '１１月' in rows[0][0]
assert '新型コロナウイルス感染症' in rows[9][1]
assert rows[8][2:]==['（人）']*6
v=list(map(int,rows[9][2:]))
assert v[0]-v[1]==v[2] and v[3]-v[4]==v[5]
out=Path('data/metadata/estat/r332_000040166001_candidate.json')
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps([{'source_sha256':sha,'source_row':10,'source_column':i+3,'period':rows[6][i+2],'category':rows[7][i+2],'raw_value':rows[9][i+2],'value':x,'unit':'人','status':'candidate_not_adopted'} for i,x in enumerate(v)],ensure_ascii=False,indent=2),encoding='utf-8')
audit=Path('data/audits/R332_INDEPENDENT_CSV_QA.json')
audit.write_text(json.dumps({'recorded_at_jst':datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(),'source_url':j['source'],'acquired_at_jst':'2026-12-12T17:23:17.978+09:00','raw_path':str(raw),'sha256':sha,'bytes':len(b),'cells':80,'numeric_cells':6,'mismatches':0,'arithmetic_checks':2,'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'index':'REPAIR_REQUIRED','technical':'PASS','item_qa':'HOLD','new_downloads':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(audit.read_text())
