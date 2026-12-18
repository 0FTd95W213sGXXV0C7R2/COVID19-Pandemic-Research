import collections as C,csv,datetime as D,json,re
import openpyxl
def read(i):
 with open(f'f{i}.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
p,o,n=map(read,range(3))
sheet=openpyxl.load_workbook('original.xlsx',read_only=True,data_only=True)['搬送困難事案（今回）']
a=list(sheet.values); rows=a[5:57];assert len({(r[1],r[2]) for r in rows})==52
names=[]; pref=None
for r in rows:
 pref=r[1] or pref;assert pref;names.append(pref)
assert len(set(names))==47
t=D.date(2020,3,30); groups=C.defaultdict(list); allw={};dat={}
for j in range(3,135):
 if j>3:t+=D.timedelta(days=7)
 e=t+D.timedelta(days=6)
 assert list(map(int,re.findall(r'(\d+)/(\d+)',a[3][j])[0]))==[t.month,t.day]
 assert list(map(int,re.findall(r'(\d+)/(\d+)',a[3][j])[1]))==[e.month,e.day]
 w=t.isoformat(); allw[w]=[list(r[j] for r in rows),a[57][j]]
 for pref,r in zip(names,rows):
  assert r[j] is None or isinstance(r[j],int)
  groups[(w,pref)].append(r[j])
  dat[(w,pref,r[2])]=r[j]
def sums(a):
 v=[z for z in a if z is not None]
 return len(a),len(v),sum(v) if v else None
def iv(s):return int(s) if s else None
mis=[]; nm=[]; old=[]; checked=0; bands=C.Counter(); print_diff=[]; extra=0
for x in p:
 w=x['week_start']; name=x['prefecture_name_ja']; checked+=1
 ex=sums(groups[(w,name)]);got=tuple(iv(x[k]) for k in ('reporting_agencies','agencies_with_numeric_values','transport_difficulty_reported_agencies_sum'))
 if ex!=got:mis.append([w,name,x['prefecture_code'],got,ex,x['coverage_status']])
 bands[x['coverage_status']]+=1
 extra+=w>'2022-03-21'
for x in n:
 w=x['week_start'];v,printed=allw[w]
 ex=(*sums(v),printed);got=tuple(iv(x[k]) for k in ('mapped_agencies','agencies_with_numeric_values','transport_numeric_component_sum','transport_published_52_agencies_total'))
 if ex!=got:nm.append([w,got,ex,x['transport_coverage_status']])
 if ex[2]!=printed:print_diff.append([w,ex])
for x in o:
 k=tuple(x[f] for f in ('week_start','prefecture','fire_department'))
 assert rows[int(x['source_row'])-6][(D.date.fromisoformat(x['week_start'])-D.date(2020,3,30)).days//7+3]==iv(x['transport_difficulty_total']),k
print(json.dumps(dict(pref_checked=checked,pref_new_weeks_after_20220321=extra,bands=bands,pref_mismatch_count=len(mis),pref_mis=mis[:10],nat_checked=len(n),nat_mis=nm,workbook_sum_vs_print_diff=print_diff,source_compare_104=len(o),partial_national_weeks=[x['week_start'] for x in n if x['agencies_with_numeric_values']!='52']),indent=2,ensure_ascii=False))
