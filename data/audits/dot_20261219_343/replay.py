"""Verify CSV against MHLW-published PDF, plus Figure 12 visual transcription."""
import csv, hashlib, json, re, subprocess, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
pdf,csv_path=map(Path,sys.argv[1:])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(pdf)=='8551b0e5cea41aa3b27e0f453b1fd0791e43ebc33ff03fe8e073424018174ffb'
def page(n):
    return subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),str(pdf),'-'],text=True)
def tokens(s):
    return re.findall(r'-?[0-9][0-9,]*(?:\.[0-9]+)?',s)
def de(s):
    return Decimal(s.replace(',',''))
D={}
def add(t,g,i,v,u,n='',p=None):
    k=str(t),g,i,str(n)
    assert k not in D
    D[k]=(de(v),u,p)
statuses='applied borrowed grace_ended deferred_no_exemption exempted repayment_started normal_or_complete zero_repayment'.split()
lines=page(19).split('借受人数（人）')[1].split('2.4.')[0].splitlines()[1:]
values=[tokens(l) for l in lines if l.strip()]
counts=[int(de(l[0])) for l in values]
grid=[[0],[0,1],[1,2],[2],[2],[2,5],[2,5],[5]]
assert len(values)==8 and sum(counts[3:6])==counts[2]
for g,l,cols,n in zip(statuses,values,grid,counts):
    add(4,g,'count',str(n),'persons',p=19)
    assert len(l)==len(cols)+1
    for v,i in zip(l[1:],cols):
        d=counts[i]
        assert (Decimal(100)*n/d).quantize(Decimal('.1'),rounding=ROUND_HALF_UP)==de(v)
        add(4,g,'share',v,'percent',d,p=19)
for g,v in zip('needs_support potentially_independent no_support_needed ineligible'.split(),['61.6','31.9','6.5','0.0']):
    add(6,g,'share',v,'percent',p=35)
# Figure 12 values above are visually transcribed from the pinned PDF.
assert '0.004%' in page(36) and '24 人' in page(36)
labels=['deferred','exempted','zero_repayment']
sample=0
idx=0
for l in page(66).split('表 12')[1].split('回帰分析')[0].splitlines():
    if 'サンプル' in l:
        sample+=1; idx=0
        n=int(de(tokens(l)[0]))
    elif l.strip().startswith(('猶予','免除','未応答')):
        v=tokens(l); assert len(v)==3 and sample in (1,2,3)
        for i,x,u in zip(('support','no_support','difference'),v,('percent','percent','percentage_points')):
            add(12,f'sample{sample}_{labels[idx]}',i,x,u,n,p=66)
        idx+=1
assert sample==3
p67=page(67).split('相談支援あり')[1].split('（）内の値は標準誤差')[0]
ls=[l.strip() for l in p67.splitlines() if l.strip()]
coef,se,n=tokens(ls[0]),tokens(ls[1]),tokens(ls[-1])
assert ls[-1].startswith('N ') and len(coef)==len(se)==len(n)==9
assert ls[0].count('***')==9
for idx,(x,s,d) in enumerate(zip(coef,se,n)):
    g=f'sample{idx//3+1}_{labels[idx%3]}'
    add(13,g,'coefficient',x,'probability',d,p=67)
    add(13,g,'standard_error',s,'probability',d,p=67)
errors=[]; locations=[]; seen=set()
for r in csv.DictReader(csv_path.open()):
    if r['table'] not in ('4','6','12','13'):continue
    k=tuple(r[f] for f in ('table','group','indicator','denominator_or_sample_n'))
    assert k in D and k not in seen
    seen.add(k)
    v,u,p=D[k]
    assert r['unit']==u and r['analysis_permission']=='NOT_AUTHORIZED'
    if de(r['value'])!=v:errors.append(dict(key=k,candidate=r['value'],published=str(v)))
    if not r['source_url'].endswith(f'#page={p}'):locations.append(dict(key=k,expected_pdf_page=p,candidate_url=r['source_url']))
assert seen==D.keys()
print(json.dumps(dict(pdf_sha256=sha(pdf),csv_sha256=sha(csv_path),checked=len(seen),matched=len(seen)-len(errors),mismatches=errors,source_locators_mismatched=locations,table4_published_share_checks=12,figure12_visual_counts=[34822,18029,3670,24],figure12_total=56545,figure12_ineligible_recomputed_percent=str(Decimal(2400)/56545)),indent=2))
