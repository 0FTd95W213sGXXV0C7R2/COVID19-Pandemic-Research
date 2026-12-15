import csv,pathlib,json,datetime as dt,hashlib,math,unicodedata,openpyxl
D=pathlib.Path("data/analysis_items")
m=json.loads(pathlib.Path("data/raw/h06/weekly_2024_annual/manifest.json").read_text())
files={f["table"]:f for f in m["files"]}
w={}
for t in ["8-1","8-2","14-1"]:
    f=files[t];p=pathlib.Path(f["path"]);assert hashlib.sha256(p.read_bytes()).hexdigest()==f["sha256"];w[t]=openpyxl.load_workbook(p,data_only=True)
stamp=dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat()
names="北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()
audit={};pending={}
for id,col,disease,kind in [("H06-1",3,"インフルエンザ","インフルエンザ COVID-19定点"),("H06-2",9,"ＲＳウイルス感染症","小児科定点")]:
    path=D/(id+".csv")
    with path.open(encoding="utf-8-sig",newline="") as h:rows=list(csv.reader(h))
    old=[r for r in rows[1:] if not(r[4]=="週次" and r[5]=="都道府県")]
    nats={(r[3],r[7].split(";")[-1],r[9]):float(r[8]) for r in old if r[4]=="週次" and r[5]=="全国" and r[8]}
    new=[];checks=0;ratechecks=0;denchecks=0
    den=w["14-1"][kind]
    for week in range(1,53):
        a=dt.date.fromisocalendar(2024,week,1);b=a+dt.timedelta(days=6);period=f"{a}/{b}"
        ss=[next(s for s in w[t] if unicodedata.normalize("NFKC",s.title)==str(week)+"週") for t in ["8-1","8-2"]]
        assert all(disease in str(s.cell(5,col).value) for s in ss)
        assert str(week)+"週" in unicodedata.normalize("NFKC",str(den.cell(5,week+3).value))
        for i in range(3):
            assert sum(ss[0].cell(r,col+i).value for r in range(8,55))==ss[0].cell(7,col+i).value
            for s,unit in zip(ss,["件","件/定点"]):
                assert math.isclose(s.cell(7,col+i).value,nats[(period,["total","male","female"][i],unit)],rel_tol=1e-10,abs_tol=1e-10)
                checks+=1
        assert sum(den.cell(r,week+3).value for r in range(7,54))==den.cell(6,week+3).value
        denchecks+=1
        for k,name in enumerate(names):
            r=k+8;dr=k+7
            assert all(str(s.cell(r,2).value).startswith(name) for s in ss)
            assert str(den.cell(dr,2).value).startswith(name)
            dc=den.cell(dr,week+3);n=dc.value
            assert isinstance(n,(int,float)) and n>0
            def add(ind,attr,v,unit,denom,t,s,cell):
                new.append([id,ind,"疫学",period,"週次","都道府県",f"{k+1:02d}",name+";"+attr,str(v),unit,str(denom),files[t]["url"],s.title+"!"+cell.coordinate,"HOLD（地域週次移植・正式QA未照合）","定点報告。疫学週日付はISO暫定。地域コードは都道府県順序と名称照合。全国値との重複加算禁止。",stamp])
            for i,sex in enumerate(["total","male","female"]):
                c=ss[0].cell(r,col+i);v=ss[1].cell(r,col+i)
                assert math.isclose(c.value/n,v.value,rel_tol=1e-10,abs_tol=1e-10)
                ratechecks+=1
                add("週別報告数",sex,c.value,"件","","8-1",ss[0],c)
                add("週別定点当たり報告数",sex,v.value,"件/定点",n,"8-2",ss[1],v)
            add("週別定点数","total",n,"施設","","14-1",den,dc)
    assert len(new)==17108
    assert len({(r[3],r[6],r[7],r[9]) for r in new})==len(new)
    pending[path]=[rows[0]]+old+new
    audit[id]={"added":len(new),"national_cross_table_checks":checks,"rate_denominator_checks":ratechecks,"sentinel_sum_checks":denchecks}
for p,rows in pending.items():
    with p.open("w",encoding="utf-8",newline="") as h:csv.writer(h).writerows(rows)
(D/"H06_prefecture_weekly_audit_20261215.json").write_text(json.dumps({"recorded_at_jst":stamp,"items":audit,"source_hashes":{t:files[t]["sha256"] for t in w},"scope":"2024 only; ISO date mapping provisional"},ensure_ascii=False,indent=2))
