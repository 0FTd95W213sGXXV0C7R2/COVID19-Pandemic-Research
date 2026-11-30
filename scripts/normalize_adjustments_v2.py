import csv,io,zipfile,re,sys,collections
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1]); out=Path(sys.argv[2]); counts=collections.Counter()
with out.open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f); w.writerow(['sheet','title','population','period','source_row','source_column','item_code','label','cell_type','value'])
 for n in z.namelist():
  if not(n.startswith('adjusted') and n.endswith('.csv')): continue
  d={(int(r['row']),int(r['column'])):(r['cell_type'],r['value']) for r in csv.DictReader(io.StringIO(z.read(n).decode()))}
  def v(i,j): return d.get((i,j),('',''))[1]
  years={j:v(10,j)[:4] for i,j in d if i==10 and re.fullmatch(r'20\d\d年',v(i,j))}; year=''; periods={}
  for j in range(min(years),max(k for i,k in d)+1):
   year=years.get(j,year); h=v(12,j).strip()
   if re.fullmatch(r'\d+月',h): periods[j]=year+'-'+h[:-1].zfill(2)
   elif re.fullmatch(r'\d+～\d+月',h): periods[j]=year+'-Q'+str((int(h.split('～')[0])-1)//3+1)
   elif j in years and not h: periods[j]=year
  for (i,j),(t,value) in sorted(d.items()):
   if i<14 or j not in periods: continue
   label=' | '.join(v(i,k).strip() for k in range(9,min(periods)) if v(i,k).strip())
   if not label: raise ValueError((n,i,j,value))
   w.writerow([n,v(5,8),v(7,8),periods[j],i,j,v(i,6),label,t,value]); counts[(n,t)]+=1
print(counts); print(sum(counts.values()))
