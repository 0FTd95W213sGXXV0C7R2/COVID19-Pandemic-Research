import csv,hashlib,json,pathlib,re
from decimal import Decimal
b=pathlib.Path('official.csv').read_bytes()
h=hashlib.sha256(b).hexdigest()
assert h=='06f266e35f24e4400e2565713bdbb613fc61680832324c004d237e3e9920f63b'
rs=list(csv.reader(b.decode('cp932').splitlines()))
assert rs[0][:2]==['2025(令和7)年','国民生活基礎調査'] and '第２０７表' in rs[1][0]
assert 'ＯＥＣＤ' in rs[2][0] and all(x in rs[3][0] for x in ('18歳以上','17歳以下','65歳未満'))
assert '等価可処分所得金額不詳' in rs[4][0] and '令和３年からは、新基準' in rs[9][0]
assert all(x in rs[8][0] for x in ('自動車重量税','企業年金','仕送り額'))
assert rs[10][15]=='2024(令和6)年' and rs[10][14]=='2021(令和3)年'
assert tuple(rs[11][12:14])==('(旧基準)','(新基準)')
assert '％' in rs[12][0] and '名目値' in rs[17][0] and '万円' in rs[17][0]
assert all(x in rs[20][0] for x in ('実質値','昭和60年基準','万円'))
spec=[('10',13,'%', '相対的貧困率'),('20',14,'%', '子ども'),('30',15,'%', '子どもがいる現役世帯'),('40',16,'%', '大人が一人'),('50',17,'%', '大人が二人以上'),('60',19,'万円', '中央値'),('70',20,'万円', '貧困線'),('80',22,'万円', '中央値'),('90',23,'万円', '貧困線')]
with open('candidate.csv',encoding='utf8') as f:
 rows=[r for r in csv.DictReader(f) if r['income_year']=='2024']
assert sorted(r['indicator_code'] for r in rows)==[i[0] for i in spec]
ev=[]
for code,row,unit,label in spec:
 c=next(r for r in rows if r['indicator_code']==code)
 name,v=rs[row-1][0],rs[row-1][15]
 assert name.strip().startswith(label)
 assert c['basis']=='new' and c['unit']==unit and c['source_row']==str(row) and c['source_column']=='16' and c['stat_inf_id']=='000040474889' and c['original_sha256']==h
 assert re.fullmatch(r'[0-9]+(?:\.[0-9])?',v)
 ev.append(dict(code=code,row=row,column=16,label=name,unit=unit,price_basis='nominal' if code in ['60','70'] else ('real_1985' if code in ['80','90'] else None),candidate=c['value'],official=v,match=Decimal(c['value'])==Decimal(v),lexical=c['value']==v))
print(json.dumps(ev,ensure_ascii=False,indent=2))
