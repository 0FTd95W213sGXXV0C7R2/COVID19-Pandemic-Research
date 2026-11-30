import os, json, hashlib, datetime
from pathlib import Path
import requests

out = Path("artifacts/a05-population")
out.mkdir(parents=True, exist_ok=True)
key = os.environ.get("ESTAT_APP_ID")
sources = {"POP_2016_2020":"0004021108","POP_2021_2024":"0003448231"}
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
                    params.update(startPosition=start,limit=10000,replaceSpChar=0)
                url = "https://api.e-stat.go.jp/rest/3.0/app/json/"+endpoint
                response = requests.get(url,params=params,timeout=(10,60))
                response.raise_for_status()
                data = response.json()
                root = data["GET_META_INFO" if endpoint=="getMetaInfo" else "GET_STATS_DATA"]
                if str(root["RESULT"]["STATUS"]) != "0":
                    raise ValueError("API status "+str(root["RESULT"]["STATUS"]))
                path = out / f"{label}_{endpoint}_{start}.json"
                if key.encode() in response.content:
                    raise ValueError("credential in response")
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
(out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
if any(x["status"]=="failed" for x in manifest):
    raise SystemExit(1)
