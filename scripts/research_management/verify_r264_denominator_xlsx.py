"""Independent R264 audit: python verify_r264.py <acquisition-data-directory>."""
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

folder = Path(sys.argv[1])
groups = {
 '000': ('総数', ['総数']),
 '008': ('15歳未満', ['0～4歳','5～9歳','10～14歳']),
 '002': ('15～64歳', [f'{a}～{a+4}歳' for a in range(15,65,5)]),
 '003': ('65歳以上', ['65～69歳','70～74歳','75～79歳','80～84歳','85歳以上']),
 '006': ('65～74歳', ['65～69歳','70～74歳']),
 '007': ('75歳以上', ['75～79歳','80～84歳','85歳以上']),
}
sexes = {'男女計':'000', '男':'001', '女':'002'}
areas = {f'{a:02d}000' for a in range(1,48)}
labels = {ab[0]:code for code,ab in groups.items()}
cohorts = {2021:('1301','000032191052','000032191051'), 2024:('1901','000040268919','000040268918')}

def loadtext(name, blob, jsonl=False):
    raw=(folder/name).read_bytes()
    assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==blob
    return ([json.loads(line) for line in raw.splitlines()] if jsonl else json.loads(raw))

def sheet(year, source, table):
    path=folder/f'{source}.xlsx'
    raw=path.read_bytes()
    s=load_workbook(path, read_only=True, data_only=True)[f'第{table}表']
    rows=list(s.iter_rows())
    assert rows[3][8].value=='人口推計' and rows[4][8].value==f'第{table}表'
    return rows, {'statInfId':source,'sheet':s.title,'sha256':hashlib.sha256(raw).hexdigest(),
                    'bytes':len(raw),'url':f'https://www.e-stat.go.jp/stat-search/file-download?statInfId={source}&fileKind=0'}

def total_rows(rows,year):
    for row in rows[8:]:
        area, pop = row[10].value,row[9].value
        if area in areas and pop=='総人口':
            assert row[8].value==f'{year}年10月1日現在' and row[11].value.strip()
            yield area,row

cross_name='R264_A05_2_2021_2024_T10_T11_1692_CROSSWALK.jsonl'
cross=loadtext(cross_name,'8d7aaea260e950a06fec6ed5ea5f214593523afc',True)
cross_idx={(d['year'],d['area_code'],d['sex_code'],d['group_code']):d for d in cross}
assert len(cross)==len(cross_idx)==1692
blobs={2021:'36889d84f7d6a329463cb2b06dd8a249defaebfc',2024:'538937421518bbc4bcc15d3c88add5aef3565ae2'}
expected_t10={2021:'4617cf8741c162cc6daa3a70e386c64fa6e4029d36a1e2c559314b781c7b98c5',2024:'01eb89479ecfe24b072c6bd5e93a3d34efbb1bc7c1f7cba1aba0fe1ad9d14c53'}
detail=[]; sources={}; summaries={}
for year,(code,src11,src10) in cohorts.items():
    srcname=f'R264_A05_2_API_T11_{year}.json'
    page=loadtext(srcname,blobs[year])['data']['GET_STATS_DATA']
    assert page['RESULT']['STATUS']==0 and page['PARAMETER']['STATS_DATA_ID']=='0003448225'
    data=page['STATISTICAL_DATA']
    m=data['TABLE_INF']
    assert m['@id']=='0003448225' and m['TITLE']['@no']=='011' and m['UPDATED_DATE']=='2025-10-03'
    assert m['STATISTICS_NAME_SPEC']['TABULATION_SUB_CATEGORY2']=='令和２年国勢調査基準'
    assert data['RESULT_INF']=={'TOTAL_NUMBER':846,'FROM_NUMBER':1,'TO_NUMBER':846}
    dest={}
    for d in data['DATA_INF']['VALUE']:
        assert (d['@time'],d['@cat03'],d['@tab'],d['@unit'])==(code,'001','001','千人')
        key=(d['@area'],d['@cat01'],d['@cat02'])
        assert key not in dest
        dest[key]=d['$']
    r11, f11=sheet(year,src11,11)
    r10, f10=sheet(year,src10,10)
    assert f10['sha256']==expected_t10[year]
    sources[year]={'table10':f10,'table11':f11,'r264SavedConnectorGitBlob':blobs[year]}
    direct={}; bins={}; names={}
    for area,row in total_rows(r11,year):
        assert row[12].value=='人口' and row[13].value=='千人'
        names[area]=row[11].value.strip()
        for i in range(14,32):
            key=(area,sexes[r11[6][i].value],labels[r11[7][i].value])
            assert key not in direct
            c=row[i]
            direct[key]=(c.value,c.coordinate)
    for area,row in total_rows(r10,year):
        assert row[13].value=='人口' and row[14].value=='千人'
        assert names[area]==row[11].value.strip()
        sex=sexes[row[12].value]
        assert (area,sex) not in bins
        bins[area,sex]={r10[6][i].value:(row[i].value,row[i].coordinate) for i in range(15,34)}
        # e-Stat age codes describe numeric bands; verify all labels and ranges rather than relying on column offsets.
        age_labels=['総数']+[f'{a}～{a+4}歳' for a in range(0,85,5)]+['85歳以上']
        assert list(bins[area,sex])==age_labels
    exp={(a,s,g) for a in areas for s in sexes.values() for g in groups}
    assert set(direct)==set(dest)==exp and len(bins)==141
    diffs=Counter(); outcome=Counter(); maximum=0
    for a,s,g in sorted(exp):
        key=(a,s,g)
        val,loc=direct[key]
        comp=cross_idx[year,a,s,g]
        cells=[bins[a,s][label] for label in groups[g][1]]
        numeric=type(val) is int and dest[key].isdigit() and all(type(v) is int for v,_ in cells)
        calc=sum(v for v,_ in cells) if numeric else None
        delta=calc-val if numeric else None
        same=(numeric and dest[key]==str(val) and comp['time_code']==code and comp['group_label']==groups[g][0]
              and comp['ref_table10']=='0003448237' and comp['ref_table11']=='0003448225'
              and comp['table11_direct']==val and comp['table10_age_values']==[v for v,_ in cells]
              and comp['table10_display_sum']==calc and comp['delta_thousands']==delta)
        status='match' if same else ('mismatch' if numeric else 'not_comparable')
        outcome[status]+=1
        if numeric:
            diffs[g]+=int(delta!=0)
            maximum=max(maximum,abs(delta))
        detail.append([year,a,s,g,loc,val,dest[key],cells,calc,delta,status])
    summaries[year]={'outcome':dict(outcome), 'display_rounding_differences_by_group':dict(diffs),
                     'nonzero_broad_group_differences':sum(v for g,v in diffs.items() if g!='000'),
                     'broad_groups_compared':705,'max_abs_difference_thousands':maximum}
assert len(detail)==1692
print(json.dumps({
 'checked_jst':datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(timespec='seconds'),
 'source_files':sources,'by_year':summaries,
 'rows_schema':['year','area','sex','age_group','table11_cell','table11_xlsx','saved_api_value',
                'table10_xlsx_value_and_cell','table10_display_sum','delta_thousands','status'],
 'rows':detail},ensure_ascii=False,indent=None))
