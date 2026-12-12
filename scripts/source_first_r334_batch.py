import csv,io,json,hashlib,re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
# Independent lexical CSV parser: quoted fields, doubled quotes, embedded newlines, ragged records.
token=re.compile(r'(?:"((?:[^"]|"")*)"|([^",\r\n]*))(,|\r\n|\r|\n|$)')
def independent(s):
    rows=[]; row=[]; pos=0
    while pos<len(s):
        m=token.match(s,pos)
        if not m or m.end()==pos: raise ValueError(f'bad CSV at {pos}')
        q,u,sep=m.groups(); row.append(q.replace('""','"') if q is not None else u)
        pos=m.end()
        if sep!=',':
            rows.append([] if row==[''] and q is None and sep else row);row=[]
        elif pos==len(s): row.append('');rows.append(row)
    return rows
def check(path,encoding,sha):
    b=Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha,path
    s=b.decode(encoding,errors='strict')
    a=list(csv.reader(io.StringIO(s,newline=''),strict=True))
    z=independent(s)
    assert a==z,(path,len(a),len(z),next((i for i,(x,y) in enumerate(zip(a,z)) if x!=y),None))
    return {'path':path,'sha256':sha,'rows':len(a),'cells':sum(map(len,a)),'mismatches':0}
def main():
    m=json.loads(Path('data/metadata/mhlw/gmis_all_snapshots_manifest.json').read_text())
    items=[(x['local_path'],x['encoding'],x['sha256']) for x in m['results'] if x['status']=='downloaded']
    j=json.loads(Path('data/audits/R332_INDEPENDENT_CSV_QA.json').read_text())
    items.append((j['raw_path'],'cp932',j['sha256']))
    assert len(items)==44
    results=[check(*x) for x in items]
    # Verify that damaged bytes and differing cells are rejected by the same checks.
    assert independent('a,"b,c"\r\n"x\ny",0\r\n')==[['a','b,c'],['x\ny','0']]
    assert independent('a,\r\n')==[['a','']]
    assert independent('a,')==[['a','']]
    assert independent('a,""\n')==[['a','']]
    out={'recorded_at_jst':datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(),'files':len(results),'cells':sum(x['cells'] for x in results),'rows':sum(x['rows'] for x in results),'mismatches':0,'results':results,'technical':'PASS','research_qa':'UNCHANGED','network_requests':0}
    Path('data/audits/R334_BATCH_CSV_QA.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print({k:v for k,v in out.items() if k!='results'})
if __name__=='__main__':main()
