import json,hashlib,csv,subprocess
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime
from zoneinfo import ZoneInfo
AUD=Path('data/audits')
now=datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(timespec='seconds')
baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
rows=[]
totals=[]
reports=[]
sources=[]
monthly=set()
annual={}
sums=defaultdict(Counter)
for n in (22,23,24,25,26,27):
 path,=AUD.glob(f'DOT-AUD-20261211-{n}_C04_4_*RESULT.json')
 raw=path.read_bytes()
 d=json.loads(raw)
 assert d['matches']==d['n']==d['k']==60 and len(d['data'])==6
 reports.append({'path':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'reused_independent_cell_checks':60})
 for page in d['data']:
  period=page['period']
  assert period not in monthly and len(page['cells'])==10
  monthly.add(period)
  if 'path' in page:
   original=Path(page['path']).read_bytes()
   assert hashlib.sha256(original).hexdigest()==page['sha256']
   assert len(original)==page['bytes']
   assert hashlib.sha1(f'blob {len(original)}\0'.encode()+original).hexdigest()==page['blob']
   sources.append({'period':period,'path':page['path'],'sha256':page['sha256']})
   original_sha=page['sha256']; url=page['image_url']
   verification='SAVED_BYTES_REHASHED'
  else:
   original_sha=page['original']['sha256'];url=page['original']['imageUrl']
   verification='PRIOR_DOT_RECEIPT_ONLY_THIS_RUN'
  total=page.get('monthTotal',page.get('total'))
  assert isinstance(total,int) and len({c['industry'] for c in page['cells']})==10
  assert total==sum(c['official'] for c in page['cells'])
  totals.append([period,total,original_sha,str(path),verification])
  for c in page['cells']:
   assert c['stored']==c['official'] and type(c['official']) is int and c['official']>=0
   sums[period[:4]][c['industry']]+=c['official']
   rows.append([period,c['industry'],c['official'],'件','全国',url,original_sha,str(path),verification,'HOLD'])
 if 'annual' in d:
  annual[d['data'][0]['period'][:4]]=d['annual']
assert monthly=={f'{y}-{m:02}' for y in range(2022,2025) for m in range(1,13)}
for y,categories in sums.items():
 published={c['industry']:c['annualPublished'] for c in annual[y]['byIndustry']}
 assert published==categories and sum(categories.values())==annual[y]['total']
out=Path('data/curated/research_candidates/CODEX_C04_4_TSR_2022_2024_RECONCILED_HOLD_20261211.csv')
with out.open('w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['period','industry','count_raw','unit','geography','source_image_url','original_sha256','dot_audit','readback_state','quality'])
 writer.writerows(sorted(rows))
result={'recorded_at_jst':now,'source_head':baseline,'target':['C04-1','C04-4'],'scope':'全国、負債1,000万円以上、TSR 2022–2024暦月、10産業',
 'monthly_totals_verified':len(totals),'annual_industry_sums_matched':30,
 'annual_totals':{y:v['total'] for y,v in annual.items()},'verified_original_byte_files':sources,
 'monthly_totals':sorted(totals),'reused_dot_audits':reports,'new_original_value_cell_comparisons':0,
 'normalized_evidence_rows':len(rows),'new_observations':0,'new_source_downloads':0,
 'output':str(out),'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
 'remaining':{'C04-1':'要求年全体と資料版の網羅性、全国総数と産業集計の定義を確認。',
 'C04-4':'2017–2021年の証拠と同一定義で接続。2017–2024全範囲・産業分類の採用条件は未判定。2022年画像は既往Dot証跡を利用。'},
 'item_qa':'HOLD','analysis':'STOPPED'}
(AUD/'CODEX_P0_C04_1_C04_4_TSR_RECONCILIATION_20261211.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(now,len(rows),len(totals),len(sources),result['annual_totals'])
