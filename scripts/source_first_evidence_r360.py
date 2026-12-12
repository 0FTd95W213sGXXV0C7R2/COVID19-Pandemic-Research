import csv,json,hashlib,re,subprocess
from pathlib import Path
from urllib.parse import urlsplit,unquote
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
PREFIX="/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/"
def verify(url,expected=None):
 u=urlsplit(url)
 if u.scheme!="https" or u.netloc!="github.com" or not u.path.startswith(PREFIX) or u.query or u.fragment:
  return {"status":"HOLD_URL"}
 tail=u.path[len(PREFIX):]; rev,sep,path=tail.partition("/")
 path=unquote(path)
 if not sep or not re.fullmatch(r"[0-9a-f]{40}",rev) or not path.startswith(("data/","docs/")) or any(x in ("",".","..") for x in path.split("/")) or any(ord(x)<32 for x in path):
  return {"status":"HOLD_UNPINNED_OR_PATH"}
 try:
  kind=subprocess.check_output(["git","cat-file","-t",rev],cwd=ROOT,stderr=subprocess.DEVNULL).strip()
  if kind!=b"commit":return {"status":"HOLD_NOT_COMMIT"}
  spec=rev+":"+path
  if subprocess.check_output(["git","cat-file","-t",spec],cwd=ROOT,stderr=subprocess.DEVNULL).strip()!=b"blob":return {"status":"HOLD_NOT_BLOB"}
  b=subprocess.check_output(["git","cat-file","blob",spec],cwd=ROOT,stderr=subprocess.DEVNULL)
 except subprocess.CalledProcessError:return {"status":"HOLD_MISSING"}
 h=hashlib.sha256(b).hexdigest()
 return {"status":"VERIFIED_BYTES" if expected==h else "HOLD_NO_EXPECTED_HASH" if expected is None else "HOLD_HASH_MISMATCH","sha256":h,"bytes":len(b),"commit":rev,"path":path}
def main():
 reg=ROOT/"data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
 rows=list(csv.DictReader(reg.open(encoding="utf-8-sig",newline="")))
 assert len(rows)==109
 results=[]
 for row in rows:
  links=[x.strip() for x in row["GitHub証拠リンク"].split("；") if x.strip()]
  results.append({"id":row["変数ID"],"evidence":[{"url":x,**verify(x)} for x in links],"decision":"HOLD_EVIDENCE"})
 rev=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
 url="https://github.com"+PREFIX+rev+"/data/audits/R356_JPSRE_MULTICHUNK_RECEIPT.json"
 b=(ROOT/"data/audits/R356_JPSRE_MULTICHUNK_RECEIPT.json").read_bytes()
 assert verify(url,hashlib.sha256(b).hexdigest())["status"]=="VERIFIED_BYTES"
 assert verify(url,"0"*64)["status"]=="HOLD_HASH_MISMATCH"
 assert verify(url)["status"]=="HOLD_NO_EXPECTED_HASH"
 assert verify(url.replace(rev,"main"))["status"]=="HOLD_UNPINNED_OR_PATH"
 assert verify(url+"-missing")["status"]=="HOLD_MISSING"
 assert verify(url.replace("github.com","example.com"))["status"]=="HOLD_URL"
 out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"items":results,"checks":6,"formal_adoption_mutated":False,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r360_evidence.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
