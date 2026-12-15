import pathlib,json,hashlib,datetime,openpyxl
D=pathlib.Path("data/raw/h06/weekly_2024_annual")
m=json.loads((D/"manifest.json").read_text())
out=[]
for f in m["files"]:
    p=pathlib.Path(f["path"])
    assert hashlib.sha256(p.read_bytes()).hexdigest()==f["sha256"]
    if p.suffix==".xlsx":
        w=openpyxl.load_workbook(p,read_only=False,data_only=True)
        sheets=[{"name":s.title,"rows":s.max_row,"columns":s.max_column,"merged_ranges":[str(x) for x in s.merged_cells.ranges][:100],"preview":[[str(c.value) if c.value is not None else None for c in row] for row in s.iter_rows(max_row=min(15,s.max_row),max_col=min(25,s.max_column))]} for s in w]
    else:
        import xlrd
        w=xlrd.open_workbook(p)
        sheets=[{"name":s.name,"rows":s.nrows,"columns":s.ncols,"preview":[s.row_values(i)[:25] for i in range(min(15,s.nrows))]} for s in w.sheets()]
    out.append({"table":f["table"],"sha256":f["sha256"],"sheets":sheets})
pathlib.Path("data/analysis_items/H06_weekly_structure_audit_20261215.json").write_text(json.dumps({"recorded_at_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"files":out},ensure_ascii=False,indent=2,default=str))
