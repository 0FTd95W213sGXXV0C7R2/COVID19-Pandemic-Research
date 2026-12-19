import sys, subprocess, re, hashlib, json
from pathlib import Path
names={'滋賀県':'25','奈良県':'29','和歌山県':'30','鳥取県':'31','徳島県':'36'}
config={
'146':(12,'e31374d0bce505a0c72e39a0d55ffcfc623bc4eda01d0cfb248d8f6e924a7643', [('2022-08-29','2022-08-30','2022-09-05',0),('2022-09-12','2022-09-13','2022-09-19',2)]),
'147':(10,'ae9bd91b59dc3ad2d370c7a55300fb61f98a94211a7e4cd3590e6e8051b86f8a', [('2022-09-19','2022-09-20','2022-09-26',0)])
}
out=[]
for doc,(page,sha,periods) in config.items():
    pdf=Path(sys.argv[1])/(doc+'.pdf')
    assert hashlib.sha256(pdf.read_bytes()).hexdigest()==sha
    t=subprocess.check_output(['pdftotext','-f',str(page),'-l',str(page),'-layout',str(pdf),'-'],text=True)
    if doc=='146':
        for header in ('8/30～9/5','9/13～9/19'):assert header in t
    else:
        assert '9/20～9/26' in t
    for name,code in names.items():
        prefix=r'^\s*'+r'\s*'.join(name)+r'\s+'
        line=next(l for l in t.splitlines() if re.match(prefix,l))
        rest=re.sub(prefix,'',line)
        rest=re.sub(r'\[[^\]]+\]','',rest)
        tokens=re.findall(r'[\d,]+件/日|[―ー－]',rest)
        assert len(tokens)==9,(doc,name,tokens)
        for target,start,end,pos in periods:
            v=[None if not z.endswith('件/日') else int(z[:-3].replace(',','')) for z in tokens[pos*3:pos*3+3]]
            if doc=='146': pcr,ag,total=v
            else:total,pcr,ag=v
            out.append(dict(prefecture=name,code=code,target_week=target,source_start=start,source_end=end,unit='件/日',total=total,pcr=pcr,antigen=ag,document=doc,page=page))
assert len(out)==15
print(json.dumps(out,ensure_ascii=False))
