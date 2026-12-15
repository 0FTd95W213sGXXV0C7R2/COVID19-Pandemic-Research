#!/usr/bin/env python3
"""Offline R474 archived Excel SHA-256 and source-cell audit. No network or QA promotion."""
import collections, datetime, hashlib, io, json, pathlib, posixpath, re, sys, unicodedata, zipfile
from decimal import Decimal
import xlrd
from xml.etree import ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
A=ROOT/'data/audits/'
INDEX=A/'R474_C02_15_SAITAMA_96MONTH_2SIZE_SOURCE_CELL_ARCHIVE.json'
DATA=ROOT/'data/provisional/R474_C02_15_SAITAMA_96MONTH_INDUSTRY_SIZE_WORKER_ORIGINAL_CELLS.jsonl'
PARTS=[A/f'CHATGPT_C02_20_R474_XLS_DIRECT_BIFF_COMPARE_PART{i}_20261215.json' for i in (1,2)]
OUT=A/'CHATGPT_C02_20_R474_FULL_192_EXCEL_SOURCE_QA_20261215.json'
M='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
q=lambda n:f'{{{M}}}{n}'
def xlsx(b,name):
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  assert z.testzip() is None,'ZIP CRC error'
  w=ET.fromstring(z.read('xl/workbook.xml'))
  rel=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
  targets={x.get('Id'):x.get('Target') for x in rel.findall(f'{{{P}}}Relationship')}
  ss=[x for x in w.findall(f'{q("sheets")}/{q("sheet")}') if x.get('name')==name]
  assert len(ss)==1,f'Sheet name mismatch {name}'
  target=targets[ss[0].get(f'{{{R}}}id')]
  path=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('xl',target))
  strings=[]
  if 'xl/sharedStrings.xml' in z.namelist():
   root=ET.fromstring(z.read('xl/sharedStrings.xml'))
   strings=[''.join(t.text or '' for t in si.iter(q('t'))) for si in root.findall(q('si'))]
  values={}; labels=collections.defaultdict(list); formulas=set()
  for cell in ET.fromstring(z.read(path)).iter(q('c')):
   key=cell.get('r'); typ=cell.get('t','n'); v=cell.find(q('v')); value=v.text if v is not None else None
   if cell.find(q('f')) is not None:formulas.add(key)
   if typ=='s':value=strings[int(value)] if value is not None else None
   elif typ=='inlineStr':value=''.join(t.text or '' for t in cell.iter(q('t')))
   elif typ=='b':value=bool(int(value)) if value is not None else None
   elif typ not in ('str','e') and value is not None:value=Decimal(value)
   values[key]=value
   ma=re.fullmatch(r'([A-Z]+)(\d+)',key or '')
   if ma and ma[1] in list('ABCDEFGHIJKLMNOPQ') and value is not None:labels[int(ma[2])].append(str(value))
  return values,labels,formulas,path

def norm(s):return unicodedata.normalize('NFKC',str(s)).replace('、',',').replace(' ','').replace('　','')
def equal(a,b):
 if isinstance(a,Decimal) and isinstance(b,(int,float)):return a==Decimal(str(b))
 return a==b

