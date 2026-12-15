import collections, hashlib, json, pathlib, re, sys
import openpyxl
from openpyxl.utils import get_column_letter as col

ROOT = pathlib.Path(sys.argv[1])
MANIFEST = {
 '2016-2020': ('000032166848', 'be2b2d1ff329794a6b8ff2ed3e3f6484b5acaaf47472ec3e68c52a11c9ba0c54', range(2017,2021)),
 '2021': ('000032191051', '4617cf8741c162cc6daa3a70e386c64fa6e4029d36a1e2c559314b781c7b98c5', [2021]),
 '2022': ('000040045496', '93426c1081e3b4fb6768e8c0dc4b0c646d7eb007a31dc49089b896e0d9674a32', [2022]),
 '2023': ('000040166082', 'da6266f78f72b807fbf0ba82e6e2bdf517b7f49ecf98d7fddc15893fcf6795fe', [2023]),
 '2024': ('000040268918', '01eb89479ecfe24b072c6bd5e93a3d34efbb1bc7c1f7cba1aba0fe1ad9d14c53', [2024]),
}
SEX=('男女計','男','女')
AGES=['総数'] + [f'{i*5}～{i*5+4}歳' for i in range(17)] + ['85歳以上']
BASE=['時間軸コード','時点','人口区分','都道府県コード','地域','性別','区分','単位']
CODES=[f'{i:02}000' for i in range(1,48)]
dimensions=BASE+AGES
ref={}
editions={}
for name,(fileid,digest,years) in MANIFEST.items():
 path=ROOT/f'{name}.xlsx'
 if not path.exists():
  path=ROOT/'data/raw/a05/estat'/f'{fileid}_fileKind0.xlsx'
 assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
 w=openpyxl.load_workbook(path,read_only=True,data_only=True,keep_links=False)
 assert w.sheetnames==['第10表']
 rows=w['第10表'].iter_rows(values_only=True)
 found=[(i,r) for i in range(1,8) if (r:=next(rows)) and '時点' in r]
 assert len(found)==1
 header,columns=found[0]
 pos={k:columns.index(k) for k in dimensions}
 assert all(columns.count(k)==1 for k in dimensions)
 keys=set()
 weird=collections.Counter()
 counts=collections.Counter()
 for values in w['第10表'].iter_rows(min_row=header+1,values_only=True):
  y=re.fullmatch(r'(20\d\d)年10月1日現在',str(values[pos['時点']]))
  area=values[pos['都道府県コード']]
  if not y or int(y[1]) not in years or area not in CODES or values[pos['人口区分']]!='総人口' or values[pos['区分']]!='人口':
   continue
  place=values[pos['地域']].strip()
  assert ref.setdefault(area,place)==place
  assert str(values[pos['時間軸コード']])==y[1]+'001010'
  sex=values[pos['性別']]
  assert sex in SEX and values[pos['単位']]=='千人'
  coord=(int(y[1]),area,sex)
  assert coord not in keys
  keys.add(coord)
  counts[y[1]]+=len(AGES)
  for age in AGES:
   x=values[pos[age]]
   if type(x) is not int:
    weird['blank' if x is None else 'nonnumeric']+=1
 assert keys=={(y,a,s) for y in years for a in CODES for s in SEX}
 editions[name]={'id':fileid,'sha256':digest,'headerRow':header,'columns':{k:col(pos[k]+1) for k in dimensions},'cellsByYear':dict(counts),'nonNumeric':dict(weird)}
 assert not weird
print(json.dumps({'scope':'total population only, prefecture (national excluded), 3 sexes x 19 age categories, 2017–2024 October 1, published thousand persons','structureCells':sum(sum(x['cellsByYear'].values()) for x in editions.values()),'editions':editions,'prefectureNames':ref,'numericalCrossChecks':0},ensure_ascii=False,indent=2))
