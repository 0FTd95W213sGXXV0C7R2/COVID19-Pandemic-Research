import csv,gzip,json,hashlib,datetime,math
from pathlib import Path

HOLD='HOLD_WEEK_CONVENTION_UNVERIFIED'
AUTH='NOT_AUTHORIZED'
def read(p):
    f=gzip.open(p,'rt',encoding='utf-8-sig',newline='') if str(p).endswith('.gz') else open(p,encoding='utf-8-sig',newline='')
    with f: return list(csv.DictReader(f))
def unique(rows,key):
    d={key(r):r for r in rows}
    assert len(d)==len(rows)
    return d
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
source='20230511_genome_weekly_lineageJAPAN.csv'
raw=read(source)
assert len(raw)==651
lineages=unique(raw,lambda r:r['Lineage'])
totals=unique(read('E00-12_weekly_sample_totals.csv'),lambda r:r['original_week'])
results={}
for n in (89,108):
    weekly=read(f'weekly{n}.csv')
    byweek=unique(weekly,lambda r:r['original_week_candidate'])
    assert len(weekly)==n
    rows=read(f'E00-12_lineage_{n}week_matched.csv.gz')
    assert len(rows)==n*len(raw)
    assert len(unique(rows,lambda r:(r['Lineage'],r['original_week'])))==len(rows)
    assert {r['original_week'] for r in rows}==set(byweek)
    output=f'H01_LINEAGE_EPI_VRS_{n}WEEK_DIRECT_JOIN_20261217.csv.gz'
    fields=list(rows[0])+[k for k in weekly[0] if k not in ('quality','analysis_permission')]
    sums={w:0 for w in byweek}
    with gzip.GzipFile(output,'wb',mtime=0) as z:
        import io
        with io.TextIOWrapper(z,encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
            for i in rows:
                w=i['original_week']; v=byweek[w]
                assert i['quality']==v['quality']==HOLD and i['analysis_permission']==v['analysis_permission']==AUTH
                assert int(i['count'])==int(lineages[i['Lineage']][w])
                assert int(i['sample_count'])==int(v['genome_sample_count'])==int(totals[w]['sample_count'])
                assert math.isclose(float(i['sample_share_pct']),100*int(i['count'])/int(i['sample_count']),abs_tol=1e-10)
                sums[w]+=int(i['count'])
                writer.writerow({**i,**v})
    assert all(sums[w]==int(totals[w]['sample_count']) for w in sums)
    joined=read(output)
    assert len(joined)==len(rows)
    for i,j in zip(rows,joined):
        assert all(j[k]==v for k,v in i.items())
        assert all(j[k]==v for k,v in byweek[i['original_week']].items())
    results[n]={'rows':len(joined),'columns':len(fields),'unique_weeks':n,'lineages':len(raw),'count_sum':sum(sums.values()),'policy_missing_weeks':sum(not r['policy_stringency_index_mean'] for r in weekly),'policy_missing_rows':sum(not r['policy_stringency_index_mean'] for r in joined),'start_assumed':weekly[0]['week_start_assumed_iso'],'end_assumed':weekly[-1]['week_start_assumed_iso'],'sha256':sha(output),'file':output,'input_weekly_sha256':sha(f'weekly{n}.csv'),'input_lineage_sha256':sha(f'E00-12_lineage_{n}week_matched.csv.gz')}
print(json.dumps(results,ensure_ascii=False,indent=2))
Path('join_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
