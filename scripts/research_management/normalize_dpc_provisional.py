import csv,gzip,json,zipfile,collections,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(exist_ok=True)
groups=collections.defaultdict(list)
with zipfile.ZipFile(src) as z:
 assert z.testzip() is None
 for line in z.open('dpc_additional_rows.jsonl'):
  r=json.loads(line); groups[tuple(r[:4])].append(r)
counts=collections.Counter(); seen=set(); duplicates=[]
def fill(a):
 last=None; b=[]
 for x in a:
  if x not in (None,''): last=x
  b.append(last)
 return b
with gzip.open(out/'dpc_normalized.csv.gz','wt',encoding='utf-8',newline='',compresslevel=1) as f:
 w=csv.writer(f);w.writerow(['source','member','sheet','edition_year','reference_year','row','column','facility_id','serial','facility_name','disease_code','disease_name','surgery','hospital_group','mdc','metric','unit_candidate','raw_json','status','reprint','analysis_ready'])
 for k,rs in sorted(groups.items()):
  url,member,sheet,year=k; h=rs[0][5]; sig=hashlib.sha256(json.dumps([r[5] for r in rs],ensure_ascii=False).encode()).hexdigest(); key=(year,sheet.strip(),sig)
  if key in seen: duplicates.append(url);continue
  seen.add(key); disease=name=kind=None
  fh=fill(h); f2=fill(rs[1][5]);
  for r in rs:
   n,a=r[4:]; specs=[]; fid=serial=facility=dc=dn=surgery=group=mdc=''
   if '6桁' in sheet:
    if n==1:continue
    if a[0] not in (None,''): disease,name=a[:2]
    if a[2] not in (None,''):kind=a[2]
    if not disease or kind not in ('件数','在院日数') or a[3] in (None,''):counts['excluded_rows']+=1;continue
    dc,dn,surgery=disease,name,a[3]
    for j in range(4,len(h)):
     if kind=='在院日数' and j%2:continue
     specs.append((j,year,kind if j%2==0 else '構成割合','件' if kind=='件数' and j%2==0 else '日' if kind=='在院日数' else '比率',h[j-j%2],''))
   elif 'MDC' in h:
    if n<=3:continue
    fid,serial,facility=a[:3]
    if not facility:counts['excluded_rows']+=1;continue
    for j in range(3,len(h)):specs.append((j,year,rs[2][5][j],'件候補','',f2[j]))
   elif 'ICD10' in h:
    if n<=3:continue
    dc,dn=a[:2]
    if not dc:counts['excluded_rows']+=1;continue
    for j in range(2,len(h)):specs.append((j,year,rs[2][5][j],{'件数':'件','平均値':'日','変動係数':'無次元'}.get(rs[2][5][j],'未確定'),f2[j],''))
   else:
    if n<=2:continue
    fid,serial,facility=a[:3]
    if not facility:counts['excluded_rows']+=1;continue
    for j in range(3,len(h)):
     y=str(rs[1][5][j]).replace('令和','').replace('年度','').replace('元','1'); metric=fh[j];specs.append((j,str(2018+int(y)),metric,'比率' if '率' in metric else '月平均件数','',''))
   for j,ref,metric,unit,g,m in specs:
    v=a[j] if j<len(a) else None; status='numeric' if isinstance(v,(int,float)) else 'blank' if v in (None,'') else 'symbol_or_text'; counts[status]+=1;counts[sheet.strip()]+=1
    w.writerow([*k,ref,n,j+1,fid,serial,facility,dc,dn,fh[j] if 'ICD10' in h else surgery,g,m,metric,unit,json.dumps(v,ensure_ascii=False),status,'再掲' in str(surgery),False])
summary={'counts':dict(counts),'exact_duplicate_sources':duplicates,'source_sheets':len(groups),'analysis_ready':False,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest()};(out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(summary)
