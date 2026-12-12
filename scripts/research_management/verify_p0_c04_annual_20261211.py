import csv,json,hashlib
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import Counter,defaultdict
audit=Path('data/audits')
labels=['農・林・漁・鉱業','建設業','製造業','卸売業','小売業','金融・保険業','不動産業','運輸業','情報通信業','サービス業他']
visual={
 2017:(2017,'当年',[64,1579,1041,1268,1117,44,279,240,339,2434],8405),
 2018:(2018,'当年',[64,1431,1014,1216,1132,34,257,238,337,2512],8235),
 2019:(2019,'当年',[86,1444,1024,1143,1230,24,251,254,358,2569],8383),
 2020:(2021,'前年',[109,1247,915,1065,1054,30,251,227,279,2596],7773),
 2021:(2021,'当年',[55,1065,664,806,730,23,235,239,206,2007],6030),
}
old='data/curated/research_candidates/CODEX_C04_TSR_CALENDAR_BRIDGE_HOLD_20261211.csv'
new='data/curated/research_candidates/CODEX_C04_4_TSR_2022_2024_RECONCILED_HOLD_20261211.csv'
counts=defaultdict(Counter)
coordinates=set()
for source,field in [(old,'count_candidate'),(new,'count_raw')]:
 for item in csv.DictReader(open(source)):
  key=(item['period'],item['industry'])
  assert key not in coordinates
  coordinates.add(key)
  counts[int(item['period'][:4])][item['industry']]+=int(item[field])
assert len(coordinates)==960
assert {p for p,_ in coordinates}=={f'{y}-{m:02}' for y in range(2017,2025) for m in range(1,13)}
checks=[]
for y,(image,col,values,total) in visual.items():
 raw=Path(f'data/raw/c04/tsr/audit-20261209/{image}.jpg')
 expected=dict(zip(labels,values))
 assert total==sum(values) and expected==counts[y]
 checks.append(dict(year=y,image=str(raw),image_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),column=col,values=expected,total=total))
for y,n in [(2022,27),(2023,23),(2024,25)]:
 p,=audit.glob(f'DOT-AUD-20261211-{n}_C04_4_*RESULT.json')
 ref=json.loads(p.read_text())['annual']
 expected={r['industry']:r['annualPublished'] for r in ref['byIndustry']}
 assert expected==counts[y] and sum(expected.values())==ref['total']
 checks.append(dict(year=y,reused_audit=str(p),values=expected,total=ref['total']))
dot,=audit.glob('DOT-AUD-20261211-28_C04_4_*RESULT.json')
assert json.loads(dot.read_text())['multiYearMonthlyIndustryScope']['verified']==960
out=audit/'CODEX_P0_C04_4_SEVEN_CONDITIONS_20261211.json'
now=datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(timespec='seconds')
payload=dict(recorded_at_jst=now,item='C04-4',monthly_candidates=[old,new],monthly_coordinate_count=960,monthly_independent_scope=str(dot),
 annual_publisher_comparisons=checks,annual_coordinates=80,new_audit_annual_industry_cells=50,
 scope='全国、東京商工リサーチ、負債総額1000万円以上の企業倒産、2017～2024暦年・暦月、10公表産業',
 conditions={
 '1':'台帳の取得範囲、統合ID、来歴、確認日時を記入。', '2':'要求範囲2017–2024の96月×10分類と8暦年×10分類。',
 '3':'月次・暦年、件、全国、TSR10産業を維持。', '4':'TSR原表画像と一次公表監査へ紐付く。2019-04製造業は記事本文ではなく原表83を使用。',
 '5':'元取得・独立確認日時をDot監査・R241入力・台帳で保存。', '6':'GitHub証拠リンクを台帳から追跡可。',
 '7':'候補CSVと保存画像を読み、旧年50セルと年次合計を直接照合、新年30セルはDot証拠を再利用。'},
 caveats=['2019年4月製造業の本文76と月次原表83の差を保持。採用した値は原表83。','TSR公開分類の範囲限定。別調査・年度・休廃業へ転用不可。'],
 item_qa='PASS',formal_adoption='HOLD',analysis='STOPPED')
out.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
print(out, now)
