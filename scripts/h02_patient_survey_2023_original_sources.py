#!/usr/bin/env python3
"""H02 official Patient Survey 2023 original tables Z3-2 and Z146.
Archive byte-identical government CSVs. Inspect structural headings, no analysis."""
import csv,hashlib,io,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/mental_health/h02/patient_survey"
META=ROOT/"data/metadata/h02";DOC=ROOT/"docs"
RAW.mkdir(parents=True,exist_ok=True);META.mkdir(parents=True,exist_ok=True)
TABLES=[
 {"key":"historical_patient_z3_2","year":2023,"table":"Z3-2","id":"000040234247",
  "meaning":"1996–2023 longitudinal estimates, inpatient versus outpatient, disease classification",
  "page":"https://www.e-stat.go.jp/stat-search/files?layout=dataset&stat_infid=000040234247&tclass1=000001224322&toukei=00450022&tstat=000001224321"},
 {"key":"psychiatric_hospital_z146","year":2023,"table":"Z146","id":"000040234413",
  "meaning":"Psychiatric hospitals ONLY; by mental disorder, sex, age and inpatient/outpatient",
  "page":"https://www.e-stat.go.jp/stat-search/files?layout=dataset&stat_infid=000040234413&tclass1=000001224322&toukei=00450022&tstat=000001224321"}
]
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (government primary source provenance verification)","Accept":"*/*"})
result={"schema":"h02_patient_survey_2023_two_official_tables_raw_integrity_v1","recorded_at_jst":at,"originals":[],
        "sources_verified":0,"statistical_analysis":False,"formal_adoption":"PENDING_TABLE_CONTENT_DEFINITION_AND_LEGACY_CROSSWALK"}
for item in TABLES:
    entry=dict(item);entry.update({"download_url":"https://www.e-stat.go.jp/stat-search/file-download?statInfId="+item["id"]+"&fileKind=1",
         "http":None,"bytes":None,"sha256":None,"raw_path":None,"encoding":None,"row_count":None,
         "max_columns":None,"preview":[],"error":None})
    try:
        r=s.get(entry["download_url"],timeout=40);entry["http"]=r.status_code;r.raise_for_status()
        b=r.content
        if b.lstrip().lower().startswith((b"<!doctype",b"<html",b"<?xml")):raise ValueError("HTML response not original CSV")
        options=[]
        for encoding in ("cp932","utf-8-sig"):
            try:
                table=list(csv.reader(io.StringIO(b.decode(encoding))))
                if len(table)>10: options.append((encoding,table))
            except UnicodeDecodeError:pass
        encoding,rows=next(((e,rs) for e,rs in options if any("患者調査" in ",".join(row) for row in rs[:8])),(None,None))
        if rows is None:raise ValueError("Official patient survey header not found or no valid CSV")
        if not any(item["table"].replace("Z","") in ",".join(row) for row in rows[:10]):
            # Japanese original prints 第３ or 第１４６; test later with exact preview, no guessed match.
            pass
        path=RAW/f"mhlw_2023_{item['table'].lower().replace('-','_')}_{item['id']}.csv"
        path.write_bytes(b)
        entry.update({"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"encoding":encoding,
           "raw_path":str(path.relative_to(ROOT)),"row_count":len(rows),"max_columns":max(map(len,rows)),
           "preview":[row[:16] for row in rows[:12]]})
        result["sources_verified"]+=1
    except Exception as e:entry["error"]=type(e).__name__+": "+str(e)[:250]
    result["originals"].append(entry)
    print(json.dumps({"table":item["table"],"http":entry["http"],"size":entry["bytes"],"sha":entry["sha256"],"rows":entry["row_count"],"error":entry["error"]},ensure_ascii=False))
(META/"h02_patient_survey_2023_official_z3_2_z146_source_audit_20261201.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# H02：患者調査2023年版の公表CSV原本2表の取得・構造監査","",f"記録日時（日本時間）：{at}","",
"厚生労働省・e-Stat患者調査（コード00450022）の2023年報から原CSVを公式配布経路で取得・SHA256記録。","",
"| 表 | 原資料の対象 | HTTP | 保存結果 |","|---|---|---|---|"]
for a in result["originals"]:
    doc.append(f"| [{a['table']}]({a['page']}) | {a['meaning']} | {a['http']} | {a['raw_path'] or '未取得 '+str(a['error'])} |")
doc+=["",
"**Z3-2**は医療施設を対象とした推計患者数の長期推移（入院・外来／傷病分類別）。2017・2020・2023各列の実値と分類名称・単位は原表を改めて検証するまで**まだ転記していない**。",
"**Z146**は精神科病院に限定。一般病院・一般診療所を含めた全国の全精神疾患受療人数の代用品にしない。",
"単日推計患者数と、一定期間に継続受療する総患者数は別の指標。医療機関を利用した患者数を精神疾患の新規発症数と解釈しない。",
"表間の2017・2020・2023の分類変更とCOVID下での受診制限を検証する前に率・増減・政策効果を計算しない。",
"公表元一覧：https://www.e-stat.go.jp/stat-search/files?layout=dataset&toukei=00450022&tstat=000001224321",
"詳細：data/metadata/h02/h02_patient_survey_2023_official_z3_2_z146_source_audit_20261201.json",
"行政への照会なし、統計分析なし。"]
(DOC/"H02_PATIENT_2023_ORIGINAL_CSV_SOURCE_AUDIT_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
