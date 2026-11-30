import os, json, datetime, requests
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
base="https://api.e-stat.go.jp/rest/3.0/app/json/getStatsList"
app=os.environ["ESTAT_APP_ID"]
tasks=[(code,y) for code,ys in [("00450026",[2018,2020,2022,2024]),("00450027",[2018,2020,2022,2024]),("00200524",list(range(2017,2025)))] for y in ys]
def run(t):
 code,y=t
 try:
  r=requests.get(base,params={"appId":app,"statsCode":code,"surveyYears":str(y),"limit":1000},timeout=60);r.raise_for_status()
  d=r.json()["GET_STATS_LIST"]; result=d["RESULT"]
  if str(result["STATUS"])!="0":raise ValueError(str(result))
  info=d.get("DATALIST_INF",{})
  tables=info.get("TABLE_INF",[])
  if isinstance(tables,dict):tables=[tables]
  return {"code":code,"year":y,"status":"catalog_only","total":info.get("NUMBER"),"tables":tables}
 except Exception as e:return {"code":code,"year":y,"status":"error","error":str(e).replace(app,"[redacted]")}
with ThreadPoolExecutor(max_workers=6) as ex: rows=list(ex.map(run,tasks))
out=Path("data/metadata/a05/workforce_catalog_batch.json")
out.write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"results":rows},ensure_ascii=False,indent=2))
print([(x["code"],x["year"],x["status"],len(x.get("tables",[]))) for x in rows])
