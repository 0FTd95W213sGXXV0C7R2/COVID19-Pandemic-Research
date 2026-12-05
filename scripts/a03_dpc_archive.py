"""Manual-only archive of previously verified official XLSX bytes."""
import argparse, hashlib, json, io, zipfile, urllib.request, urllib.parse, os, tempfile
from pathlib import Path
from datetime import datetime, timezone, timedelta

def publish(target, data):
    if target.exists():
        if target.read_bytes()!=data: raise ValueError("existing file differs: "+str(target))
        return
    fd, tmp=tempfile.mkstemp(dir=target.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        try: os.link(tmp,target)
        except FileExistsError:
            if target.read_bytes()!=data: raise ValueError("existing file differs")
    finally:
        os.unlink(tmp)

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
        target=out/name
        if target.exists():
            data=target.read_bytes()
        else:
            with urllib.request.urlopen(url,timeout=30) as response:
                final=urllib.parse.urlparse(response.geturl())
                if final.scheme!="https" or final.hostname!="www.mhlw.go.jp": raise ValueError("redirect")
                data=response.read(20_000_001)
        if len(data)>20_000_000: raise ValueError("size limit")
        digest=hashlib.sha256(data).hexdigest()
        if len(data)!=r["bytes"] or digest!=r["sha256"]: raise ValueError("source changed: "+name)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if "xl/workbook.xml" not in z.namelist() or z.testzip(): raise ValueError("invalid XLSX")
        target=out/name
        publish(target,data)
        if hashlib.sha256(target.read_bytes()).hexdigest()!=digest: raise ValueError("readback mismatch")
        results.append(dict(url=url,file=name,bytes=len(data),sha256=digest,recorded_jst=datetime.now(timezone(timedelta(hours=9))).isoformat()))
    manifest=out/"archive_manifest.json"
    if manifest.exists():
        old=json.loads(manifest.read_text(encoding="utf-8"))
        stable=lambda rows:[{k:v for k,v in r.items() if k!="recorded_jst"} for r in rows]
        if stable(old)!=stable(results): raise ValueError("existing manifest differs")
    else:
        publish(manifest,json.dumps(results,ensure_ascii=False,indent=2).encode("utf-8"))
if __name__=="__main__": main()
