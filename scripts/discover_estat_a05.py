import os, json, hashlib, urllib.request, urllib.parse, csv
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Official specification: https://www.e-stat.go.jp/api/api-info/e-stat-manual3-0
out = Path("artifacts/a05-catalog")
out.mkdir(parents=True, exist_ok=True)
records, manifest, duplicates = [], [], []
key = os.environ["ESTAT_APP_ID"]
for year in range(2017, 2025):
    pos, seen, count = 1, {}, 0
    while True:
        params = dict(appId=key, statsCode="00450021", surveyYears=str(year), limit=500, startPosition=pos)
        try:
            with urllib.request.urlopen("https://api.e-stat.go.jp/rest/3.0/app/json/getStatsList?" + urllib.parse.urlencode(params), timeout=60) as response:
                raw = response.read()
        except Exception:
            raise RuntimeError(f"Catalog request failed: {year}, position {pos}") from None
        if key.encode() in raw:
            raise RuntimeError("Credential detected in response; refusing to save")
        root = json.loads(raw)["GET_STATS_LIST"]
        if str(root["RESULT"]["STATUS"]) != "0":
            raise RuntimeError(f"API status {root['RESULT']['STATUS']} for {year}")
        data = root["DATALIST_INF"]
        tables = data.get("TABLE_INF", [])
        if isinstance(tables, dict):
            tables = [tables]
        name = f"catalog_{year}_{pos}.json"
        (out / name).write_bytes(raw)
        manifest.append(dict(year=year, file=name, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), retrieved_jst=datetime.now(timezone(timedelta(hours=9))).isoformat()))
        for t in tables:
            sid = t["@id"]
            if sid in seen:
                duplicates.append(dict(year=year, stats_id=sid, position=pos, identical=seen[sid]==t))
            else:
                seen[sid]=t
            title = json.dumps(t.get("TITLE", ""), ensure_ascii=False)
            records.append(dict(query_year=year, stats_id=sid, title=title, survey_date=t.get("SURVEY_DATE",""), candidate=any(w in title for w in ("病院","病床","診療所","施設")), url="https://www.e-stat.go.jp/dbview?sid="+sid))
        count += len(tables)
        nxt = data.get("RESULT_INF", {}).get("NEXT_KEY")
        if not nxt:
            if count != int(data["NUMBER"]):
                raise RuntimeError(f"Count mismatch: {year}")
            break
        if int(nxt) <= pos:
            raise RuntimeError("Invalid pagination")
        pos = int(nxt)
with (out / "catalog.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=["query_year","stats_id","title","survey_date","candidate","url"])
    writer.writeheader()
    writer.writerows(records)
(out / "manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
(out / "duplicates.json").write_text(json.dumps(duplicates,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Duplicate occurrences: {len(duplicates)}")
print(f"Catalog entries: {len(records)}; candidate flag is preliminary only.")
