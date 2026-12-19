import csv,hashlib,re,subprocess,sys
from decimal import Decimal as D
from pathlib import Path
pdf, candidate=map(Path,sys.argv[1:])
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=="c5c9e9d97fe977f4b41a95087b27635d4cafe80d0f9fbb76af08d35f9121dc42"
def page(n):
    return subprocess.check_output(["pdftotext","-layout","-f",str(n),"-l",str(n),str(pdf),"-"],text=True).replace(",","")
def line(t,key):
    return next(l for l in t.splitlines() if l.lstrip().startswith(key))
p2,p3,p4,p5=map(page, range(2,6))
assert "2021年６月１日～2021年６月30日" in p2
assert "ワクチン接種歴不明の3172人を除く" in p3 and "初回入力月" in p3
ref={}
detail={}
for key,label in [("0-64","65歳未満"),("65+","65歳以上"),("all","全年齢")]:
    vals=re.findall(r"[\d.]+%?",line(p4,label)[len(label):])
    cases=int(vals[0]); deaths=int(vals[2] if key!="all" else vals[1])
    detail[key]=next(reversed([v[:-1] for v in vals if v.endswith("%")]))
    ref[key,"all"]=(cases,deaths,{"0-64":"0.076","65+":"4","all":""}[key])
assert "6931人中282人(４％)" in p2 and "45812人中35人(0.076％)" in p2
for key,label in [("0-64","65歳未満"),("65+","65歳以上"),("all","全年齢")]:
    for dose,(rate,death,case) in enumerate(re.findall(r"([\d.]+)%\s+(\d+)/(\d+)",line(p5,label))):
        ref[key,str(dose)]=(int(case),int(death),rate)
rows=list(csv.DictReader(candidate.open(encoding="utf-8")))
assert len(rows)==6
assert len({(r["age_group"],r["dose_status"]) for r in rows})==6
for r in rows:
    assert (r["period_start"],r["period_end"],r["analysis_status"])==("2021-06-01","2021-06-30","NOT_AUTHORIZED")
    assert (int(r["positive_cases"]),int(r["deaths"]),r["published_cfr_percent"])==ref[r["age_group"],r["dose_status"]]
res={g:tuple(ref[g,"all"][i]-sum(ref[g,str(d)][i] for d in range(3)) for i in range(2)) for g in ("0-64","65+","all")}
assert res=={"0-64":(2597,4),"65+":(575,23),"all":(3172,27)}
assert all(sum(res[g][i] for g in ("0-64","65+"))==res["all"][i] for i in range(2))
arith=[]
for l in p4.splitlines():
    m=re.match(r"^\s*(\S+)\s+(\d+)\s+[\d.]+%\s+(\d+)\s+[\d.]+%\s+([\d.]+)%",l)
    if m:
        label,c,d,p=m.groups()
        calc=D(d)/D(c)*100
        if abs(calc-D(p))>D(10)**D(-len(p.partition(".")[2]))/2:
            arith.append((label,int(c),int(d),p,str(round(calc,6))))
assert len(arith)==2,arith
print("6/6 rows; 12 counts + 5 rates; p4 detail",detail,"residual",res,"source p4 arithmetic",arith)
print("candidate SHA256",hashlib.sha256(candidate.read_bytes()).hexdigest())
