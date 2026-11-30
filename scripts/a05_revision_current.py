import pathlib,csv,io,json,hashlib,urllib.request,concurrent.futures,zipfile
from datetime import datetime,timezone,timedelta
base=pathlib.Path('data/metadata/a05')
items={}
for name,idcol in [('physician_workplace_integrated_candidate.csv','stat_inf_id'),('nursing_integrated_candidate.csv','source_id')]:
    with (base/name).open() as f:
        for r in csv.DictReader(f):
            if r[idcol]!='0004026841': items[r[idcol]]=r['source_path']
def fetch(id,kind):
    url=f'https://www.e-stat.go.jp/stat-search/file-download?statInfId={id}&fileKind={kind}'
    with urllib.request.urlopen(url,timeout=30) as f: return f.read()
def compare(pair):
    id,path=pair
    try:
        old=pathlib.Path(path).read_bytes(); new=fetch(id,1)
        a=list(csv.reader(io.StringIO(old.decode('cp932')))); b=list(csv.reader(io.StringIO(new.decode('cp932'))))
        if len(b)<40: raise ValueError('unexpected response')
        return dict(id=id,path=path,old_sha=hashlib.sha256(old).hexdigest(),new_sha=hashlib.sha256(new).hexdigest(),byte_equal=old==new,cell_equal=a==b,old_rows=len(a),new_rows=len(b))
    except Exception as e: return dict(id=id,error=repr(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(compare,items.items()))
notice={}
try:
    data=fetch('000040510343',0)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert 'xl/workbook.xml' in z.namelist()
    target=pathlib.Path('data/raw/a05/workforce/revision/000040510343.xlsx');target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    notice=dict(path=str(target),sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
except Exception as e: notice={'error':repr(e)}
out=dict(recorded_jst=datetime.now(timezone(timedelta(hours=9))).isoformat(),results=results,notice=notice,api2020='not checked against live API',acceptance='hold')
(base/'workforce_current_revision_audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False))
