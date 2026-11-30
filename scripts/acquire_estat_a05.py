import os, json, hashlib, datetime
from pathlib import Path
import requests

out = Path("artifacts/a05")
out.mkdir(parents=True, exist_ok=True)
key = os.environ.get("ESTAT_APP_ID")
sources = {"T7":"0002013827","T24":"0002013844"}
manifest = []
for label, sid in sources.items():
    for endpoint in ("getMetaInfo", "getStatsData"):
        record = {"table":label,"statsDataId":sid,"endpoint":endpoint}
        try:
            if not key:
                raise ValueError("missing API credential")
            start = 1
            while True:
                params = {"appId":key,"statsDataId":sid,"lang":"J"}
                if endpoint == "getStatsData":
                    params.update(startPosition=start,limit=10000)
                url = "https://api.e-stat.go.jp/rest/3.0/app/json/"+endpoint
                response = requests.get(url,params=params,timeout=(10,60))
                response.raise_for_status()
                data = response.json()
                root = data["GET_META_INFO" if endpoint=="getMetaInfo" else "GET_STATS_DATA"]
                if str(root["RESULT"]["STATUS"]) != "0":
                    raise ValueError("API status "+str(root["RESULT"]["STATUS"]))
                path = out / f"{label}_{endpoint}_{start}.json"
                path.write_bytes(response.content)
                manifest.append(dict(record, file=path.name, bytes=len(response.content), sha256=hashlib.sha256(response.content).hexdigest(), acquired_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(), status="raw_acquired_not_validated"))
                nxt = root.get("STATISTICAL_DATA",{}).get("RESULT_INF",{}).get("NEXT_KEY")
                if not nxt:
                    break
                if int(nxt)<=start:
                    raise ValueError("pagination did not advance")
                start=int(nxt)
        except Exception as exc:
            manifest.append(dict(record,status="failed",error_type=type(exc).__name__))
manifest.append({"table":"T14","status":"not_attempted","source":"https://www.e-stat.go.jp/stat-search/files?stat_infid=000032191872"})
(out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
if any(x["status"]=="failed" for x in manifest):
    raise SystemExit(1)
