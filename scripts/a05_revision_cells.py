import csv,json,pathlib,unicodedata,re
from decimal import Decimal
from datetime import datetime,timezone,timedelta
from openpyxl import load_workbook
p=pathlib.Path('data/metadata/a05')
w=load_workbook('data/raw/a05/workforce/revision/000040510343.xlsx',read_only=True,data_only=True)
s=w['R6_mr_KD0010']
rows=list(s.values)
def norm(x): return re.sub(r'\s+','',unicodedata.normalize('NFKC',str(x)))
def num(x): return Decimal(str(x).replace(',',''))
raw=list(csv.reader(open('data/raw/a05/workforce/nursing_totals/000040298297.csv',encoding='cp932')))
# Find the 48 consecutive numeric rows in each half, independently.
def block(rs):
    out=[]
    for i,r in enumerate(rs):
        try:
            vals=[num(v) for v in r[1:9]]
            if len(vals)==8 and r[0] is not None: out.append((i+1,norm(r[0]),vals))
        except Exception: pass
    assert len(out)==48, len(out)
    return out
a=block(rows[:56]); b=block(rows[56:]); c=block(raw)
changes=[]; mismatches=[]
for i,(x,y,z) in enumerate(zip(a,b,c)):
    assert x[1]==y[1],(x,y)
    # compare region names after removing leading codes
    def region(v): return re.sub(r'^\d{2}','',v)
    assert region(x[1])==region(z[1]),(x[1],z[1])
    for k in range(8):
        if x[2][k]!=y[2][k]: changes.append(dict(region=x[1],column=k+2,corrected_row=x[0],old_row=y[0]+56,before=str(y[2][k]),after=str(x[2][k])))
        if x[2][k]!=z[2][k]: mismatches.append(dict(region=x[1],column=k+2,corrected=str(x[2][k]),csv=str(z[2][k])))
result=dict(recorded_jst=datetime.now(timezone(timedelta(hours=9))).isoformat(),sheet=s.title,compared_cells=384,changes=changes,csv_mismatches=mismatches,acceptance='hold')
(p/'nursing2024_revision_cell_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False))
