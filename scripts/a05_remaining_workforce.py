import csv, hashlib, io, json, pathlib, re, unicodedata, urllib.request
from datetime import datetime, timezone, timedelta
from decimal import Decimal
root=pathlib.Path('data')
meta=root/'metadata/a05'
raw=root/'raw/a05/workforce/nursing2022'
raw.mkdir(parents=True,exist_ok=True)
now=lambda: datetime.now(timezone(timedelta(hours=9))).isoformat()
norm=lambda s: re.sub(r'\\s+','',unicodedata.normalize('NFKC',s))
prefs='北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄'.split()
def region(s):
    s=norm(s)
    if s=='全国': return '00'
    for i,p in enumerate(prefs,1):
        if s in (p,p+'県',p+'府',p+'都',f'{i:02}'+p): return f'{i:02}'
    return None
def read(b):
    for enc in ('utf-8-sig','cp932'):
        try: return enc,list(csv.reader(io.StringIO(b.decode(enc))))
        except UnicodeError: pass
    raise ValueError('encoding')
results=[]
for id in ['000040125252','000040125255','000040125269','000040125273','000040125285']:
    a={'id':id,'acceptance':'hold'}
    try:
        url=f'https://www.e-stat.go.jp/stat-search/file-download?statInfId={id}&fileKind=1'
        a['url']=url
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as response: b=response.read()
        enc,rows=read(b)
        header=rows[:8]
        if not any('2022' in norm(c) or '令和4' in norm(c) for r in header for c in r): raise ValueError('year not confirmed')
        if not any('看護' in c or '保健師' in c for r in header for c in r): raise ValueError('title not confirmed')
        path=raw/(id+'.csv')
        path.write_bytes(b)
        found={}
        for i,r in enumerate(rows,1):
            if r and region(r[0]): found.setdefault(region(r[0]),[]).append((i,r))
        a.update(path=str(path),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),encoding=enc,headers=header,missing=[f'{i:02}' for i in range(48) if f'{i:02}' not in found],duplicates={k:len(v) for k,v in found.items() if len(v)!=1},national=found.get('00'),reconciliation=[])
        if not a['missing'] and not a['duplicates']:
            rr=[found[f'{i:02}'][0][1] for i in range(48)]
            for c in range(1,min(map(len,rr))):
                vals=[norm(r[c]).replace(',','') for r in rr]
                if all(re.fullmatch(r'[0-9]+(?:\\.[0-9]+)?',v) for v in vals):
                    n=Decimal(vals[0]); s=sum(map(Decimal,vals[1:]))
                    a['reconciliation'].append(dict(column=c+1,national=str(n),sum=str(s),difference=str(n-s),note='Arithmetic check only; rates and rounded FTE are not necessarily additive'))
    except Exception as e: a['error']=repr(e)
    results.append(a)
phys=[]
for item in json.loads((meta/'physician_workplace_batch.json').read_text())['results']:
    if not item.get('path'): continue
    b=pathlib.Path(item['path']).read_bytes()
    phys.append(dict(year=item['year'],path=item['path'],sha256=hashlib.sha256(b).hexdigest(),hash_match=hashlib.sha256(b).hexdigest()==item['sha256'],size_match=len(b)==item['bytes']))
(meta/'workforce_remaining_batch_audit.json').write_text(json.dumps(dict(recorded_jst=now(),nursing=results,physician=phys,acceptance='hold'),ensure_ascii=False,indent=2))
print(json.dumps(dict(nursing=[{k:v for k,v in a.items() if k not in ('headers','reconciliation','national')} for a in results],physician=phys),ensure_ascii=False))
