"""Structural preparation only. Run from repository root. No statistical analysis."""
import csv
from pathlib import Path
from datetime import date
STAMP = "2026-12-17T18:20:05.895+09:00"
SOURCE = "https://www.mhlw.go.jp/content/001243481.csv"
RAW = Path("data/raw/vrs/001243481_20240331.csv")
DIR = Path("data/analysis_unified/rh10/collection_v1/E00-13_daily_vrs_20240331")
EPI = Path("data/analysis_ready/H01_EPI_DAILY_STRUCTURAL_JOIN_20261217.csv")
POL = Path("data/analysis_unified/rh10/collection_v1/P01-2.csv")
def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))
def write(path, rows, quoting=csv.QUOTE_MINIMAL):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, quoting=quoting).writerows(rows)
raw=read(RAW); h=raw[0]; a=raw[1:]
dates=[date(*map(int,r[0].split("/"))).isoformat() for r in a]
assert len(a)==1085 and len(set(dates))==len(a)
assert all(len(r)==15 and all(x.isdigit() for x in r[1:]) for r in a)
assert all((date.fromisoformat(y)-date.fromisoformat(x)).days==1 for x,y in zip(dates,dates[1:]))
p=read(POL); ph=p[0]; assert len(ph)==27
for dose in range(1,8):
    rows=[ph]
    for i,r in enumerate(a):
        for j in (dose,dose+7):
            rows.append(["E00-13",f"VRS20240331:{dose}:{'alive' if j>7 else 'all'}","接種回数","政策",dates[i],dates[i],"day","calendar","national","00000","all","all","general" if dose<=2 else "all",h[j],r[j],"回","","","","VRS20240331","001243481",SOURCE,f"row {i+2}","PROVISIONAL","NOT_AUTHORIZED","snapshot 2024-03-31",STAMP])
            assert rows[-1][14]==r[j] and len(rows[-1])==27
    write(DIR/f"dose_{dose}.csv",rows)
e=read(EPI); eh=e[0]
policy=[r for r in p[1:] if r[9]=="00000" and r[6]=="day" and "StringencyIndex_Average" in r[13]]
pm={r[4]:r for r in policy}; assert len(pm)==len(policy)
vm={d:(i,r) for i,(d,r) in enumerate(zip(dates,a))}
head=eh+h[1:]+["vrs_source_row","vrs_snapshot_date","policy_stringency_index","policy_source_locator","policy_definition_version","policy_missing_reason","join_recorded_jst"]
rows=[head]; strict=[head]
for r in e[1:]:
    if r[1]!="00000" or r[0] not in vm: continue
    i,v=vm[r[0]]; pol=pm.get(r[0])
    row=r+v[1:]+[str(i+2),"2024-03-31",pol[14] if pol else "",pol[22] if pol else "",pol[19] if pol else "","" if pol else "outside_observed_policy_period",STAMP]
    rows.append(row)
    if pol: strict.append(row)
assert len(rows)==758 and len(strict)==630
write(Path("data/analysis_ready/H01_VRS_EPI_DAILY_STRUCTURAL_JOIN_20261217.csv"),rows,csv.QUOTE_ALL)
write(Path("data/analysis_ready/H01_VRS_EPI_POLICY_DAILY_STRUCTURAL_JOIN_20261217.csv"),strict,csv.QUOTE_ALL)
