import csv,io,json,re,pathlib,hashlib,datetime,unicodedata
p=json.load(open('plan.json')); f=['2017.pdf','2018.pdf','revised.csv']; obs=[]
for path,m in zip(f,p['inputs']):
 b=pathlib.Path(path).read_bytes()
 assert len(b)==m['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==m['sha']
 obs.append({**m,'sha256':hashlib.sha256(b).hexdigest()})
def clean(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
def df(y):
 result={}
 for i,page in enumerate(pathlib.Path(f'{y}.txt').read_text().split('\f'),1):
  for ln in page.splitlines():
   b=re.split(r'\s{2,}',ln.strip())
   code=(b[0] if b and b[0] in p['codes'] else '00000' if i==1 and b[:2]==['総','数'] and len(b)==6 and clean(b[2]).isdigit() else '')
   if not code:continue
   assert len(b)==(6 if code=='00000' else 10) and code not in result,(y,code,b)
   result[code]={'page':i,'current':int(clean(b[2])),'previous':int(clean(re.sub(r'\s+\d{1,3}(?: \d{3})?\.\d+$','',b[-1]) if code=='00000' else b[-2])),'label':'総数' if code=='00000' else b[1]}
 assert set(result)==set(p['codes']),result
 return result
a=df(2017); b=df(2018)
rows=list(csv.reader(io.StringIO(pathlib.Path('revised.csv').read_bytes().decode('cp932',errors='replace'))))
assert '平成29年' in rows[0][0] and '全国' in rows[1][0] and '再集計後' in rows[3][0] and '2013年版' in rows[2][0] and rows[4][2]=='総数' and clean(rows[5][0]).endswith('*総数')
out=[]
for i,r in enumerate(rows[6:],7):
 if len(r)==1:break
 if r[1]!='総数':continue
 k='00000' if clean(r[0])=='総数' else r[0][:5]
 if k not in a:continue
 orig=a[k]['current']; ref=b[k]['previous']; val=int(r[2])
 name=clean(r[0])[5:] if k!='00000' else '総数'
 assert name.startswith(clean(a[k]['label'])) and name.startswith(clean(b[k]['label']))
 out.append(dict(code=k,name=name,pre_revision_2017=orig,mhlw_2018_report_revised_2017=ref,estat_csv_revised_2017=val,revision_delta=val-orig,equal_revised=val==ref,original_pdf_page=a[k]['page'],revision_pdf_page=b[k]['page'],estat_csv_record=i,estat_csv_col=3))
assert len(out)==6
es={'id':p['id'],'plan_commit':'8480993ee91957ba9e1465a789336bc3b90b712b','input_commit':p['input_commit'],'jst':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),'scope':p['scope'],'n':6,'k':6,'rate':1,'matching_revised':sum(x['equal_revised'] for x in out),'known_all_cause_guard':1,'new_priority_cause_checks':5,'unexpected_differences':sum(not x['equal_revised'] for x in out),'indeterminate':0,'rows':out,'source_sha256':obs,'official_sources':{'notification':'https://www.mhlw.go.jp/stf/newpage_04274.html','estat_csv':'https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032026007&fileKind=1','mhlw_2018_table_7':'https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/kakutei18/dl/00_all.pdf#page=17'},'limitation':'Meaning of labels and statistical stratum verified; neither ICD range equivalence across years nor age/region/month allocations proved. No downstream research data error was demonstrated. HOLD unchanged.'}
pathlib.Path('result.json').write_text(json.dumps(es,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False))
