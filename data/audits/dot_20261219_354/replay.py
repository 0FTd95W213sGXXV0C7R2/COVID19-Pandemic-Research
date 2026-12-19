# Run with pcr.csv, panel.csv and layout text from source PDFs 1–3 in the audit.
import csv,re,json,collections
rows=list(csv.DictReader(open('pcr.csv')))
db={(x['week_start'],x['prefecture_code']):x for x in rows}
assert len(db)==len(rows)
res={}
for i,w,end,cutoff in [(1,'2022-01-31','2022-02-06','2022-02-10'),(2,'2022-02-28','2022-03-06','2022-03-10'),(3,'2022-08-15','2022-08-21','2022-08-25')]:
 s=open(f'{i}.txt').read()
 cells={}
 for l in s.splitlines():
  if not re.match(r'^\s*\d{1,2}\s',l):continue
  for p,name,v in re.findall(r'(\d{1,2})\s+([^\s\d]+)\s+([\d,]+)',l):
   assert p not in cells;cells[p]=int(v.replace(',',''))
 assert set(map(int,cells))==set(range(1,48))
 tot=int(re.search(r'合計\s+([\d,]+)',s).group(1).replace(',',''))
 assert sum(cells.values())==tot
 diff=[p for p,v in cells.items() if (str(v),end,cutoff)!=(tuple(db[w,p.zfill(2)][k] for k in ('pcr_test_events','week_end','response_cutoff')))]
 res[w]={'total':tot,'matching':47-len(diff),'diff':diff}
panel=collections.Counter()
for x in csv.DictReader(open('panel.csv')):
 k=x['week_start'],x['prefecture_code'];y=db.get(k,{})
 if (x['mhlw_pcr_test_events'],x['mhlw_source_url'])!=(y.get('pcr_test_events',''),y.get('source_url','')):panel['diff']+=1
 panel['populated' if y else 'empty']+=1
print(json.dumps(dict(official=res,panel=panel)))
