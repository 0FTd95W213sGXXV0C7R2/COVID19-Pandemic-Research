import csv,hashlib,datetime as d,json,re,unicodedata
from pathlib import Path
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sources=[]; nums={}
names='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
for s,m,page,pub in [('000990873','09','28084','2022-09-16'),('001001516','10','28625','2022-10-14')]:
 p=s+'.'+m+'.pdf'; text=unicodedata.normalize('NFKC',Path(p.replace('.pdf','.txt')).read_text())
 assert 'PCR検査' in text and '総実施件数(都道府県別)' in text
 a,b,c,e=map(int,re.search(r'期間:令和4年(\d+)月(\d+)日~令和4年(\d+)月(\d+)日',text).groups())
 start=d.date(2022,a,b); end=d.date(2022,c,e); assert start.weekday()==0 and (end-start).days==6
 l=re.search(r'暫定値\(令和4年(\d+)月(\d+)日までに回答',text)
 cutoff=d.date(2022,*map(int,l.groups()))
 assert cutoff<d.date.fromisoformat(pub)
 url=f'https://h-crisis.niph.go.jp/wp-content/uploads/2022/{m}/{s}.pdf'
 rows={int(i):(name,int(n.replace(',',''))) for i,name,n in re.findall(r'(?m)(?<!\S)([1-9]|[1-4]\d)\s+([^\s\d]+[都道府県])\s+([\d,]+)(?=\s|$)',text)}
 assert sorted(rows)==list(range(1,48)) and [rows[i][0] for i in range(1,48)]==names
 total=int(re.search(r'合計\s+([\d,]+)',text)[1].replace(',',''));assert sum(n for _,n in rows.values())==total
 for code,(name,n) in rows.items(): nums[str(start),f'{code:02}']=(str(n),url)
 sources.append(dict(url=url,sha256=sha(p),bytes=Path(p).stat().st_size,official_index='https://www.mhlw.go.jp/stf/newpage_'+page+'.html',original_url='https://www.mhlw.go.jp/content/10906000/'+s+'.pdf',national=total,week_start=str(start),week_end=str(end),response_cutoff=str(cutoff),published_date=pub))
raw=Path('panel.csv').read_bytes(); lines=[]; n=0; new=0
for l in raw.splitlines(keepends=True):
 c=l.rstrip(b'\r\n'); nl=l[len(c):]; fields=c.decode().split(',');key=tuple(fields[:2])
 if key in nums:
  assert len(fields)==13 and not fields[4] and not fields[5] and fields[6]=='NOT_AUTHORIZED'
  new+=not any(fields[i] for i in [2,7,10])
  fields[4],fields[5]=nums[key];l=','.join(fields).encode()+nl;n+=1
 lines.append(l)
assert n==94 and new==72
Path('candidate.csv').write_bytes(b''.join(lines))
print(json.dumps(dict(sources=sources,rows=n,added_coordinates_without_prior_measure=new,output_sha256=sha('candidate.csv'),input_sha256=sha('panel.csv')),ensure_ascii=False))
