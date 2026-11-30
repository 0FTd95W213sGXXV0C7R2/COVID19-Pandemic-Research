import csv, io, json, hashlib, pathlib, urllib.request, unicodedata, re
from decimal import Decimal
from datetime import datetime, timezone, timedelta
base=pathlib.Path('data/metadata/a05')
raw=pathlib.Path('data/raw/a05/workforce/official_sources')
raw.mkdir(parents=True,exist_ok=True)
audit={'recorded_jst':datetime.now(timezone(timedelta(hours=9))).isoformat(),'acceptance':'hold'}
def acquire(url,name):
    p=raw/name
    if not p.exists():
        with urllib.request.urlopen(url,timeout=45) as f: b=f.read()
    else: b=p.read_bytes()
    return p,b
norm=lambda s:re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
try:
    p,b=acquire('https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032156320&fileKind=1','000032156320.csv')
    rows=list(csv.reader(io.StringIO(b.decode('cp932'))))
    header=norm(''.join(c for r in rows[:8] for c in r))
    assert '就業保健師' in header and '人口10万対' in header and ('令和2' in header or '2020' in header)
    jobs=['保健師','助産師','看護師','准看護師']
    assert any([norm(c).replace('数','') for c in r[1:9]]==jobs+jobs for r in rows[:8])
    names='全国 北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
    expected={(r['region_code'],r['profession'],r['measure']):Decimal(r['value']) for r in csv.DictReader((base/'nursing_integrated_candidate.csv').open()) if r['year']=='2020'}
    checks=[]; seen=set()
    for i,r in enumerate(rows,1):
        if len(r)<9: continue
        name=re.sub(r'^\d{2}','',norm(r[0]))
        if name not in names:
            matches=[n for n in names if n[-1] in '県府都' and n[:-1]==name]
            if len(matches)!=1: continue
            name=matches[0]
        code=f'{names.index(name):02}'
        assert code not in seen
        seen.add(code)
        for c in range(1,9):
            key=(code,jobs[(c-1)%4],'count' if c<=4 else 'rate')
            value=Decimal(norm(r[c]).replace(',',''))
            checks.append({'key':key,'row':i,'column':c+1,'csv':str(value),'candidate':str(expected[key]),'equal':value==expected[key]})
    assert len(seen)==48 and len(checks)==len(expected)==384
    p.write_bytes(b)
    audit['csv']={'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'matched':sum(x['equal'] for x in checks),'checks':checks}
except Exception as e:
    audit['csv']={'error':repr(e)}
try:
    p,b=acquire('https://www.stat.go.jp/data/jinsui/2018np/pdf/tables.pdf','population2018_tables.pdf')
    assert b.startswith(b'%PDF-') and b'%%EOF' in b[-2048:]
    p.write_bytes(b)
    audit['pdf']={'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
except Exception as e:
    audit['pdf']={'error':repr(e)}
(base/'official_source_batch_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk!='checks'} if isinstance(v,dict) else v for k,v in audit.items()},ensure_ascii=False))
