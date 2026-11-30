import csv,zipfile,io,openpyxl,decimal,collections,sys
from pathlib import Path
base=Path(sys.argv[1])
w=openpyxl.load_workbook(io.BytesIO(zipfile.ZipFile(base/'batch_20261130_091719.zip').read('labor_1_a_1.xls')),data_only=True)
for i,n in enumerate(['adjusted','original']):
 s=w.worksheets[i]; rows=list(csv.reader(open(base/('labor_'+n+'_monthly.csv'),encoding='utf-8')))[1:]; errors=[];formats=collections.Counter(); y=None
 for r in rows:
  k=int(r[1]); cells=list(s[k]); a=cells[0].value; m=cells[1].value
  if a is not None and not str(a).startswith("※注"):
   if str(a).isdigit(): y=int(a)
   else:
    era={'昭和':1925,'平成':1988,'令和':2018}[str(a)[:2]];y=era+int(str(a)[2:-1].strip().replace('元','1'))
  if r[0]!=f'{y:04d}-{int(m[:-1]):02d}':errors.append((k,'date',r[0],y,m))
  if r[2]!=str(cells[3].value or ''):errors.append((k,'flag'))
  for j,(a,b) in enumerate(zip(r[3:],cells[4:]),5):
   formats[b.number_format]+=1
   try: eq=decimal.Decimal(a)==decimal.Decimal(str(b.value))
   except decimal.InvalidOperation: eq=a==str(b.value)
   if not eq:errors.append((k,j,a,b.value))
 print(n,len(rows),len(rows)*18,'errors',len(errors),errors[:10], 'formats',formats,'period',rows[0][0],rows[-1][0])
 assert not errors
