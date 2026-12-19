# Run beside adb.csv, panel.csv and pdftotext -layout output for the four pinned PDF pages.
import csv,re,json,datetime,collections
names="北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()
src=collections.defaultdict(dict); nat=0
for s,y in [('000964383',2021),('000977535',2021),('000937640',2022)]:
 lines=open(s+'.txt').read().splitlines()
 header=next(l for l in lines if re.search(r'\d+月\d+日～',l))
 ds=[];prev=0
 for m,d in (map(int,x) for x in re.findall(r'(\d+)月(\d+)日～',header)):
  y+=m<prev;prev=m;day=datetime.date(y,m,d);assert day.weekday()==0;ds.append(day.isoformat())
 rows={}
 for l in lines:
  a=l.split()
  if a and a[0] in names+['日本']:
   assert a[0] not in rows and len(a)==1+2*len(ds)
   rows[a[0]]=[(int(x.replace(',','')),float(y.removesuffix('%'))) for x,y in zip(a[1::2],a[2::2])]
 assert len(rows)==48
 for j,w in enumerate(ds):
  assert sum(rows[n][j][0] for n in names)==rows['日本'][j][0];nat+=1
  for i,n in enumerate(names,1):src[w,f'{i:02}'][s]=(n,*rows[n][j])
got={}; bad=[]; vconf=[]
for x in csv.DictReader(open('adb.csv')):
 k=x['week_start'],x['prefecture_code'];assert k not in got;got[k]=x
 if k not in src:continue
 ss=src[k];v=x['prefecture_name'],int(x['test_events']),float(x['published_case_test_ratio_pct'])
 if len(set(ss.values()))>1:vconf.append([k,ss])
 if any(ss.get(s)!=v for s in x['source_pdf_ids'].split(';')):bad.append([k,ss,v,x['source_pdf_ids']])
sel={}; namecodes=dict(zip("北海道 埼玉 千葉 東京 神奈川 愛知 京都 大阪 兵庫 福岡 沖縄".split(),"01 11 12 13 14 23 26 27 28 40 47".split()))
for l in open('000992296.txt'):
 a=l.split()
 if not a or a[0] not in namecodes:continue
 vals=re.findall(r'([\d,]+)件\s*[↓↑→]?\s*([\d.]+)%',l);assert len(vals)==3
 for w,(n,p) in zip(['2022-08-22','2022-08-29','2022-09-05'],vals):sel[w,namecodes[a[0]]]=int(n.replace(',','')),float(p),'000992296#page=6'
assert len(sel)==33
pbad=[];sb=[]; pn=0;pop=0; chosen=set();pcr=[]
for x in csv.DictReader(open('panel.csv')):
 k=x['week_start'],x['prefecture_code'];g=got.get(k,{}); pn+=1;pop+=bool(g)
 for a,b in [('adb_test_events','test_events'),('adb_published_case_test_ratio_pct','published_case_test_ratio_pct'),('adb_source_pdf_ids','source_pdf_ids')]:
  if x[a]!=g.get(b,''):pbad.append([k,a,x[a],g.get(b)])
 n=x['adb_selected_pref_test_events'];vals=(int(n),float(x['adb_selected_pref_published_ratio_pct']),x['adb_selected_pref_source']) if n else None
 if vals!=sel.get(k):sb.append([k,vals,sel.get(k)])
 if vals:chosen.add(k)
 if k[0]=='2021-12-27':pcr.append(x['mhlw_pcr_test_events']==x['adb_test_events'])
print(json.dumps(dict(official_unique=len(src),matched_saved=len(src.keys() & got.keys())-len(bad),source_errors=bad[:5],nerrors=len(bad),official_conflicts=len(vconf),national=nat,panel=pn,pop=pop,pbad=len(pbad),pbad_examples=pbad[:3],selected=len(chosen),selected_diff=sb[:5],selected_over100=sum(x[1]>100 for x in sel.values()),pcr_reprint_matching=sum(pcr))))
