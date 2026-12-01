#!/usr/bin/env python3
"""H03 archived MEXT School Health Statistics 2025 historical workbook:
verify original SHA, workbook/sheet dimensions, printed year labels and
eyesight categories. No extrapolation, trend analysis or numeric adoption."""
import hashlib,json,re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/h03";DOC=ROOT/"docs"
src=json.loads((META/"h03_school_health_historical_source_download_20261201.json").read_text(encoding="utf-8"))
if src["http"]!=200 or not src["raw_path"] or not src["sha256"]:
    raise ValueError("MEXT primary binary missing")
b=(ROOT/src["raw_path"]).read_bytes()
if hashlib.sha256(b).hexdigest()!=src["sha256"] or len(b)!=src["bytes"]:raise ValueError("Source binary mismatch")
wb=load_workbook(ROOT/src["raw_path"],read_only=True,data_only=True)
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
results=[]
for sheet in wb:
    matches={str(y):[] for y in range(2017,2025)}
    tokens=["裸眼視力","視力非矯正","視力矯正","1.0未満","１．０未満"]
    category_locations=[]
    peek=[]
    for index,row in enumerate(sheet.iter_rows(values_only=True),1):
        if index<=11:
            peek.append({"row":index,"cells":[str(x)[:95] if x is not None else None for x in row[:20]]})
        # Year tokens must be part of year label and not numeric disease values.
        for col,value in enumerate(row,1):
            if not isinstance(value,str):continue
            label=value.strip()
            if not label:continue
            if len(category_locations)<65 and any(s in label for s in tokens):
                category_locations.append({"row":index,"column":col,"text":label[:110]})
            if col<=5 and len(label)<45:
                for y in range(2017,2025):
                    era_year=y-2018
                    year_hit=str(y)+"年度" in label or str(y)+"年" in label
                    if y<=2018:
                        year_hit=year_hit or f"平成{y-1988}年度" in label or f"平成{y-1988}年" in label
                    else:
                        year_hit=year_hit or f"令和{y-2018}年度" in label or f"令和{y-2018}年" in label
                        if y==2019:year_hit=year_hit or "令和元年" in label
                    if year_hit and len(matches[str(y)])<14:
                        matches[str(y)].append({"row":index,"column":col,"label":label})
    results.append({"name":sheet.title,"rows":sheet.max_row,"columns":sheet.max_column,
                    "first_rows":peek,"year_label_candidates":matches,
                    "eyesight_header_candidates":category_locations})
wb.close()
audit={"schema":"h03_mext_official_workbook_source_sheet_and_year_schema_v1",
 "recorded_at_jst":at,"raw_path":src["raw_path"],"sha256":src["sha256"],"raw_bytes":len(b),
 "sheets":results,"sheet_count":len(results),
 "status":"WORKBOOK_STRUCTURALLY_AUDITED__YEAR_SERIES_NOT_FORMALLY_APPROVED",
 "year_coverage_claim":"Candidates are literal label matches only; not verified continuity of valid annual numeric prevalence series.",
 "statistical_analysis":False,"myopia_inference":False}
(META/"h03_school_health_historical_workbook_schema_20261201.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# H03 文科省学校保健統計2025年長期表：原Excel構造・年軸・視力分類の実査",
"",f"記録日時（日本時間）：{at}","",f"原本：{src['raw_path']}、bytes {len(b)}、SHA256 {src['sha256']}。","",
"取得元：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040409506",
f"有効なExcelシート：{len(results)}、原本のバイト整合性を検証。","",
"## シート一覧"]
for s in results:
    hits={k:len(v) for k,v in s["year_label_candidates"].items()}
    lines.append(f"- **{s['name']}**：{s['rows']}行×{s['columns']}列、年ラベル候補 {hits}、裸眼/矯正視力ヘッダー候補 {len(s['eyesight_header_candidates'])}件")
lines.extend(["","この確認は原表の各シート・年ラベル・ヘッダーだけを照合し、医学的近視診断と裸眼視力低下を混同しない。裸眼視力1.0未満・矯正者・非矯正者の分母は具体的表章欄と標準誤差を確認してから採用する。",
"2020年度は感染対策による健康診断実施時期の変化があり得るため、年ラベルがあっても同条件観測とは自動的にみなさない。",
"未取得年度の値を補間しない。病気の原因・政策効果・有意差の推定はしていない。",
"","詳細：data/metadata/h03/h03_school_health_historical_workbook_schema_20261201.json","行政機関への照会なし、統計分析なし。"])
(DOC/"H03_SCHOOL_HEALTH_HISTORICAL_SHEET_AND_YEAR_AUDIT_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"at":at,"sheet_count":len(results),"sheets":[{"name":x["name"],"rows":x["rows"],"cols":x["columns"],"eyesight_labels":len(x["eyesight_header_candidates"])} for x in results]},ensure_ascii=False))
