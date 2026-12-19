import csv,re,json,datetime as d,hashlib
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
names=dict(zip('北海道 埼玉 千葉 東京 神奈川 愛知 京都 大阪 兵庫 福岡 沖縄 全国'.split(),'01 11 12 13 14 23 26 27 28 40 47 JP'.split()))
files=dict(zip('000945974 000955783 000964382 000970017 000977553 000979769 001000566 001005814'.split(),[6,6,6,5,6,6,6,6]))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
src={}; sources={}
for s,page in files.items():
 q=f'{s}#page={page}'
 lines=Path(s+'.txt').read_text().splitlines()
 assert '検査体制の動向' in '\n'.join(lines)
 header=next(l for l in lines if len(re.findall(r'(\d+)/(\d+)～(\d+)/(\d+)',l))==6)
 periods=[]
 for a,b,c,e in re.findall(r'(\d+)/(\d+)～(\d+)/(\d+)',header)[3:]:
  start=d.date(2022,int(a),int(b)); end=d.date(2022,int(c),int(e))
  assert start.weekday()==0 and (end-start).days==6
  periods.append(str(start))
 got={}
 for l in lines:
  t=l.split()
  if not t or t[0] not in names:continue
  n=names[t[0]]
  vals=re.findall(r'([\d,]+)件\s*[↑↓→]?\s*([\d.]+)%',l)
  assert len(vals)==3 and n not in got,(s,t[0],l)
  got[n]=[(int(x.replace(',','')),Decimal(p)) for x,p in vals]
 assert got.keys()==set(names.values()),(s,got.keys())
 src[q]={(w,n):r[i] for n,r in got.items() for i,w in enumerate(periods) if n!='JP'}
 sources[q]=dict(url='https://www.mhlw.go.jp/content/10900000/'+s+'.pdf#page='+str(page),
   sha256=sha(s+'.pdf'),bytes=Path(s+'.pdf').stat().st_size,weeks=periods,
   national=[[n,str(p)] for n,p in got['JP']],
   definitions=[l.strip() for l in lines if any(w in l for w in ['抗原検査','３月21日','HER-SYS','陽性率','４月４日'])])
rows={(r['week_start'],r['prefecture_code']):r for r in csv.DictReader(open('panel.csv'))}
assert len(rows)==5922
chosen={k:r for k,r in rows.items() if r['adb_selected_pref_test_events'] and r['adb_selected_pref_source']!='000992296#page=6'}
bad=[]; over=0; ncompare=0; selectors=[]
for k,r in chosen.items():
 v=(int(r['adb_selected_pref_test_events']),Decimal(r['adb_selected_pref_published_ratio_pct']))
 over+=v[1]>100
 for q in r['adb_selected_pref_source'].split(';'):
  s=src[q].get(k); ncompare+=1
  if s!=v:bad.append(dict(key=k,source=q,expected=s,found=v))
 selectors.append([*k,r['adb_selected_pref_source']])
extra=defaultdict(dict)
for q,m in src.items():
 for k,v in m.items():
  r=rows.get(k,{})
  if r and not any(r.get(f) for f in ['toyokeizai_cumulative_difference','mhlw_pcr_test_events','adb_test_events','adb_selected_pref_test_events']):
   extra[k][q]=[v[0],str(v[1])]
print(json.dumps(dict(N=len(chosen),k=len(chosen),matched=len(chosen)-len({tuple(b['key']) for b in bad}),different=len({tuple(b['key']) for b in bad}),indeterminate=0,source_row_comparisons=ncompare,greater_than_100=over,panel_sha256=sha('panel.csv'),sources=sources,selected_scope=selectors,mismatches=bad,unfilled_found=[[*k,v] for k,v in sorted(extra.items())]),ensure_ascii=False,default=str))
