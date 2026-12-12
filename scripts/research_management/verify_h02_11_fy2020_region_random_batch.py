import csv, json, pathlib, sys, hashlib, re, unicodedata as U
from collections import Counter
# Usage: python SCRIPT plan.json candidate.jsonl source_dir result.json area_code ...
plan_file, cand_file, directory, out = map(pathlib.Path,sys.argv[1:5])
areas=sys.argv[5:]
plan=json.loads(plan_file.read_text())
def blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
binary=cand_file.read_bytes()
assert blob(binary)==plan['candidate_blob']
rows=[json.loads(s) for s in binary.decode().splitlines()]
key=lambda r:(r['codes']['@area'],r['codes']['@cat03'])
lookup={key(r):r for r in rows}
assert len(lookup)==len(rows)==213 and len(areas)==len(set(areas)) and set(areas)<=set(plan['order'])
ids={tuple(i) for i in plan['ids']}
assert len(ids)==plan['sample']
simple=lambda s:re.sub(r'\s+','',U.normalize('NFKC',s))
sexes={'総数Totalofmaleandfemale':'100','男Male':'110','女Female':'120'}
sources=[]; evidence=[]
for area in areas:
    f, name, table=plan['source_map'][area]
    raw=(directory/(f+'.csv')).read_bytes()
    rs=list(csv.reader(raw.decode('cp932').splitlines()))
    caption=rs[1][0]
    source=dict(area_code=area,id=f,label=name,caption=caption,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),url='https://www.e-stat.go.jp/stat-search/files?stat_infid='+f)
    sources.append(source)
    if (rs[0][0]!='令和２年度 FY2020'
        or '15歳以上の死亡数' not in caption
        or '死因（選択死因分類）' not in caption
        or not re.search(r'【'+f'{table:02}'+re.escape(simple(name))+r'】$',simple(caption))):
        for j in sorted(ids):
            if j[0]==area: evidence.append(dict(key=j,id=f,status='INDETERMINATE_SOURCE_HEADER'))
        continue
    header=next(r for r in rs[:12] if len(r)==17 and 'Occupation' in r[0])
    assert simple(header[2])=='総数Total'
    index=rs.index(['Se34 自殺'])
    for off in (1,17,33):
        pos=index+off
        row=rs[pos]
        assert len(row)==17 and simple(row[1])=='総数Total'
        j=(area,sexes[simple(row[0])])
        if j not in ids:continue
        c=lookup[j]
        assert (c['table'],c['period'],c['indicator'],c['category'],c['age'],c['cause'],c['unit'])==('0004012624','2020年度','死亡数','総数','総数','Se34_自殺','人')
        assert tuple(c['codes'][i] for i in ('@time','@cat04','@cat01','@cat02','@tab'))==('2020100000','450','100','102','20200')
        v,b=c['raw'],row[2]
        if v.isdecimal() and b.isdecimal():
            status='MATCH_NUMERIC' if int(v)==int(b) and int(b)==c['value'] else 'MISMATCH'
        elif v==b and b in ('-','…','・'):
            status='MATCH_LEXICAL_MARKER'
        else:
            status='MISMATCH'
        evidence.append(dict(key=j,area=c['area'],sex=c['sex'],id=f,row=pos+1,column=3,raw=v,reference=b,status=status))
assert {tuple(x['key']) for x in evidence}=={j for j in ids if j[0] in areas}
counts=dict(Counter(x['status'] for x in evidence))
result=dict(audit=plan['id'],areas=areas,counts=counts,sources=sources,evidence=evidence)
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(counts)
