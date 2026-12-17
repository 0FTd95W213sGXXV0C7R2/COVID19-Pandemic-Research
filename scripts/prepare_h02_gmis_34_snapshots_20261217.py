import csv, json, pathlib, hashlib, datetime, collections, io, zipfile, sys
def now(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
rawdir=pathlib.Path(sys.argv[1]); prior=pathlib.Path(sys.argv[2]); srcmanifest=pathlib.Path(sys.argv[3]); outdir=pathlib.Path(sys.argv[4]);outdir.mkdir(exist_ok=True)
manifest=json.loads(srcmanifest.read_text()); assert len(manifest)==34 and len({m['date'] for m in manifest})==34
base=prior.read_bytes(); rows=list(csv.DictReader(io.StringIO(base.decode('utf-8')))); assert len(rows)==376 and len(rows[0])==27
keys={(r['period_start'],r['region_code']) for r in rows}; assert len(keys)==376
stamp=now(); new=[]; exclusions=[]
for m in manifest:
 date=m['date']; p=rawdir/(date+'.csv'); b=p.read_bytes()
 assert date>='2022-04-20' and hashlib.sha256(b).hexdigest()==m['sha256']
 for enc in ('utf-8-sig','cp932'):
  try: txt=b.decode(enc);break
  except UnicodeError:pass
 rec=list(csv.reader(io.StringIO(txt))); h=next(i for i,x in enumerate(rec) if x[0]=='都道府県番号')
 assert rec[h][:12]==['都道府県番号','都道府県','二次医療圏番号','二次医療圏名','医療機関コード','医療機関名','報告状況','実績日','確保病床数','即応病床数','入院中','備考（入院中患者数）']
 data=collections.defaultdict(list); codes=set()
 for i,r in enumerate(rec[h+1:],h+2):
  if not any(r):continue
  pref=int(r[0]);assert 1<=pref<=47 and (pref,r[4]) not in codes
  codes.add((pref,r[4]));assert r[6] in ('報告済み','未報告')
  if r[6]=='報告済み':assert datetime.datetime.strptime(r[7],'%Y/%m/%d').date().isoformat()==date
  data[pref].append((i,r))
 sums=collections.Counter()
 for pref in range(1,48):
  group=data[pref]; reported=[(i,r) for i,r in group if r[6]=='報告済み']
  paired=[(i,r) for i,r in reported if all(t.strip().isdigit() for t in r[9:11])]
  for i,r in reported:
   if not all(t.strip().isdigit() for t in r[9:11]):exclusions.append(dict(date=date,prefecture=pref,record=i,facility_code=r[4],ready_beds=r[9],inpatients=r[10],reason='reported_but_pair_missing'))
  n=sum(int(r[10]) for _,r in paired); d=sum(int(r[9]) for _,r in paired)
  reason='' if paired and d else 'prefecture_not_listed' if not group else 'no_complete_reported_pair' if not paired else 'zero_denominator'
  code=f'{pref:02d}000';assert (date,code) not in keys;keys.add((date,code))
  note=dict(report_rate=len(reported)/len(group) if group else None,reported=len(reported),total=len(group),complete_pairs=len(paired),reported_pair_missing=len(reported)-len(paired),limitation='reporting facilities with numeric paired values only; not all-facility occupancy; comparability pending')
  rr=dict(rows[-1]);rr.update(period_start=date,period_end=date,region_code=code,value=str(100*n/d) if paired and d else '',numerator=str(n) if paired else '',denominator=str(d) if paired else '',missing_reason=reason,definition_version='UNVERIFIED:GMIS-reported-paired-'+date.replace('-',''),source_id='GMIS-'+date.replace('-',''),source_url=m['url'],source_locator=f'prefecture number {pref}; report status and same-day pair; header record {h+1}',notes=json.dumps(note,ensure_ascii=False,separators=(',',':')),recorded_jst=stamp)
  new.append(rr);sums.update(total=len(group),reported=len(reported),paired=len(paired),numerator=n,denominator=d,missing_prefecture=not bool(group),missing_value=bool(reason),incomplete_reported=len(reported)-len(paired))
 m.update(encoding=enc,header_record=h+1,**sums)
 # independent extraction with named columns, compare national sums and each region
 check=collections.defaultdict(lambda:[0,0,0]); reader=csv.DictReader(io.StringIO(txt),fieldnames=rec[h]); 
 for i,r in enumerate(reader):
  if i<=h or not (r.get('都道府県番号') or '').isdigit() or r.get('報告状況')!='報告済み':continue
  a,b=r['入院中'],r['即応病床数']
  if a.strip().isdigit() and b.strip().isdigit():
   v=check[int(r['都道府県番号'])];v[0]+=int(a);v[1]+=int(b);v[2]+=1
 for rr in new[-47:]:
  pref=int(rr['region_code'][:2]);n,d,k=check[pref];assert rr['numerator']==(str(n) if k else '') and rr['denominator']==(str(d) if k else '')
assert len(new)==1598 and len(keys)==1974
buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=list(rows[0]),quoting=csv.QUOTE_ALL,lineterminator='\r\n');w.writerows(new)
assert base.endswith((b'\n',b'\r'))
dest=outdir/'DERIVED-BED-OCCUPANCY.csv'; dest.write_bytes(base+buf.getvalue().encode());assert dest.read_bytes().startswith(base)
allr=list(csv.DictReader(dest.open(newline='')));assert allr[:376]==rows and allr[376:]==new
archive=outdir/'GMIS_20220420_20240207_originals.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for m in manifest:z.write(rawdir/(m['date']+'.csv'),m['date']+'_'+m['url'].split('/')[-1])
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for m in manifest:assert hashlib.sha256(z.read(m['date']+'_'+m['url'].split('/')[-1])).hexdigest()==m['sha256']
result=dict(recorded_jst=stamp,source_list='https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000121431_00335.html',source_files=manifest,prior_rows=376,prior_dates=8,prior_bytes_unchanged=True,added_rows=len(new),added_dates=34,total_rows=len(allr),total_dates=42,missing_prefecture_rows=sum(m['missing_prefecture'] for m in manifest),missing_value_rows=sum(m['missing_value'] for m in manifest),total_source_facility_rows=sum(m['total'] for m in manifest),reported_facility_rows=sum(m['reported'] for m in manifest),complete_pair_facility_rows=sum(m['paired'] for m in manifest),reported_incomplete_pairs=exclusions,independent_named_column_replay='PASS all 1598 prefecture-date pairs',quality='HOLD',analysis_permission='NOT_AUTHORIZED',files={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in (dest,archive)})
(outdir/'GMIS_20220420_20240207_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in result.items() if k not in ('source_files','reported_incomplete_pairs')})
