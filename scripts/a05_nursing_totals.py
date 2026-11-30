import csv, json, pathlib, hashlib, urllib.request, io, re, unicodedata
from datetime import datetime, timezone, timedelta
from decimal import Decimal
base=pathlib.Path('data/metadata/a05')
raw=pathlib.Path('data/raw/a05/workforce/nursing_totals')
raw.mkdir(parents=True,exist_ok=True)
names='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
regions={n:f'{i:02}' for i,n in enumerate(['全国']+names)}
norm=lambda s: re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
jobs=['保健師','助産師','看護師','准看護師']
out=[]; audits=[]
for year,id in [(2018,'000031860656'),(2022,'000040125252'),(2024,'000040298297')]:
    a={'year':year,'id':id}
    try:
        path=pathlib.Path('data/raw/a05/workforce/nursing2022/000040125252.csv') if year==2022 else raw/(id+'.csv')
        if path.exists(): b=path.read_bytes()
        else:
            with urllib.request.urlopen('https://www.e-stat.go.jp/stat-search/file-download?statInfId='+id+'&fileKind=1',timeout=35) as f: b=f.read()
        rows=list(csv.reader(io.StringIO(b.decode('cp932'))))
        path.write_bytes(b)
        a.update(path=str(path),sha256=hashlib.sha256(b).hexdigest(),headers=rows[:7],sample=rows[7:10])
        header=norm(''.join(c for r in rows[:6] for c in r))
        assert '就業保健師' in header and '准看護師' in header and '人口10万対' in header
        assert str(year) in header or (year==2018 and '平成30' in header), 'year header'
        assert any([norm(c).replace('数','') for c in r[1:9]]==jobs+jobs for r in rows[:7]), 'profession header'
        seen=set(); local=[]
        for i,r in enumerate(rows,1):
            if not r: continue
            name=re.sub(r'^\d{2}', '', norm(r[0]))
            if name not in regions:
                matches=[n for n in regions if n[:-1]==name and n[-1] in '県府都']
                if len(matches)==1: name=matches[0]
            if name not in regions: continue
            code=regions[name]; assert code not in seen; seen.add(code)
            assert len(r)>=9
            for c in range(1,9):
                v=norm(r[c]); assert re.fullmatch(r'\d+(?:\.\d+)?',v)
                local.append([year,code,jobs[(c-1)%4], 'count' if c<=4 else 'rate',v,'人' if c<=4 else '人/10万人',id,str(path),str(i),str(c+1),'hold'])
        assert len(seen)==48
        for job in jobs:
            rr=[r for r in local if r[2]==job and r[3]=='count']
            assert sum(Decimal(r[4]) for r in rr if r[1]!='00')==next(Decimal(r[4]) for r in rr if r[1]=='00')
        path.write_bytes(b); out.extend(local)
        a.update(rows=len(local),sha256=hashlib.sha256(b).hexdigest(),path=str(path))
    except Exception as e:
        import traceback
        a['error']=traceback.format_exc()
    audits.append(a)
try:
    local=[]
    with (base/'nursing_2020_candidate.csv').open() as f:
        for r in csv.DictReader(f):
            cell=json.loads(r['raw_cell']); code=cell['@area'][:2]
            assert r['year']=='2020' and cell['@time']=='2020000000' and r['source_id']=='0004026841'
            job=next(j for j in reversed(jobs) if r['indicator'].startswith(j))
            kind='rate' if '率' in r['indicator'] else 'count'
            assert Decimal(r['value'])==Decimal(cell['$'])
            local.append([2020,code,job,kind,r['value'],'人' if kind=='count' else '人/10万人',r['source_id'],'data/metadata/a05/nursing_2020_candidate.csv',r['raw_cell'],'','hold'])
    assert len(local)==384 and len({tuple(r[1:4]) for r in local})==384
    assert {r[1] for r in local}==set(regions.values())
    for job in jobs:
        rr=[r for r in local if r[2]==job and r[3]=='count']
        assert sum(Decimal(r[4]) for r in rr if r[1]!='00')==next(Decimal(r[4]) for r in rr if r[1]=='00')
    out.extend(local); audits.append({'year':2020,'rows':len(local),'source':'existing API candidate'})
except Exception as e: audits.append({'year':2020,'error':repr(e)})
with (base/'nursing_integrated_candidate.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['year','region_code','profession','measure','value','unit','source_id','source_path','source_row_or_cell','source_column','acceptance']); w.writerows(sorted(out))
(base/'nursing_integration_audit.json').write_text(json.dumps({'recorded_jst':datetime.now(timezone(timedelta(hours=9))).isoformat(),'rows':len(out),'years':audits,'acceptance':'hold'},ensure_ascii=False,indent=2))
print(json.dumps(audits,ensure_ascii=False))
