from pathlib import Path
import json,re,subprocess,openpyxl,xlrd,pymupdf
from source_first_pipeline import now,dump,sha
q=json.load(open('data/audits/R386_CANDIDATE_REUSE_SCAN.json'))
ledger={r['id']:r for r in json.load(open('data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json'))['items']}
def extract(key,p):
 if key=='A01-1':
  w=openpyxl.load_workbook(p,read_only=True)
  scopes=[]
  for s in w.worksheets:
   head=next(s.iter_rows(min_row=4,max_row=4,values_only=True)); idx=[i for i,x in enumerate(head) if isinstance(x,str) and '週' in x]
   scopes.append({'sheet':s.title,'first_week':head[idx[0]],'last_week':head[idx[-1]],'weeks':len(idx),'dimensions':list(head[:2])})
  return scopes,'4シートで消防本部別週次。週の最終年と全消防本部網羅性は資料単独で確定しない。'
 if key=='H04-9':
  s=xlrd.open_workbook(p).sheet_by_index(0)
  return {'sheet':s.name,'years':[int(re.sub(r'[^0-9]','',v)) for v in s.row_values(5) if isinstance(v,str) and re.search(r'\d{4}',v)],'unit':s.cell_value(2,1)},'全国・サービス別2011～2017年。2018～2024年及び都道府県軸を原表に含まない。'
 if key=='C03-6':
  w=openpyxl.load_workbook(p,read_only=True);rows=list(w.worksheets[0].values)
  records=[x for x in rows if isinstance(x[0],str) and re.fullmatch(r'\d{4}年度',x[0])]
  return {'sheet':w.worksheets[0].title,'first':records[0][0],'last':records[-1][0],'count':len(records),'1956_original':[records[0][2],records[0][7]],'1957_note':rows[1][0]},'全国年次の範囲は充足。1956年申請原記号と1957年部分年を保持。地域月次はこの原表の適用外。'
 with pymupdf.open(p) as d:
  if key=='H05-6':
   years=[]
   for i,page in enumerate(d,1):
    text=page.get_text(); y=sorted(set(map(int,re.findall(r'(20\d{2})年度',text))));assert y==list(range(2020,2025))
    years.append({'page':i,'years':y,'stage':i})
   return {'pages':years,'diseases':['麻しん','風しん']},'2020～2024年度、2疾病・2接種期。要求2025年度が範囲外。地図階級から割合を復元しない。'
  s=''.join(d[0].get_text().split()); assert '4月22日12時時点' in s
  return {'pages':len(d),'reference':'4月22日12時時点','population':'国公私立学校'},'2020年4月22日時点。要求期間2本に対する日数分布と事象別平均の完備資料ではない。'
out=[]
for c in q['candidates']:
 if not c['matches']:continue
 key=c['item_ids'][0];r=c['matches'][0];p=Path(r['path']);h=sha(p.read_bytes());assert h==r['sha256']
 observed,gap=extract(key,str(p))
 out.append(dict(item=key,url=c['url'],path=str(p),sha256=h,required_period=ledger[key]['period'],required_granularity=ledger[key]['granularity'],observed=observed,comparison=gap,decision='BOUNDED_SCOPE_CONFIRMED' if key=='C03-6' else 'SCOPE_GAP_CONFIRMED'))
assert len(out)==5
dump(Path('data/audits/R388_REUSED_FIVE_SCOPE_CHECK.json'),dict(recorded_at_jst=now(),records=out,analysis='NOT_RUN'))