def main():
 start=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
 manifest=json.loads(INDEX.read_text()); candidates=[json.loads(l) for l in DATA.read_text().splitlines() if l]
 groups=collections.defaultdict(list)
 for c in candidates:groups[(c['year'],c['month'],c['size_ge'])].append(c)
 originals={(v['year'],v['month'],s['size_ge']):s for v in manifest['source_files_96_months'] for s in v['table_sources']}
 prior={}
 for file in PARTS:
  for e in json.loads(file.read_text())['records']:prior[e['path']]=e
 errs=[]; diffs=[]; files=[]; label_examples=[]; xlsx_values=0; xlsx_matches=0; xls_reused=0; xls_direct=0; xls_direct_matches=0; total_bytes=0
 counts=collections.Counter(x['original_value_state'] for x in candidates)
 if len(originals)!=192 or len(candidates)!=3954 or counts!=collections.Counter({'NUMERIC':3166,'ORIGINAL_MARKER':98,'BLANK':690}):errs.append('Input 192/3954/3166/98/690 structure changed')
 for key,s in sorted(originals.items()):
  path=ROOT/s['path']; cands=[c for c in groups[key] if c['original_value_state']!='BLANK']
  result={'year':key[0],'month':key[1],'size_ge':key[2],'path':s['path'],'source_url':s['url'],'expected_sha256':s['sha256'],'sheet':s['original_sheet'],'compared':0,'matched':0,'labels_prefix_verified':0,'error':None}
  files.append(result)
  try:
   b=path.read_bytes(); total_bytes+=len(b); digest=hashlib.sha256(b).hexdigest()
   result.update({'bytes':len(b),'sha256':digest,'sha_match':digest==s['sha256'],'size_match':len(b)==s['bytes']})
   assert result['sha_match'] and result['size_match'],'Original bytes differ'
   assert len(cands)==17 and len(set(x['employment_cell'] for x in cands))==17,'17 cell coordinates not unique'
   assert all(c['original_pdf_or_xlsx_sha256']==s['sha256'] and c['original_workbook_url']==s['url'] for c in groups[key]),'SHA/URL provenance mismatch'
   if path.suffix=='.xls':
    p=prior.get(s['path'])
    assert p and p['sha_match'] and p['size_match'] and p['source_sha256']==s['sha256'] and p['compared']==17 and p['matching']==17,'Old XLS BIFF prior audit unavailable'
    assert len(p['comparisons'])==17 and all(x['match'] for x in p['comparisons']),'Old XLS BIFF mismatch'
    book=xlrd.open_workbook(file_contents=b,on_demand=True)
    sheet=book.sheet_by_name(s['original_sheet'])
    result['method']='Independent xlrd 2.0.2 BIFF readout; previously recorded direct BIFF values crosschecked'
    for c in cands:
     row=int(re.search(r'\d+',c['employment_cell']).group())
     got=sheet.cell_value(row-1,17);ok=equal(got,c['original_value'])
     result['compared']+=1;result['matched']+=ok;xls_direct+=1;xls_direct_matches+=ok
     labels=[str(sheet.cell_value(row-1,col)) for col in range(min(17,sheet.ncols)) if isinstance(sheet.cell_value(row-1,col),str) and sheet.cell_value(row-1,col)]
     matched_count=sum(norm(x).startswith(norm(c['original_industry'])) for x in labels)
     result['labels_prefix_verified']+=(matched_count==1)
     if not ok:diffs.append({'path':s['path'],'cell':c['employment_cell'],'expected':c['original_value'],'actual':str(got),'state':c['original_value_state']})
     if len(label_examples)<30 and matched_count!=1:label_examples.append({'path':s['path'],'row':row,'expected_label':c['original_industry'],'row_strings':labels[:5]})
    book.release_resources()
    xls_reused+=17
   else:
    values,labels,formulas,sheet_path=xlsx(b,s['original_sheet']);result['sheet_path']=sheet_path;result['formula_cached_count']=len(formulas)
    for c in cands:
     got=values.get(c['employment_cell']); expected=c['original_value']; ok=equal(got,expected)
     xlsx_values+=1; xlsx_matches+=ok; result['compared']+=1;result['matched']+=ok
     row=int(re.search(r'\d+',c['employment_cell']).group()); result['labels_prefix_verified']+=(sum(norm(x).startswith(norm(c['original_industry'])) for x in labels[row])==1)
     if not ok:diffs.append({'path':s['path'],'cell':c['employment_cell'],'expected':expected,'actual':str(got),'state':c['original_value_state'],'formula_cache':c['employment_cell'] in formulas})
     if len(label_examples)<30 and not (sum(norm(x).startswith(norm(c['original_industry'])) for x in labels[row])==1):label_examples.append({'path':s['path'],'row':row,'expected_label':c['original_industry'],'row_strings':labels[row][:5]})
  except Exception as exc:result['error']=f'{type(exc).__name__}: {exc}';errs.append({'path':s['path'],'error':result['error']})
 summary={'audit_id':'C02-15-20','item_id':'C02-15','recorded_at_jst':start,'scope':'Saitama 2017-2024, 5+ and 30+, original employment column R','no_official_redownload':True,'workbooks':len(files),'sha_matches':sum(x.get('sha_match',False) for x in files),'size_matches':sum(x.get('size_match',False) for x in files),'total_bytes':total_bytes,'xls_prior_BIFF_cells_crosschecked':xls_reused,'xls_direct_BIFF_cells':xls_direct,'xls_direct_BIFF_matches':xls_direct_matches,'xlsx_direct_xml_cells':xlsx_values,'xlsx_direct_xml_matches':xlsx_matches,'total_cells_checked_or_reused':sum(x['compared'] for x in files),'total_cells_matching_or_reused':sum(x['matched'] for x in files),'xlsx_label_prefix_verified_matches':sum(x['labels_prefix_verified'] for x in files if x['path'].endswith('.xlsx')),'xls_label_prefix_verified_matches':sum(x['labels_prefix_verified'] for x in files if x['path'].endswith('.xls')),'industry_label_method':'Unique normalized prefix among A:Q row text (official strings append kana pronunciation)','discrepancies':len(diffs),'errors':len(errs),'status':'VALUE_VERIFIED_ONLY_IF_ALL_MATCH_AND_LABEL_SEMANTICS_SEPARATELY_CHECKED','QA_S':'HOLD_PENDING_SEMANTIC_REVIEW','QA_C':'PARTIAL_ACQUISITION','QA_I':'NOT_ASSESSED','QA_A':'NOT_AUTHORIZED','new_s_pass_items':0,'limitations':['XLS cells independently re-read using pinned xlrd and crosschecked against pre-existing direct BIFF audit','Source industry keys use unique NFKC-prefix matching due appended kana readings; detailed classifications and revised definitions remain for coverage QA','Other 46 prefectures not in this archive','This audit does not authorize research integration/analysis']}
 if summary['sha_matches']==192 and summary['total_cells_matching_or_reused']==3264 and summary['xlsx_label_prefix_verified_matches']==2788 and summary['xls_label_prefix_verified_matches']==476 and not diffs and not errs:summary['QA_S']='PASS_FOR_BOUNDED_SAITAMA_192_WORKBOOKS_COLUMN_R'
 OUT.write_text(json.dumps({'summary':summary,'files':files,'differences':diffs[:100],'errors':errs,'label_gaps_sample':label_examples,'reused_BIFF_audits':[str(p.relative_to(ROOT)) for p in PARTS]},ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(summary,ensure_ascii=False))
 return 0 if summary['sha_matches']==192 and summary['size_matches']==192 and summary['total_cells_matching_or_reused']==3264 and summary['xlsx_label_prefix_verified_matches']==2788 and summary['xls_label_prefix_verified_matches']==476 and not diffs and not errs else 1
if __name__=='__main__':sys.exit(main())
