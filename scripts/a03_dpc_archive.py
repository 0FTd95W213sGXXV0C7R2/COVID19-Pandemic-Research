"""Manual-only archive of previously verified official XLSX bytes."""
import argparse, hashlib, json, io, zipfile, urllib.request, urllib.parse
from pathlib import Path
from datetime import datetime, timezone, timedelta

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",default="data/metadata/A03_DPC_EPOINT_VERSION_MANIFEST_20261205.json")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    records=json.loads(Path(a.manifest).read_text(encoding="utf-8"))["records"]
    out=Path(a.output)
    out.mkdir(parents=True,exist_ok=True)
    results=[]
    for r in records:
        url=r["url"]
        parsed=urllib.parse.urlparse(url)
        if parsed.scheme!="https" or parsed.hostname!="www.mhlw.go.jp": raise ValueError(url)
        name=Path(parsed.path).name
        if not name.endswith(".xlsx"): raise ValueError(name)
        with urllib.request.urlopen(url,timeout=30) as response:
            if urllib.parse.urlparse(response.geturl()).hostname!="www.mhlw.go.jp": raise ValueError("redirect")
            data=response.read(20_000_001)
        digest=hashlib.sha256(data).hexdigest()
        if len(data)!=r["bytes"] or digest!=r["sha256"]: raise ValueError("source changed: "+name)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if "xl/workbook.xml" not in z.namelist() or z.testzip(): raise ValueError("invalid XLSX")
        target=out/name
        if target.exists() and target.read_bytes()!=data: raise ValueError("existing file differs")
        if not target.exists():
            with target.open("xb") as f: f.write(data)
        if hashlib.sha256(target.read_bytes()).hexdigest()!=digest: raise ValueError("readback mismatch")
        results.append(dict(url=url,file=name,bytes=len(data),sha256=digest,recorded_jst=datetime.now(timezone(timedelta(hours=9))).isoformat()))
    with (out/"archive_manifest.json").open("x",encoding="utf-8") as f:
        json.dump(results,f,ensure_ascii=False,indent=2)
if __name__=="__main__": main()
