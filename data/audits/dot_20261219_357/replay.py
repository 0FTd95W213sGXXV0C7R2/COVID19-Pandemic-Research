import csv, re, json, hashlib, datetime as dt
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
from html.parser import HTMLParser
from openpyxl import load_workbook

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.href=None; self.label=''; self.last=None; self.dates={}
    def handle_starttag(self, tag, attrs):
        if tag=='a': self.href=dict(attrs).get('href'); self.label=''
    def handle_data(self, data):
        if self.href: self.label+=data
    def handle_endtag(self, tag):
        if tag!='a' or not self.href: return
        m=re.search(r'(2022)年\s*(\d+)月\s*(\d+)日更新',self.label)
        if m and self.href.endswith('.pdf'): self.last=dt.date(*map(int,m.groups())).isoformat()
        if self.href.endswith('.xlsx') and self.last: self.dates[self.href.rsplit('/',1)[-1]]=self.last
        self.href=None

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
ix=Links(); ix.feed(Path('index.html').read_text(encoding='utf-8'))
rows=list(csv.DictReader(open('candidate.csv',encoding='utf-8',newline='')))
groups=defaultdict(list)
for r in rows: groups[r['source_url']].append(r)
issues=[]; books=[]; diffmax=Decimal(0); matches=0; over=0; raw_equal=0
assert len(groups)==27 and len(rows)==1269
assert len({(r['week_end'],r['prefecture_code']) for r in rows})==len(rows)
names=[]
for url, recorded in sorted(groups.items()):
    p=Path(url.rsplit('/',1)[-1]); dig=sha(p)
    w=load_workbook(p,data_only=True); s=w['Sheet1']
    assert '陽性者数・検査件数比' in s['M4'].value and '％' in s['M8'].value
    m=re.fullmatch(r'\s*[~～〜]\s*(\d+)/(\d+)\s*\(1W\)\s*',s['M7'].value,re.I)
    assert m,(p,s['M7'].value)
    end=dt.date(2022,*map(int,m.groups())); start=end-dt.timedelta(days=6)
    assert end.weekday()==6 and len(recorded)==47
    actual={s[f'B{i}'].value:s[f'M{i}'] for i in range(9,56)}
    assert len(actual)==47 and all(v.number_format.endswith('%') for v in actual.values())
    if not names: names=list(actual)
    assert names==list(actual)
    for r in recorded:
        name=r['prefecture_name']; cell=actual[name]
        raw=Decimal(str(cell.value)); v=Decimal(r['published_case_test_ratio_fraction'])
        diff=abs(raw-v); diffmax=max(diffmax,diff); over+=int(raw>1); raw_equal+=int(not diff)
        checks=[dig==r['source_sha256'],ix.dates[p.name]==r['publication_date'],
          end.isoformat()==r['week_end'],start.isoformat()==r['week_start'],
          names.index(name)+1==int(r['prefecture_code']),diff<=Decimal('1e-15'),
          r['analysis_permission']=='NOT_AUTHORIZED']
        if all(checks): matches+=1
        else: issues.append({'file':p.name,'cell':cell.coordinate,'checks':checks})
    books.append({'source_url':url,'bytes':p.stat().st_size,'sha256':dig,
     'publication_date':ix.dates[p.name],'ratio_date_cell':'Sheet1!M7',
     'ratio_header':s['M7'].value,'case_header':str(s['I7'].value),'ratio_week_end':end.isoformat(),
     'first_ratio_row':9,'last_ratio_row':55,'notes':{
       c.coordinate:c.value for row in s.iter_rows(min_row=56)
       for c in row if isinstance(c.value,str) and
       (('抗原' in c.value) or ('陽性率' in c.value) or ('陽性者数・検査件数比' in c.value) or ('HER-SYS' in c.value))}})
print(json.dumps(dict(N=len(rows),k=len(rows),matched=matches,different=len(issues),indeterminate=0,
    issues=issues,exact_numeric=raw_equal,max_delta=str(diffmax),above_one=over,books=books,
    index_sha256=sha(Path('index.html')),candidate_sha256=sha(Path('candidate.csv'))),ensure_ascii=False,indent=2))
