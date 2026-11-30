import csv,zipfile,io,sys,openpyxl,collections
from pathlib import Path
base=Path(sys.argv[1]); w=openpyxl.load_workbook(io.BytesIO(zipfile.ZipFile(base/'batch_20261130_091719.zip').read('labor_1_a_1.xls')),data_only=True)
counts=collections.Counter()
with (base/'labor_cell_flags.csv').open('w',encoding='utf-8',newline='') as f:
 out=csv.writer(f,lineterminator='\n');out.writerow(['series_type','month','source_row','source_column','indicator','format_flag','number_format'])
 for i,n in enumerate(['adjusted','original']):
  with (base/f'labor_{n}_monthly.csv').open(encoding='utf-8',newline='') as src:
   rows=csv.reader(src);h=next(rows)
   for r in rows:
    for j in range(5,23):
     fmt=w.worksheets[i].cell(int(r[1]),j).number_format
     flag='angle_brackets' if '"<"' in fmt else 'parentheses' if '\\(' in fmt else ''
     if flag:
      out.writerow([n,r[0],r[1],j,h[j-2],flag,fmt]);counts[n,flag]+=1
print(counts);assert sum(counts.values())==270
