#!/usr/bin/env python3
"""C01 acquire official e-Stat 4-7 source spreadsheets for 2018, 2019, 2022.
Archives byte-exact originals, SHA256, sheet layouts, and source value candidates.
A matching number alone DOES NOT establish a semantic match or a corrected edition.
"""
import csv,hashlib,io,json,re,zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from collections import defaultdict
import requests
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01";DOC=ROOT/"docs";RAW=ROOT/"data/raw/education/c01/estat_factor_47"
RAW.mkdir(parents=True,exist_ok=True);META.mkdir(parents=True,exist_ok=True)
INDEX=json.loads((META/"c01_fy2018_2019_2022_factor_estat47_identifiers_20261201.json").read_text(encoding="utf-8"))
ERRATA=META/"c01_fy2018_2019_2022_factor_errata_all_highlighted_cell_pairs_20261201.csv"
with ERRATA.open(newline="",encoding="utf-8") as f:
    values=list(csv.DictReader(f))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
res={"schema":"c01_factor_4_7_three_official_workbook_byte_archive_v1","recorded_at_jst":now,
     "sources":[],"source_csv":str(ERRATA.relative_to(ROOT)),
     "semantic_excel_pdf_cell_match":False,"analysis":"HOLD"}
s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0 (e-Stat MEXT original source integrity audit)",
                  "Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
for item in INDEX["records"]:
    y=item["fiscal_year"];ident=item["stat_inf_id"]
    url=item["download_url"]
    entry={"fiscal_year":y,"statInfId":ident,"official_url":item["official_url"],
           "download_url":url,"http":None,"bytes":None,"sha256":None,"raw_path":None,
           "sheets":[],"candidate_counts":{},"error":None}
    try:
        r=s.get(url,timeout=50)
        entry["http"]=r.status_code
        r.raise_for_status()
        b=r.content
        if not zipfile.is_zipfile(io.BytesIO(b)):
            raise ValueError("Not an Office Open XML ZIP workbook")
        wb=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        path=RAW/f"mext_factor47_fy{y}_statInfId_{ident}.xlsx"
        path.write_bytes(b)
        entry["bytes"]=len(b)
        entry["sha256"]=hashlib.sha256(b).hexdigest()
        entry["raw_path"]=str(path.relative_to(ROOT))
        target=set()
        for q in values:
            if int(q["fiscal_year"])==y:
                target.add(str(q["value_after_correct"]))
                target.add(str(q["value_before_wrong"]))
        matches=defaultdict(list)
        for sh in wb:
            preview=[]
            n=0
            for ri,row in enumerate(sh.iter_rows(values_only=True),1):
                if ri<=18:
                    cells=[{"cell":f"{get_column_letter(ci)}{ri}","text":str(v)[:100]}
                           for ci,v in enumerate(row,1) if v is not None and ci<=35]
                    if cells:preview.append(cells)
                for ci,val in enumerate(row,1):
                    if val is None or isinstance(val,bool):continue
                    key=str(val).strip().replace(",","").replace("，","")
                    if not re.fullmatch(r"-?\d+(?:\.\d+)?",key):
                        continue
                    n+=1
                    if key in target and len(matches[key])<60:
                        matches[key].append({"sheet":sh.title,"cell":f"{get_column_letter(ci)}{ri}"})
            entry["sheets"].append({"name":sh.title,"rows":sh.max_row,"cols":sh.max_column,
                                     "numeric_cells":n,"first_18_rows":preview})
        wb.close()
        entry["candidate_counts"]={v:len(matches[v]) for v in sorted(target)}
        entry["source_value_candidate_found"]=sum(bool(matches[q["value_after_correct"]])
            for q in values if int(q["fiscal_year"])==y)
        entry["expected_comparison_rows"]=sum(int(q["fiscal_year"])==y for q in values)
    except Exception as err:
        entry["error"]=type(err).__name__+": "+str(err)[:300]
    print(json.dumps({"year":y,"id":ident,"http":entry["http"],"bytes":entry["bytes"],
                      "sha256":entry["sha256"],"sheets":len(entry["sheets"]),
                      "value_candidates":entry.get("source_value_candidate_found"),"error":entry["error"]},ensure_ascii=False))
    res["sources"].append(entry)
res["archived_count"]=sum(bool(z["raw_path"]) for z in res["sources"])
p=META/"c01_fy2018_2019_2022_factor47_original_xlsx_integrity_20261201.json"
p.write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
txt=["# C01 2018・2019・2022年度不登校要因4-7 e-Stat公式Excel原本取得",
     "",f"記録日時（日本時間）：{now}",
     "", "|年度|原e-Stat表|取得バイト|SHA256|修正後値候補/全訂正セル|",
     "|---|---|---:|---|---:|"]
for z in res["sources"]:
    txt.append(f"|{z['fiscal_year']}|[{z['statInfId']}]({z['official_url']})|{z['bytes'] or '未取得'}|{z['sha256'] or '未取得'}|{z.get('source_value_candidate_found','未調査')}/{z.get('expected_comparison_rows','未調査')}|")
txt+=["","## 注意", "原Excelの値検索は同じ数値が異なる列・学校種に偶然存在する場合もあり、**正式な訂正セル照合とは判定しない**。",
      "次は学校区分・理由・正誤表で指定された行列・単位を確認したセルアドレスの直接照合を実施。",
      "2018年度は交差表、2019・2022年度は主たる要因の表であり、統計表の構造差を保持。",
      f"JSON：`{p.relative_to(ROOT)}`","行政機関への照会・独自統計分析なし。"]
(DOC/"C01_FY2018_2019_2022_ESTAT_FACTOR47_XLSX_ORIGINAL_ACQUISITION_20261201.md").write_text("\n".join(txt)+"\n",encoding="utf-8")
if res["archived_count"]!=3:raise SystemExit("At least one official Excel workbook failed to archive")
