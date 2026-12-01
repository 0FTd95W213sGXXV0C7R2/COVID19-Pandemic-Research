#!/usr/bin/env python3
"""H03 vision source-cell ledger from original MEXT XLSX, no statistics."""
import csv,hashlib,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

root=Path(__file__).resolve().parents[1]
meta=root/"data/metadata/h03"
docs=root/"docs"
original=json.loads((meta/"h03_school_health_historical_source_download_20261201.json").read_text())
mapping=json.loads((meta/"h03_school_health_year_rows_2017_2024_20261201.json").read_text())
source=root/original["raw_path"]
assert hashlib.sha256(source.read_bytes()).hexdigest()==original["sha256"]==mapping["source_sha256"]
book=load_workbook(source,read_only=True,data_only=True)
by_sheet={s["sheet"]:s for s in mapping["sheets"]}
assert len(book.worksheets)==12 and len(by_sheet)==12
codes=["total","not_corrected_1plus","not_corrected_07to1","not_corrected_03to07",
       "not_corrected_under03","corrected_1plus","corrected_07to1",
       "corrected_03to07","corrected_under03","under1_total",
       "under1_07to1","under1_03to07","under1_under03"]
columns="BCDEFGHIJKLMN"
assert len(columns)==len(codes)==13
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
out=[]
checks=[]
markers={}
for i,sheet in enumerate(book.worksheets):
    school=["kindergarten","elementary","junior_high","senior_high"][i//3]
    sex=["total","male","female"][i%3]
    if sheet.title not in by_sheet:raise ValueError("Unexpected published sheet")
    sheet_rows=list(sheet.iter_rows(values_only=True))
    heads=[sheet_rows[5][ord(col)-65] for col in columns]
    if heads[0]!="計" or heads[1]!="1.0以上" or heads[8]!="0.3未満" or heads[9]!="計":
        raise ValueError("Unexpected headers "+sheet.title)
    for year in range(2017,2025):
        row=by_sheet[sheet.title]["year_source_cells"][str(year)]["row"]
        values={}
        for col,code in zip(columns,codes):
            value=sheet_rows[row-1][ord(col)-65]
            if isinstance(value,(int,float)) and not isinstance(value,bool):
                if not 0<=value<=100:raise ValueError("Out of range published percentage")
                stored=format(value,".15g")
                values[code]=float(value)
                kind="PUBLISHED_NUMERIC"
            else:
                stored="" if value is None else str(value)
                markers[stored]=markers.get(stored,0)+1
                kind="ORIGINAL_MISSING_OR_SUPPRESSED_MARKER"
            out.append({"fiscal_year":year,"school_type":school,"sex":sex,
                "source_sheet":sheet.title,"original_era_label":str(sheet_rows[row-1][0]),
                "source_cell":f"{col}{row}","published_category":code,
                "original_header":str(sheet_rows[4][ord(col)-65])+" / "+str(sheet_rows[5][ord(col)-65]),
                "original_value_or_marker":stored,"source_cell_kind":kind,
                "unit":"percentage_points" if kind=="PUBLISHED_NUMERIC" else "source_marker",
                "original_sha256":original["sha256"],
                "original_url":"https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040409506&fileKind=0",
                "adoption":"SOURCE_TRANSCRIBED__DEFINITION_GATE_PENDING",
                "recorded_at_jst":at})
        keys=["under1_total","under1_07to1","under1_03to07","under1_under03"]
        if all(k in values for k in keys):
            diff=round(sum(values[k] for k in keys[1:])-values[keys[0]],4)
            checks.append({"year":year,"school":school,"sex":sex,"difference_pp":diff,
                "status":"PASS_PUBLISHED_ROUNDING" if abs(diff)<=0.031 else "FLAG_REVIEW"})
book.close()
if len(out)!=1248 or len(set((r["fiscal_year"],r["school_type"],r["sex"],r["published_category"]) for r in out))!=1248:
    raise ValueError("Source-cell coverage failure")
name="h03_mext_2017_2024_vision_original_cells_20261201"
with (meta/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(out[0]))
    writer.writeheader()
    writer.writerows(out)
audit={"schema":"h03_mext_2017_2024_vision_cell_ledger_v1",
       "recorded_at_jst":at,"source_sha256":original["sha256"],"statInfId":"000040409506",
       "years":8,"school_sex_sheets":12,"source_categories_per_sheet":13,
       "all_source_cells":len(out),"numeric_cells":sum(r["source_cell_kind"]=="PUBLISHED_NUMERIC" for r in out),
       "non_numeric_cells":sum(r["source_cell_kind"]!="PUBLISHED_NUMERIC" for r in out),
       "original_markers":markers,"under1_subcategory_checks":checks,
       "review_count":sum(c["status"]=="FLAG_REVIEW" for c in checks),
       "vision_is_not_clinical_myopia":True,"2020_exam_timing_gate":"PENDING",
       "statistical_analysis":False,"formal_adoption":"HOLD_PENDING_PERIOD_AND_DENOMINATOR"}
(meta/(name+".json")).write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
"# H03 学校保健統計：視力区分の原表1248セル監査",
"",
"日本時間記録："+at,
"出典：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040409506",
"保存した文科省原ExcelのSHA256："+original["sha256"],
"",
"2017～2024年度8年 × 幼稚園・小学校・中学校・高校 × 総数・男・女12シート × 裸眼視力関連13欄 ＝1248原表セルを、原位置と一緒に保存。",
"数値セル："+str(audit["numeric_cells"])+"、非数値・欠測・非公表マーカー："+str(audit["non_numeric_cells"])+"。",
"マーカーの元表記："+json.dumps(markers,ensure_ascii=False),
"公表された裸眼視力1.0未満（K）と細区分（L～N）の差を点検した組数："+str(len(checks))+"、再検討："+str(audit["review_count"])+"。",
"視力矯正者・非矯正者を区別し、非公表値を0として扱わない。",
"2020年の健診実施時期、分母とCOVID期調査上の制約は未確認。裸眼視力を近視診断とは呼ばない。",
"統計解析・政策効果推定は未実施。",
"成果：data/metadata/h03/"+name+".csv と .json。",
]
(docs/"H03_MEXT_VISION_2017_2024_1248_CELL_AUDIT_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"jst":at,"cells":len(out),"numeric":audit["numeric_cells"],"missing":audit["non_numeric_cells"],"reviews":audit["review_count"]},ensure_ascii=False))
