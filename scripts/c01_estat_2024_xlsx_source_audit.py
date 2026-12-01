#!/usr/bin/env python3
"""C01 obtain three exact official FY2024 e-Stat absenteeism Excel source tables.
Byte integrity + source sheet structure only. Annual source version is separate
from MEXT report corrected 2026-01-16; do not imply revision reconciliation."""
import hashlib,io,json,zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/education/c01/estat_fy2024";META=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
RAW.mkdir(parents=True,exist_ok=True);META.mkdir(parents=True,exist_ok=True)
SOURCES=[
 {"id":"000040366333","meaning":"Elementary and junior high school 30-plus day absenteeism by period, published 2024 table"},
 {"id":"000040366338","meaning":"Elementary and junior high historical non-attendance counts and rate charts"},
 {"id":"000040366344","meaning":"Elementary and junior high prefecture and national school-type reason-specific long absence"}
]
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (e-Stat MEXT original file source check)","Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
result={"schema":"c01_estat_2024_original_xlsx_three_tables_v1","recorded_at_jst":at,"originals":[],
  "government_statistic":"00400304","official_table_version":"2025-10-31 e-Stat file version; 2026-01-16 corrected MEXT PDF separately",
  "policy_analysis":False,"formal_adoption":"HOLD_PENDING_CORRECTION_AND_TABLE_CROSSWALK"}
for item in SOURCES:
    url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={item['id']}&fileKind=0"
    entry={**item,"url":url,"source_page":f"https://www.e-stat.go.jp/stat-search/files?stat_infid={item['id']}",
         "http":None,"bytes":None,"sha256":None,"raw_path":None,"sheets":[],"error":None}
    try:
        r=s.get(url,timeout=50);entry["http"]=r.status_code;r.raise_for_status()
        b=r.content
        if not zipfile.is_zipfile(io.BytesIO(b)):raise ValueError("Response is not a ZIP-based Excel original")
        wb=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        for sh in wb.worksheets:
            entry["sheets"].append({"name":sh.title,"rows":sh.max_row,"columns":sh.max_column,
              "preview":[[str(v)[:110] if v is not None else None for v in row]
                         for row in sh.iter_rows(max_row=min(sh.max_row,8),max_col=min(sh.max_column,13),values_only=True)]})
        wb.close()
        path=RAW/f"mext_c01_fy2024_statInfId_{item['id']}.xlsx"
        path.write_bytes(b)
        entry.update({"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"raw_path":str(path.relative_to(ROOT))})
    except Exception as e:entry["error"]=type(e).__name__+": "+str(e)[:270]
    result["originals"].append(entry)
    print(json.dumps({"id":item["id"],"status":entry["http"],"bytes":entry["bytes"],"sheets":len(entry["sheets"]),"error":entry["error"]},ensure_ascii=False))
result["source_verified"]=sum(v["raw_path"] is not None for v in result["originals"])
(META/"c01_estat_2024_3_source_xlsx_integrity_20261201.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C01 e-Stat 2024年度 不登校・長期欠席の原Excel3表の所在・バイナリ監査",
"","記録日時（日本時間）："+at,"","統計コード：00400304",
"","| ID | 公表表の対象 | 原本サイズ | SHA256 |","|---|---|---:|---|"]
for x in result["originals"]:
 report.append(f"| [{x['id']}]({x['source_page']}) | {x['meaning']} | {x['bytes'] or '未取得'} | {x['sha256'] or '未取得'} |")
report+=["",
"本件はe-Statの2024年度公表ファイルの原本取得・構造確認であり、2026-01-16修正版の文科省本体PDFとセル内容を一致させたとは**主張しない**。",
"グラフ原表・長期欠席者数・理由別・都道府県別表は分母・学年・長期欠席理由が異なる可能性があり、クロスウォーク監査までは連結禁止。",
"本資料には高校版の原表はまだ含めておらず、欠測扱いで保留。数値抽出・研究分析は行わない。",
"取得原本の一覧はdata/metadata/c01/c01_estat_2024_3_source_xlsx_integrity_20261201.jsonに記録。",
"行政への照会なし、統計解析なし。"]
(DOC/"C01_ESTAT_2024_OFFICIAL_XLSX_TABLE_PROVENANCE_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
if result["source_verified"]!=3:raise RuntimeError("At least one official C01 2024 XLSX not archived")
