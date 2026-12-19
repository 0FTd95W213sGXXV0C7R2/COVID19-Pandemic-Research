# Run beside adb.csv, panel.csv and the five pinned pages extracted with pdftotext -layout.
import csv,re,json,datetime,collections
names="北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 高知県 愛媛県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()
names[37],names[38]=names[38],names[37]
src=collections.defaultdict(dict); nat=0
for s,y in [('000803139',2020),('000928851',2021),('000945975',2020),('000970018',2020),('000983440',2020)]:
 lines=open(s+'.txt').read().splitlines()
 header=next(l for l in lines if re.search(r'\d+月\d+日～',l))
 dates=[]; prev=0
 for m,d,em,ed in (tuple(map(int,x)) for x in re.findall(r'(\d+)月(\d+)日～(\d+)月(\d+)日',header)):
  if m<prev:y+=1
  day=datetime.date(y,m,d);assert day.weekday()==0 and (day+datetime.timedelta(6)).month==em and (day+datetime.timedelta(6)).day==ed
  dates.append(day.isoformat());prev=m
 rows={}
 for line in lines:
  x=line.split()
  if not x or x[0] not in names+['日本']:continue
  name,*v=x;assert name not in rows and len(v)==2*len(dates),(s,len(dates),name,len(v))
  rows[name]=list(zip((int(z.replace(',','')) for z in v[::2]),[x.removesuffix('%') for x in v[1::2]]))
 assert len(rows)==48
 for i,w in enumerate(dates):
  assert sum(rows[n][i][0] for n in names)==rows['日本'][i][0];nat+=1
  for j,name in enumerate(names,1):src[w,f'{j:02}'][s]=(name,*rows[name][i])
got={};d=[]
for x in csv.DictReader(open('adb.csv')):
 k=x['week_start'],x['prefecture_code'];s=src.get(k,{});v=(x['prefecture_name'],int(x['test_events']),x['published_case_test_ratio_pct'])
 if any(z!=v for z in s.values()) or set(s)!=set(x['source_pdf_ids'].split(';')):d.append([k,s,v,x['source_pdf_ids']])
 assert k not in got;got[k]=x
assert set(src)==set(got)
jd=[];p=0;n=0
for x in csv.DictReader(open('panel.csv')):
 k=x['week_start'],x['prefecture_code'];g=got.get(k,{}); p+=1;n+=bool(g)
 for nc,oc in [('adb_test_events','test_events'),('adb_published_case_test_ratio_pct','published_case_test_ratio_pct'),('adb_source_pdf_ids','source_pdf_ids')]:
  if x[nc]!=g.get(oc,''):jd.append([k,nc,x[nc],g.get(oc)])
print(json.dumps(dict(unique=len(src),examples=d[:5],diff=len(d),national=nat,source_rows=nat*47,panel=p,present=n,join_diff=len(jd),join_examples=jd[:5],range=[min(got)[0],max(got)[0]]),ensure_ascii=False))
