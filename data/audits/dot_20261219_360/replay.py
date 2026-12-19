import re,csv,json,datetime as d,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from subprocess import check_output
names='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県 全国'.split()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
panel={(r['week_start'],r['prefecture_code']):r for r in csv.DictReader(open('panel.csv'))}
reader=csv.DictReader(open('existing.csv')); fields=reader.fieldnames; old=list(reader)
existing={(r['week_start'],r['prefecture_code']):int(r['published_test_count']) for r in old}
sources=[]; out=[]; diff=[]; overlap=Counter(); gaps=set(); values=defaultdict(set)
for r in old: values[r['week_start'],r['prefecture_code']].add(int(r['published_test_count']))
for f in sorted(Path('.').glob('*.*.txt')):
 s,j,_=f.name.split('.'); lines=f.read_text().splitlines()
 cover=check_output(['pdftotext','-f','1','-l','1',s+'.pdf','-']).decode()
 m=re.search(r'令和[\s　]*[4４]年\s*(\d+)月\s*(\d+)\s*日',cover)
 assert m,(s,cover[:100])
 pub=str(d.date(2022,*map(int,m.groups())))
 assert '３月28日以降' in '\n'.join(lines)
 header=next(l for l in lines if l.strip().startswith('時点'))
 dates=[d.date(2022,int(m),int(z)) for m,z in re.findall(r'~(\d+)/(\d+)\(1W\)',header)]
 assert len(dates)==4 and dates[:2]==dates[2:] and all(x.weekday()==6 for x in dates)
 got={}
 for l in lines:
  a=l.split()
  if not a or a[0] not in names:continue
  assert a[0] not in got
  assert re.fullmatch(r'\d+\.\d+',a[-3]),(s,l)
  got[a[0]]=[int(x.replace(',','')) for x in a[-5:-3]]
 assert list(got)==names
 uri=f'https://www.mhlw.go.jp/content/10900000/{s}.pdf#page={j}'
 digest=sha(s+'.pdf'); national=[]
 for k,end in enumerate(dates[:2]):
  start=str(end-d.timedelta(days=6)); n=got['全国'][k]
  nd=n-sum(got[name][k] for name in names[:-1]); assert nd==0,(s,start,nd)
  national.append([start,n])
  for i,name in enumerate(names[:-1],1):
   key=(start,f'{i:02}'); n=got[name][k]; v=panel[key]; flag='PREVIOUSLY_UNFILLED'
   for col in ('adb_selected_pref_test_events','mhlw_pcr_test_events','adb_test_events','toyokeizai_cumulative_difference'):
    if not v[col]:continue
    flag='OVERLAP_'+col
    if col=='adb_selected_pref_test_events':
     eq=(int(v[col])==n); overlap[str(eq)]+=1
     if not eq: diff.append([*key,v[col],n,uri])
    break
   values[key].add(n)
   if flag=='PREVIOUSLY_UNFILLED' and key not in existing:gaps.add(key)
   out.append([*key,str(end),name,n,pub,'ST'[k],uri,digest,flag,'NOT_AUTHORIZED'])
 sources.append(dict(url=uri,sha256=digest,publication_date=pub,national_checks=national))
combined=[list(r.values()) for r in old]+out
assert len({(r[0],r[1],r[5],r[7]) for r in combined})==len(combined)
with open('candidate.csv','w',newline='',encoding='utf-8') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(fields);w.writerows(sorted(combined,key=lambda r:(r[0],r[1],r[5],r[7])))
print(json.dumps(dict(sources=sources,publication_rows=len(out),total_rows=len(combined),new_gap_recovered=len(gaps),new_gap_weeks=sorted({k[0] for k in gaps}),unique_coordinates=len(values),vintage_differences=[[*k,sorted(v)] for k,v in sorted(values.items()) if len(v)>1],selected_comparisons=overlap,selected_differences=diff,panel_sha256=sha('panel.csv'),candidate_sha256=sha('candidate.csv')),ensure_ascii=False))
