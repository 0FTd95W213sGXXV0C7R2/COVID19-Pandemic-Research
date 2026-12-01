#!/usr/bin/env python3
"""H03 audit source calendar sequence of 1948-2025 in MEXT School Health source.
Verify literal era anchor labels and contiguous year rows, not eyesight prevalence."""
import hashlib,json,re,unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"data/metadata/h03";DOCS=ROOT/"docs"
a=json.loads((OUT/"h03_school_health_historical_source_download_20261201.json").read_text())
raw=ROOT/a["raw_path"]
assert hashlib.sha256(raw.read_bytes()).hexdigest()==a["sha256"]
wb=load_workbook(raw,read_only=True,data_only=True)
records=[];at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
for sheet in wb:
    years=[]
    for row in range(7,sheet.max_row+1):
        label=sheet.cell(row,1).value
        if label is None:continue
        text=unicodedata.normalize("NFKC",str(label)).replace(" ","").replace("　","")
        if not text:continue
        years.append({"row":row,"label":text})
    # MEXT 1948-2025 long source table: year is contiguous in original order
    if len(years)<72:raise ValueError("Too few original calendar-year labels "+sheet.title)
    for item in years:
        if item["label"].startswith("昭和23"):
            anchor=item["row"];break
    else:raise ValueError("1948 first-year anchor absent")
    byyear={}
    for year in range(2017,2025):
        row=anchor+(year-1948)
        if row>sheet.max_row:raise ValueError("2024 missing row")
        actual=unicodedata.normalize("NFKC",str(sheet.cell(row,1).value or "")).replace(" ","").replace("　","")
        expected=f"{year-1988}年" if year<=2018 else ("令和元年" if year==2019 else f"{year-2018}年")
        # 2017-18 may show '29年', but explicit year could be ('平成29年')
        if not (expected in actual or actual.endswith(expected) or actual==str(year)):
            raise ValueError(f"Unexpected abbreviated MEXT year label {sheet.title}:{row} {year} {actual!r}")
        total=sheet.cell(row,2).value
        byyear[str(year)]={"row":row,"source_label":actual,"naked_eye_total_cell":f"B{row}","cell_value_type":type(total).__name__,"cell_value_visible":str(total)[:60] if total is not None else None}
    records.append({"sheet":sheet.title,"first_anchor_row":anchor,"year_source_cells":byyear,
      "vision_headers":{"B4":str(sheet.cell(4,2).value),"B5":str(sheet.cell(5,2).value),"B6":str(sheet.cell(6,2).value)}})
wb.close()
result={"schema":"h03_mext_1948_2025_original_era_year_row_mapping_v1","recorded_at_jst":at,
"source_sha256":a["sha256"],"sheets":records,"all_sheets":len(records),"target_years":list(range(2017,2025)),
"status":"YEAR_ROW_LABELS_VERIFIED__VISION_CATEGORY_PREVALENCE_NOT_YET_EXTRACTED",
"analysis":False}
(OUT/"h03_school_health_year_rows_2017_2024_20261201.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# H03 学校保健原Excelの2017～2024年度ラベル復元・原表行監査","",f"記録日時（日本時間）：{at}","",
f"原本SHA256：{a['sha256']}。2025年度公表の学校別疾病被患率長期表の12シートについて、昭和23年度（1948）の起点と各年の省略された和暦表記を照合。",
"初回の完全和暦ラベル検索でゼロとなった年度は**表にないことを示さない**。同じシートの年次行と省略年号を確認して誤判定を訂正。",
f"2017～2024年×12シートの年ラベル座標数：{8*len(records)}。",
"裸眼視力の総計欄と1.0未満、矯正者の各欄は別に扱い、近視という臨床診断には読み替えない。視力数値の抽出や比較はまだしていない。",
"根拠：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040409506",
"記録：data/metadata/h03/h03_school_health_year_rows_2017_2024_20261201.json",
"行政照会なし、統計分析停止。"]
(DOCS/"H03_2017_2024_YEAR_AXIS_ORIGINAL_CELL_AUDIT_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
print(json.dumps({"year_labels_verified":8*len(records),"sheets":len(records),"jst":at},ensure_ascii=False))
