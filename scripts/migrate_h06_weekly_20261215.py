import csv, pathlib, json, datetime as dt, re, hashlib, collections, openpyxl
D=pathlib.Path("data/analysis_items")
R=pathlib.Path("data/raw/h06/weekly_2024_annual")
m=json.loads((R/"manifest.json").read_text())
f=next(x for x in m["files"] if x["table"]=="22-3")
p=pathlib.Path(f["path"]);assert hashlib.sha256(p.read_bytes()).hexdigest()==f["sha256"]
w=openpyxl.load_workbook(p,data_only=True)
stamp=dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat()
audit={}
pending={}
for id,sheet,kind in [("H06-1","インフルエンザ","インフルエンザ定点"),("H06-2","ＲＳウイルス感染症","小児科定点")]:
    s=w[sheet];path=D/(id+".csv")
    with path.open(encoding="utf-8-sig",newline="") as h: rows=list(csv.reader(h))
    old=[r for r in rows[1:] if r[4]!="週次"]
    assert len(old)==24
    annual={int(r[3][:4]):float(r[8]) for r in old if r[9]=="件" and r[8]}
    new=[];checks=[]
    for y in range(2017,2025):
        c=3+6*(y-1999)
        assert str(s.cell(5,c).value).startswith(str(y)),(y,s.cell(5,c).value)
        assert "報告数" in str(s.cell(6,c).value) and "定点当たり" in str(s.cell(6,c+3).value)
        n=dt.date(y,12,28).isocalendar().week
        total=0
        for week in range(1,n+1):
            row=8+week
            assert re.match(str(week)+r"週",str(s.cell(row,2).value)),(y,week,s.cell(row,2).value)
            vals=[s.cell(row,c+i).value for i in range(6)]
            assert all(isinstance(v,(int,float)) for v in vals[:3]),(y,week,vals)
            assert vals[0]==vals[1]+vals[2]
            total+=vals[0]
            a=dt.date.fromisocalendar(y,week,1);b=a+dt.timedelta(days=6)
            for i,v in enumerate(vals):
                cell=s.cell(row,c+i)
                numeric=isinstance(v,(int,float))
                new.append([id,"週別報告数" if i<3 else "週別定点当たり報告数","疫学",f"{a}/{b}","週次","全国","JPN",kind+";"+["total","male","female"][i%3],str(v) if numeric else "","件" if i<3 else "件/定点","",f["url"],sheet+"!"+cell.coordinate,"HOLD（週次原表移植・正式QA未照合）",f"疫学年週={y}-W{week:02d}。定点報告であり全感染者数ではない。年次と重複加算禁止。"+("原表非数値="+str(v) if not numeric else ""),stamp])
        orig=s.cell(8,c).value
        assert total==orig,(id,y,total,orig)
        checks.append({"year":y,"weeks":n,"weekly_sum":total,"workbook_annual":orig,"existing_annual":annual.get(y),"existing_match":total==annual.get(y)})
    assert len({(r[3],r[7],r[9]) for r in new})==len(new)
    pending[path]=[rows[0]]+old+new
    audit[id]={"added":len(new),"numeric":sum(bool(r[8]) for r in new),"missing":sum(not r[8] for r in new),"annual_checks":checks}
for path,rows in pending.items():
    with path.open("w",encoding="utf-8",newline="") as h:csv.writer(h).writerows(rows)
(D/"H06_weekly_migration_audit_20261215.json").write_text(json.dumps({"recorded_at_jst":stamp,"source_sha256":f["sha256"],"items":audit,"scope":"national 2017–2024; ISO week mapping provisional pending official calendar confirmation; no prefecture extraction"},ensure_ascii=False,indent=2))
