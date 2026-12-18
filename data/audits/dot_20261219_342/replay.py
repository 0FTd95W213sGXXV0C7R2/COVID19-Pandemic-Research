"""Replay: python replay.py official.pdf pinned.csv (Poppler required)."""
import csv, hashlib, json, subprocess, sys
from decimal import Decimal, ROUND_HALF_UP as HALF
from pathlib import Path
pdf, candidate = map(Path, sys.argv[1:])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(pdf) == "8551b0e5cea41aa3b27e0f453b1fd0791e43ebc33ff03fe8e073424018174ffb"
groups3 = 'small small_initial small_initial_extension all_four small_initial_reloan initial_only other total'.split()
groups78 = 'consultation consultation_plan housing housing_plan job_training job_training_plan temporary_living temporary_living_plan budget_consultation budget_plan learning learning_plan other other_plan'.split()
labels78 = '自立相談 自立相談プラン作成 住居確保 住居確保プラン作成 就労訓練 就労訓練プラン作成 一時生活 一時生活プラン作成 家計相談 家計相談プラン作成 学習支援 学習支援プラン作成 その他 その他プラン作成'.split()
def page(n):
    return subprocess.check_output(['pdftotext','-f',str(n),'-l',str(n),'-layout',str(pdf),'-'],text=True)
def lines(s):
    return [l.split() for l in s.splitlines() if l.strip()]
def number(s):
    return Decimal(s.replace(',','').rstrip('%'))
p18 = page(18).split('表 3 借受パターン別の借受人の人数と割合')[1].split('結果：')[0]
rows3 = [l for l in lines(p18) if len(l)>=3 and l[-2][0].isdigit()]
assert len(rows3)==8
p44 = page(44)
p7,p8 = p44.split('表 8 被支援状況')
source = {}
den3 = number(rows3[-1][-2])
round1 = lambda x: x.quantize(Decimal('.1'), rounding=HALF)
rounding3 = []
for g,l in zip(groups3,rows3):
    n,p = map(number,l[-2:])
    source['3',g,'borrowers']=(n,'persons','')
    source['3',g,'share']=(p,'percent',str(den3))
    rr=round1(n*100/den3)
    if rr!=p: rounding3.append(dict(group=g,count=int(n),published=str(p),recomputed=str(rr)))
assert sum(source['3',g,'borrowers'][0] for g in groups3[:-1]) == den3
for t,s in [('7',p7),('8',p8)]:
    rr=[l for l in lines(s) if l[0] in labels78]
    assert [l[0] for l in rr]==labels78
    for g,l in zip(groups78,rr):
        d,a,b,p,q=map(number,l[1:])
        assert a+b==d and round1(a*100/d)==p and round1(b*100/d)==q
        for k,v,u in zip(('supported','not_supported','supported_share','not_supported_share'),(a,b,p,q),('persons','persons','percent','percent')):
            source[t,g,k]=(v,u,str(d))
rows=list(csv.DictReader(candidate.open()))
seen=set(); errors=[]
for r in rows:
    t=r['table']
    if t not in ('3','7','8'): continue
    k=t,r['group'],r['indicator']
    assert k not in seen and k in source, k
    seen.add(k)
    v,u,d=source[k]
    assert r['unit']==u and r['denominator_or_sample_n']==d and r['analysis_permission']=='NOT_AUTHORIZED'
    assert r['source_url'].endswith('#page='+('18' if t=='3' else '44'))
    if Decimal(r['value'])!=v:
        errors.append(dict(table=t,group=k[1],indicator=k[2],candidate=r['value'],official=str(v)))
assert seen==source.keys()
print(json.dumps(dict(pdf_sha256=sha(pdf),csv_sha256=sha(candidate),checked=len(seen),matched=len(seen)-len(errors),mismatches=errors,source_table3_rounding_differences=rounding3,source_table7_8_count_identities=28,source_table7_8_rate_identities=56),indent=2))
