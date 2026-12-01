#!/usr/bin/env python3
"""Archive FY2024 e-Stat 5-1-2 high-school absence-period original XLSX; no inference."""
import csv
import hashlib
import io
import json
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

BASE=Path(__file__).resolve().parents[1]
META=BASE/"data/metadata/c01"
RAW=BASE/"data/raw/education/c01/estat_fy2024"
DOC=BASE/"docs"
ID="000040366368"
URL=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ID}&fileKind=0"
SOURCE_PAGE=f"https://www.e-stat.go.jp/stat-search/files?stat_infid={ID}"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
BANDS=["nonattendance_30_49","nonattendance_50_89","nonattendance_90plus_attendance_11plus",
       "nonattendance_90plus_attendance_1_10","nonattendance_90plus_attendance_0"]
with (META/"c01_fy2024_high_school_absence_original_pdf_cell_audit_20261201.csv").open(encoding="utf-8",newline="") as f:
    rows={r["establishment"]:r for r in csv.DictReader(f)}
assert set(rows)=={"national","public","private","all"}
values={k:{b:int(row[b]) for b in BANDS} for k,row in rows.items()}
RAW.mkdir(parents=True,exist_ok=True)
result={"schema":"c01_estat_2024_high_school_5_1_2_absence_period_original_source_v1",
        "recorded_at_jst":NOW,"statInfId":ID,"source_page":SOURCE_PAGE,
        "download_url":URL,"pdf_source":rows["all"]["source_pdf_url"],
        "http":None,"original_bytes":None,"sha256":None,"raw_path":None,
        "sheets":[],"candidate_matches":[],"source_cell_semantics_verified":False,
        "pdf_excel_equivalence_verified":False,"statistical_analysis":False,"error":None}
try:
    s=requests.Session()
    s.headers.update({"User-Agent":"Mozilla/5.0 (e-Stat source-verification audit)",
                      "Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
    r=s.get(URL,timeout=50)
    result["http"]=r.status_code
    r.raise_for_status()
    b=r.content
    if not zipfile.is_zipfile(io.BytesIO(b)):raise ValueError("Source content is not an Excel ZIP")
    wb=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    raw=RAW/f"mext_c01_fy2024_high_school_5_1_2_statInfId_{ID}.xlsx"
    raw.write_bytes(b)
    result["original_bytes"]=len(b)
    result["sha256"]=hashlib.sha256(b).hexdigest()
    result["raw_path"]=str(raw.relative_to(BASE))
    targets={v for fields in values.values() for v in fields.values()}
    found=defaultdict(list)
    for sh in wb.worksheets:
        preview=[]
        n=0
        for ri,row in enumerate(sh.iter_rows(values_only=True),1):
            if ri<=28:
                parts=[{"cell":f"{get_column_letter(ci)}{ri}","value":str(v)[:100]}
                       for ci,v in enumerate(row,1) if v is not None and ci<=25]
                if parts:preview.append(parts)
            for ci,v in enumerate(row,1):
                if isinstance(v,bool):continue
                if isinstance(v,(int,float)) and int(v)==v:k=int(v)
                elif isinstance(v,str):
                    z=v.strip().replace(",","").replace("，","")
                    if not z.isdigit():continue
                    k=int(z)
                else:continue
                n+=1
                if k in targets and len(found[k])<60:
                    found[k].append({"sheet":sh.title,"cell":f"{get_column_letter(ci)}{ri}"})
        result["sheets"].append({"name":sh.title,"rows":sh.max_row,"columns":sh.max_column,
                                  "numeric_cells":n,"first_28_rows":preview})
    wb.close()
    for owner,fields in values.items():
        for field,v in fields.items():
            cells=found[v]
            result["candidate_matches"].append({
                "owner":owner,"field":field,"pdf_count":v,"candidate_excel_cells":cells,
                "candidate_presence":len(cells)>0,"status":"CANDIDATES_ONLY_SEMANTIC_HOLD"})
except Exception as e:
    result["error"]=f"{type(e).__name__}: {str(e)[:350]}"
result["candidate_values_present"]=sum(z["candidate_presence"] for z in result["candidate_matches"])
path=META/"c01_fy2024_high_school_estat512_original_xlsx_candidate_audit_20261201.json"
path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C01 2024年度高校5-1-2欠席期間別人数 e-Stat Excel原本監査",
"",f"記録日時（日本時間）：{NOW}",f"公式表：{SOURCE_PAGE}",f"修正版PDF：{result['pdf_source']}",
"",f"HTTP {result['http']}、原本バイト数 {result['original_bytes']}、SHA256 `{result['sha256']}`。",
f"原本の保存先：`{result['raw_path']}`",f"エラー：{result['error'] or 'なし'}。",
"",f"原表PDF欠席期間別（国立・公立・私立・計）の20セルに対する単純値候補：{result['candidate_values_present']}/20。",
"候補値の存在だけでは出典上の行・列の一致とは判定しない。ラベル・セル座標を別途照合する。",
"この表の正式採用と年度横断分析は保留。行政照会なし・独自統計分析なし。",
f"JSON：`{path.relative_to(BASE)}`"]
(DOC/"C01_ESTAT_FY2024_HIGH_SCHOOL_512_XLSX_SOURCE_AUDIT_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"timestamp":NOW,"http":result["http"],"sha256":result["sha256"],
                  "candidate":result["candidate_values_present"],"error":result["error"]},ensure_ascii=False))
if not result["raw_path"]:raise SystemExit("Source workbook was not saved; audit JSON records failure")
