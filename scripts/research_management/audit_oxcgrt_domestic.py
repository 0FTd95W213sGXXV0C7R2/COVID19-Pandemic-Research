import csv, sys, json
from collections import defaultdict, Counter
from datetime import date, timedelta
from decimal import Decimal
def read(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def main():
    ox, domestic = map(read, sys.argv[1:3])
    expected = {(date(2020,1,1)+timedelta(days=i)).isoformat() for i in range(1096)}
    panel=defaultdict(dict)
    for r in domestic:
        d=r["date"]
        if d in expected:
            assert r["prefecture"] not in panel[d]
            panel[d][r["prefecture"]]=r
    assert set(panel)==expected
    prefectures=set(next(iter(panel.values())))
    assert len(prefectures)==47 and all(set(x)==prefectures for x in panel.values())
    assert len(ox)==1096 and all(len(r)==56 and r["CountryCode"]=="JPN" and r["Jurisdiction"]=="NAT_TOTAL" for r in ox)
    assert {date(int(r["Date"][:4]),int(r["Date"][4:6]),int(r["Date"][6:])).isoformat() for r in ox}==expected
    groups=defaultdict(list)
    for r in ox:
        d=date(int(r["Date"][:4]),int(r["Date"][4:6]),int(r["Date"][6:])).isoformat()
        values={x["designation_include_boundaries"] for x in panel[d].values()}
        k="emergency" if "emergency" in values else "priority" if "priority" in values else "none"
        groups[k].append(Decimal(r["StringencyIndex_Average"]))
    print(json.dumps({k:{"n":len(v),"sum":str(sum(v)),"min":str(min(v)),"max":str(max(v))} for k,v in groups.items()},indent=2))
    print(json.dumps({k:dict(Counter(r[k] for r in ox)) for k in ox[0] if k.startswith(("V1_","V2","V3_","V4_"))},indent=2))
if __name__=="__main__":
    main()
