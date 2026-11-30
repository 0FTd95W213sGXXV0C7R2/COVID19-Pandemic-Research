import os,json,requests,hashlib,datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path("artifacts/workforce-raw");root.mkdir(parents=True,exist_ok=True)
app=os.environ["ESTAT_APP_ID"]
ids=["0004026841","0003448418","0004001660","0004012968","0004026268"]
def acquire(sid):
 out={"id":sid,"source":"https://www.e-stat.go.jp/dbview?sid="+sid,"files":[]}
 try:
  start=1
  while True:
   r=requests.get("https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData",params={"appId":app,"statsDataId":sid,"startPosition":start,"limit":100000},timeout=90)
   r.raise_for_status()
   d=r.json()["GET_STATS_DATA"]
   assert str(d["RESULT"]["STATUS"])=="0",str(d["RESULT"])
   f=root/f"{sid}_{start}.json";f.write_bytes(r.content)
   out["files"].append({"name":f.name,"sha256":hashlib.sha256(r.content).hexdigest(),"bytes":len(r.content)})
   info=d["STATISTICAL_DATA"]["RESULT_INF"]
   nxt=info.get("NEXT_KEY")
   if not nxt:break
   assert int(nxt)>start
   start=int(nxt)
  out["status"]="raw_candidate"
 except Exception as e:out.update(status="error",error=str(e).replace(app,"[redacted]"))
 return out
with ThreadPoolExecutor(max_workers=5) as pool: result=list(pool.map(acquire,ids))
(root/"manifest.json").write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"tables":result},ensure_ascii=False,indent=2))
print([(x["id"],x["status"],len(x["files"])) for x in result])
