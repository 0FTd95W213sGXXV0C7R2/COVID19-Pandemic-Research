import csv, hashlib, json, re, subprocess
from collections import Counter
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit
raw=Path("candidate.csv").read_bytes()
csvrows=list(csv.DictReader(raw.decode().splitlines()))
sources=list(dict.fromkeys(row["source_url"] for row in csvrows))
expected={}
pages=[]
symbols=[]
rate_disagreements=[]
for url in sources:
    u=urlsplit(url)
    assert u.hostname=="www.mhlw.go.jp"
    p=int(u.fragment.split("=")[1])
    f=Path(u.path).name
    t=subprocess.check_output(["pdftotext","-f",str(p),"-l",str(p),"-layout",f,"-"],text=True)
    mm,dd,mm2,dd2=map(int,re.search(r"新規陽性者数（(\d+)/(\d+)-(\d+)/(\d+)）",t).groups())
    start,end=[date(2022,m,d).isoformat() for m,d in [(mm,dd),(mm2,dd2)]]
    assert (date.fromisoformat(end)-date.fromisoformat(start)).days==6
    assert all(x in t for x in ["HER-SYS","10万人","７日間","（３回目接種済みを除く）","接種歴不明","ＶＲＳ"]) or all(x in t for x in ["HER-SYS","10万人","７日間","（３回目接種済みを除く）","接種歴不明","VRS"])
    pub=[]
    for a,line in re.findall(r"(?m)^[ ]*(\d+-\d+歳|90歳以上)[ ]+([^\n]+)",t):
        age=a.removesuffix("歳") if a!="90歳以上" else "90+"
        v=line.replace(",","").split()
        assert len(v)==(3 if age=="0-11" else 10), (url, age, v)
        pub.append(age)
        for i,status in enumerate(("unvaccinated","dose2_excluding_dose3","dose3","unknown")[:1 if age=="0-11" else 4]):
            vals=(v[i*3:i*3+3]+["",""])[:3]
            key=(start,end,age,status,url)
            assert key not in expected
            if "－" in vals:
                symbols.append({"coordinate":key,"original":vals})
            if vals[1].isdigit():
                calc=str((Decimal(vals[0])*100000/Decimal(vals[1])).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
                if calc!=vals[2]: rate_disagreements.append({"coordinate":key,"published":vals[2],"computed":calc})
            expected[key]=tuple("" if x=="－" else x for x in vals)
    assert pub==["0-11","12-19","20-29","30-39","40-49","50-59","60-64","65-69","70-79","80-89","90+"], (url,pub)
    pages.append({"url":url,"sha256_pdf":hashlib.sha256(Path(f).read_bytes()).hexdigest(),"start":start,"end":end,"published_candidate_rows":41})
keys=set()
mismatch=[]
counts=Counter()
for row in csvrows:
    k=tuple(row[x] for x in ("period_start","period_end","age","status","source_url"))
    assert k not in keys and row["analysis_status"]=="NOT_AUTHORIZED"
    keys.add(k)
    fields=("cases","population_end","published_rate_per_100k")
    vals=tuple(row[x] for x in fields)
    if vals!=expected.get(k): mismatch.append({"coordinate":k,"expected":expected.get(k),"found":vals})
    for name,x in zip(fields,vals): counts[name+("_numeric" if x else "_blank")]+=1
assert keys==expected.keys()
print(json.dumps({"candidate_sha256":hashlib.sha256(raw).hexdigest(),"rows":len(keys),"matches":len(keys)-len(mismatch),"mismatches":mismatch,"counts":counts,"original_dash_rows":symbols,"computed_rate_disagreements":rate_disagreements,"pages":pages},ensure_ascii=False))
