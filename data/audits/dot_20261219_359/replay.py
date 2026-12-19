import re,csv,json,datetime as d,hashlib
from pathlib import Path
names="北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県 全国".split()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
panel={(r['week_start'],r['prefecture_code']):r for r in csv.DictReader(open('panel.csv'))}
sources=[]; out=[]; diffs=[]; overlaps=0; gaps=0
for s,p,pub in [('000967338',55,'2022-07-21'),('000977535',56,'2022-08-18'),('000983440',58,'2022-08-31')]:
 lines=Path(s+'.txt').read_text().splitlines()
 assert '検査体制の構築' in lines[0] and '３月28日以降' in '\n'.join(lines)
 header=next(l for l in lines if l.strip().startswith('時点'))
 dates=[d.date(2022,int(m),int(z)) for m,z in re.findall(r'~(\d+)/(\d+)\(1W\)',header)]
 assert len(dates)==4 and dates[:2]==dates[2:] and all(x.weekday()==6 for x in dates)
 got={}
 for l in lines:
  a=l.split()
  if not a or a[0] not in names:continue
  assert a[0] not in got,(s,a[0]); v=a[-5:]
  assert re.fullmatch(r'\d+\.\d+',v[2])
  got[a[0]]=[int(x.replace(',','')) for x in v[:2]]
 assert list(got)==names
 uri=f'https://www.mhlw.go.jp/content/10900000/{s}.pdf#page={p}'; digest=sha(s+'.pdf')
 national=[]
 for j,end in enumerate(dates[:2]):
  start=str(end-d.timedelta(days=6)); n=got['全国'][j]; assert n==sum(got[name][j] for name in names[:-1]),(s,start,n)
  national.append([start,n])
  for i,name in enumerate(names[:-1],1):
   key=(start,f'{i:02}'); n=got[name][j]; v=panel[key]; flag='PREVIOUSLY_UNFILLED'
   for f in ('adb_selected_pref_test_events','mhlw_pcr_test_events','adb_test_events','toyokeizai_cumulative_difference'):
    if not v[f]: continue
    flag='OVERLAP_'+f
    if f.startswith('adb_selected'):
     overlaps+=1
     if int(v[f])!=n: diffs.append([*key,v[f],n])
    break
   gaps+=flag=='PREVIOUSLY_UNFILLED'
   out.append([*key,str(end),name,n,pub,'ST'[j],uri,digest,flag,'NOT_AUTHORIZED'])
 sources.append(dict(url=uri,sha256=digest,bytes=Path(s+'.pdf').stat().st_size,publication_date=pub,national_checks=national))
assert len({tuple(r[:2]) for r in out})==len(out)==282
with open('candidate.csv','w',newline='',encoding='utf-8') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('week_start prefecture_code week_end prefecture_name published_test_count publication_date source_column source_url source_sha256 previous_panel_coverage analysis_permission'.split())
 w.writerows(sorted(out))
print(json.dumps(dict(sources=sources,rows=len(out),new_coordinates=gaps,same_family_overlaps=overlaps,overlap_diffs=diffs,panel_sha256=sha('panel.csv'),candidate_sha256=sha('candidate.csv')),ensure_ascii=False))
