# Usage: python replay.py adb_extension.csv; run alongside pdftotext -layout output for the pinned three pages.
import csv,re,json,datetime,collections,sys
names="北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()
src={}; nat={}; ng={}; ext={}
for s in ['000892283','000928851','000940726']:
 lines=open(s+'.txt').read().splitlines()
 header=next(l for l in lines if re.search(r'\d+月\d+日～',l))
 dates=[]
 for m,d,em,ed in re.findall(r'(\d+)月(\d+)日～(\d+)月(\d+)日',header):
  day=datetime.date(2021,int(m),int(d)); assert day.weekday()==0 and day+datetime.timedelta(6)==datetime.date(2021,int(em),int(ed));dates.append(day.isoformat())
 assert dates==sorted(set(dates))
 rows={}
 for line in lines:
  x=line.split()
  if not x or x[0] not in names+['日本']:continue
  name,*v=x; assert name not in rows and len(v)==2*len(dates)
  assert all(re.fullmatch(r'\d+',x) for x in v[::2]) and all(re.fullmatch(r'\d+\.\d%',x) for x in v[1::2])
  rows[name]=list(zip(map(int,v[::2]),[x[:-1] for x in v[1::2]]))
 assert set(rows)==set(names+['日本'])
 for i,w in enumerate(dates):
  nat[s,w]=rows['日本'][i]
  for j,name in enumerate(names,1): src[s,w,f'{j:02}']=(name,*rows[name][i])
  if sum(rows[n][i][0] for n in names)!=rows['日本'][i][0]:ng[s,w]=sum(rows[n][i][0] for n in names)-rows['日本'][i][0]
for x in csv.DictReader(open(sys.argv[1],newline='')):
 s,w,p=(x[n] for n in ['source_pdf_id','week_start','prefecture_code'])
 key=s,w,p; assert key not in ext
 ext[key]=(x['prefecture_name'],int(x['test_events']),x['published_case_test_ratio_pct'])
ks=set(src)&set(ext)
diff=[(k,src[k],ext[k]) for k in sorted(ks) if src[k]!=ext[k]]
unique=collections.defaultdict(set)
for (s,w,p),v in src.items():unique[w,p].add(v)
out={'keys':len(ks),'source_rows':len(src),'file_rows':len(ext),'source_only':len(set(src)-set(ext)),'file_only':len(set(ext)-set(src)),'diff':diff[:15],'diff_count':len(diff),'unique':len(unique),'dup_conflict':sum(len(x)>1 for x in unique.values()),'national_checks':len(nat),'national_diffs':[(s,w,v) for (s,w),v in ng.items()],'max_ratio':max(float(v[2]) for v in src.values()),'zero_display':sum(v[2]=='0.0' for v in src.values()),'weeks':len({w for _,w,_ in src}),'range':[min(w for _,w,_ in src),max(w for _,w,_ in src)]}
print(json.dumps(out,ensure_ascii=False))
