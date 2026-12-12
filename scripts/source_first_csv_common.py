import argparse,base64,csv,hashlib,io,json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
def run(config):
 c=json.loads(Path(config).read_text()); j=json.loads(Path(c['receipt']).read_text())
 r=json.loads(j['original_readback']['content']); b=base64.b64decode(r['base64'],validate=True)
 sha=hashlib.sha256(b).hexdigest()
 if sha!=j['original_sha256'] or sha!=r['chunkSha256'] or len(b)!=r['originalBytes']: raise ValueError('original integrity')
 page=json.loads(j['parsed_page']['text'])
 rows=list(csv.reader(io.StringIO(b.decode(c['encoding']),newline=''),delimiter=c['delimiter'],strict=True))
 if rows!=[x['cells'] for x in page['items']] or len(rows)!=page['totalRows'] or sum(map(len,rows))!=page['totalCells'] or page['nextRow'] is not None: raise ValueError('coverage or value mismatch')
 records=[{'row':i+1,'column':k+1,'raw_value':v,'source_sha256':sha} for i,row in enumerate(rows) for k,v in enumerate(row)]
 raw=Path(c['raw']); out=Path(c['output']); audit=Path(c['audit'])
 for p in (raw,out,audit): p.parent.mkdir(parents=True,exist_ok=True)
 if raw.exists() and raw.read_bytes()!=b: raise ValueError('existing original conflict')
 raw.write_bytes(b)
 out.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
 audit.write_text(json.dumps({'recorded_at_jst':datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(),'source':j['source'],'sha256':sha,'cells':len(records),'mismatches':0,'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'technical':'PASS','research_qa':'HOLD','network_requests':0},ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('config');run(p.parse_args().config)
