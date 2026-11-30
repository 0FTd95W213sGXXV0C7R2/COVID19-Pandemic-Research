import subprocess, sys, hashlib, json, io, csv, zipfile
from pathlib import Path
from datetime import datetime, timezone, timedelta
from google.colab import drive, files
import requests
subprocess.check_call([sys.executable,"-m","pip","install","-q","xlrd==2.0.2","openpyxl"])
import xlrd, openpyxl
drive.mount("/content/drive")
root=Path("/content/drive/MyDrive/COVID19-Research")
stamp=datetime.now(timezone(timedelta(hours=9)))
out=root/("batch_"+stamp.strftime("%Y%m%d_%H%M%S"))
out.mkdir(parents=True)
sources={
"adjusted_amount.xls":("https://www.stat.go.jp/data/kakei/longtime/zuhyou/disc-adj-v.xls","8d4bcc3e07f72482f1a22ec64e9a2b0bb9ae74c2561de74dcf020a74f4f3b034"),
"adjusted_growth.xls":("https://www.stat.go.jp/data/kakei/longtime/zuhyou/disc-adj.xls","52c860a42f7eff50f288de70a7ac636d3dc25205bd25ef0a9f60eb15e42a7865"),
"labor_1_a_1.xls":("https://www.e-stat.go.jp/stat-search/file-download?fileKind=0&statInfId=000031831358",None)}
report={"recorded_jst":stamp.isoformat(),"files":{}}
for name,(url,expected) in sources.items():
    entry={"url":url}; report["files"][name]=entry
    try:
        old=list(root.rglob(name)) if expected else []
        matches=[p for p in old if hashlib.sha256(p.read_bytes()).hexdigest()==expected]
        if matches: raw=matches[0].read_bytes()
        else:
            r=requests.get(url,timeout=90); r.raise_for_status(); raw=r.content
        sha=hashlib.sha256(raw).hexdigest()
        entry.update(sha256=sha,bytes=len(raw))
        if expected and sha!=expected: raise ValueError("Original hash mismatch")
        if raw.startswith(bytes.fromhex("D0CF11E0A1B11AE1")):
            book=xlrd.open_workbook(file_contents=raw)
            def sheet_rows():
                for s in book.sheets():
                    yield s.name, ((i+1,j+1,s.cell_type(i,j),s.cell_value(i,j)) for i in range(s.nrows) for j in range(s.ncols))
        elif raw.startswith(b"PK"):
            book=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=False)
            def sheet_rows():
                for s in book:
                    yield s.title, ((i,j,c.data_type,c.value) for i,row in enumerate(s.iter_rows(),1) for j,c in enumerate(row,1))
        else: raise ValueError("Not an Excel workbook")
        (out/name).write_bytes(raw)
        entry["sheets"]=[]
        for k,(title,rows) in enumerate(sheet_rows()):
            dest=out/f"{Path(name).stem}_{k:02d}.csv"
            n=0
            with dest.open("w",encoding="utf-8",newline="") as f:
                w=csv.writer(f); w.writerow(["row","column","cell_type","value"])
                for i,j,t,v in rows:
                    if v is None or v=="": continue
                    w.writerow([i,j,t,v]); n+=1
            entry["sheets"].append({"name":title,"nonempty_cells":n,"file":dest.name,"sha256":hashlib.sha256(dest.read_bytes()).hexdigest()})
        entry["status"]="extracted_not_adopted"
    except Exception as e: entry.update(status="failed",error=str(e))
(out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
archive=out.with_suffix(".zip")
with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
    for p in out.iterdir(): z.write(p,p.name)
print(json.dumps(report,ensure_ascii=False,indent=2))
files.download(str(archive))
