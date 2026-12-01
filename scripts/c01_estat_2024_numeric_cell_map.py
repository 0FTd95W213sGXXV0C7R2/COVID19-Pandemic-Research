#!/usr/bin/env python3
"""C01 FY2024 exact cell geometry of two numeric government e-Stat XLSX.
Distinguish graph-only (000040366338) from numeric sources (333 and 344).
No policy statistics, only source cell positions, counts and exact headings."""
from pathlib import Path
import json,hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01";DOCS=ROOT/"docs"
index=json.loads((META/"c01_estat_2024_3_source_xlsx_integrity_20261201.json").read_text(encoding="utf-8"))
originals={x["id"]:x for x in index["originals"]}
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
results=[]
for fid in ["000040366333","000040366344"]:
    src=originals[fid]
    raw=ROOT/src["raw_path"]
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==src["sha256"]
    book=load_workbook(raw,read_only=True,data_only=True)
    entry={"statInfId":fid,"original_sha256":src["sha256"],"source_page":src["source_page"],"sheets":[]}
    for sh in book:
        record=[]
        for rownum,row in enumerate(sh.iter_rows(values_only=True),1):
            cells=[]
            for colnum,value in enumerate(row,1):
                if value is None or str(value).strip()=="":continue
                cell=f"{get_column_letter(colnum)}{rownum}"
                cells.append({"source_cell":cell,"value":str(value)[:170],"original_type":type(value).__name__})
            if cells:record.append({"row":rownum,"nonempty":cells})
        entry["sheets"].append({"sheet":sh.title,"nonempty_rows":len(record),"rows":record})
    book.close()
    results.append(entry)
audit={"schema":"c01_estat_fy2024_numeric_sheet_structure_v1",
"recorded_at_jst":at,"two_verified_spreadsheets":results,
"third_file_000040366338":"GRAPHIC_ONLY__NO_MACHINE_READABLE_NUMERIC_CELLS_IN_SHEET",
"statistical_analysis":False,"adoption":"SOURCE_STRUCTURE_ONLY__CORRECTION_NOTICE_GATE_PENDING"}
(META/"c01_estat_2024_numeric_table_source_cell_map_20261201.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
text=["# C01：2024年度の欠席期間・都道府県の公表数値Excelの原表セル監査",
"",f"記録日時（日本時間）：{at}",
"","元公式表： https://www.e-stat.go.jp/stat-search/files?stat_infid=000040366333 および https://www.e-stat.go.jp/stat-search/files?stat_infid=000040366344",
"","グラフ出典000040366338のワークシートはタイトルの3テキスト行以外に通常の数値セルがないため、グラフを年次人数原表として転記することはしない。",
""]
for x in results:
 for s in x["sheets"]:
  text.append(f"- 原表ID {x['statInfId']}、シート {s['sheet']}：{s['nonempty_rows']}行の値をセルアドレス付きで点検。")
text+=["","2024年版e-Statファイルは文科省2026年1月16日訂正済みの本体PDFと同一版である保証がない。対応する訂正表の対象数字を確認するまで2017～2024を無条件連結しない。",
"元Excelに載っていない2017～2023年度別不登校件数の欠測を補間しない。",
"JSON：data/metadata/c01/c01_estat_2024_numeric_table_source_cell_map_20261201.json",
"行政への照会なし、独自統計分析なし。"]
(DOCS/"C01_ESTAT_FY2024_NUMERIC_TABLE_CELL_AUDIT_20261201.md").write_text("\n".join(text)+"\n",encoding="utf-8")
print(json.dumps({"at":at,"tables":[{"id":x["statInfId"],"rows":sum(s["nonempty_rows"] for s in x["sheets"])} for x in results]},ensure_ascii=False))
