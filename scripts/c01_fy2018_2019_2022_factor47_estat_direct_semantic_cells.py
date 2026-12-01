#!/usr/bin/env python3
"""Direct source-label reconciliation of 60 FY2018/19/22 factor 4-7 errata cells.

Preserves annual table geometry; verifies school ownership, school type,
classification row, category column and count/percentage source cell.
All verified cells are compared against the official 【正】 notice value.
This is a source audit only, NOT a statistical analysis.
"""
import csv, hashlib, json, re
from collections import Counter
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
DOC=ROOT/"docs"
ORIGINALS=json.loads((META/"c01_fy2018_2019_2022_factor47_original_xlsx_integrity_20261201.json").read_text(encoding="utf-8"))
with (META/"c01_fy2018_2019_2022_factor_errata_all_highlighted_cell_pairs_20261201.csv").open(encoding="utf-8",newline="") as fp:
    corrections=list(csv.DictReader(fp))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
sources={x["fiscal_year"]:x for x in ORIGINALS["sources"]}
if set(sources)!={2018,2019,2022} or len(corrections)!=60:
    raise RuntimeError("Source or correction registry must contain 2018/19/22 and exactly 60 corrections")
source_paths={}
sheets={}
for year,src in sources.items():
    path=ROOT/src["raw_path"]
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    if sha!=src["sha256"]:
        raise RuntimeError(f"{year}: immutable original source SHA mismatch")
    book=load_workbook(path,read_only=True,data_only=True)
    if len(book.worksheets)!=1:
        raise RuntimeError(f"{year}: expected one official numeric sheet")
    sheet=book.worksheets[0]
    # source 2018 is 14 columns x 278 rows; 2019 is 32 columns x 110 rows
    # 2022 is 33 columns x 56 rows. Cache only small source value matrices.
    matrix=[list(row) for row in sheet.iter_rows(values_only=True)]
    sheets[year]=matrix
    source_paths[year]={"sha256":sha,"raw_path":src["raw_path"],"sheet":sheet.title}
    book.close()

def norm(x):
    return re.sub(r"[\s\u3000「」『』。．、，,・（）()]","",str(x or "")).replace("ヶ","ケ")
def val(matrix,r,c):
    if r<1 or c<1 or r>len(matrix):return None
    row=matrix[r-1]
    return row[c-1] if c<=len(row) else None
def match_2018_2019_section(s, population):
    # A-column section headings are exact government labels.
    x=norm(s)
    if population.startswith("国公私立"):
        if "国公私立" not in x:return False
    elif population.startswith("国立"):
        if "国立" not in x or "国公私立" in x:return False
    else:return False
    if "小中合計" in population:return "合計小中" in x
    return "中学校" in x and "合計" not in x

result={"schema":"c01_fy2018_2019_2022_factor47_60_official_correct_source_cell_reconciliation_v1",
        "recorded_at_jst":now,"originals":source_paths,"compared_records":[],
        "errors":[],"statistical_analysis":False,
        "limit":"Verifies corrected PDF 【正】 values in official e-Stat 4-7 spreadsheets; does not certify year-to-year definition equivalence"}
for i,p in enumerate(corrections,2):
    y=int(p["fiscal_year"])
    matrix=sheets[y]
    owner=p["population_label"]
    category=p["column_category"]
    factor_row=p["row_category"]
    unit=p["cell_unit"]
    expected=Decimal(p["value_after_correct"])
    col=None; r=None; row_label=None; col_label=None; section=None; note=""
    if y in (2018,2019):
        # Section header is carried across rows, so a matching category
        # cannot be pulled from a different ownership/school population.
        scope=None
        matches=[]
        for ri in range(1,len(matrix)+1):
            a=val(matrix,ri,1)
            if isinstance(a,str) and re.search(r"[①②③④]【",a):
                scope=a
            if not match_2018_2019_section(scope,owner):
                continue
            if not isinstance(a,str):continue
            if y==2018 and ((factor_row=="計" and a.strip()=="計")
                or (factor_row!="計" and "学校における人間関係" in a)):
                matches.append((ri,scope,a))
            if y==2019 and a.strip()=="主たるもの":
                matches.append((ri,scope,a))
        if y==2018:
            mapcol={"いじめ":4,"いじめを除く友人関係をめぐる問題":5}
        else:
            mapcol={"いじめ":4,"いじめを除く友人関係をめぐる問題":5,
                 "生活リズムの乱れ・あそび・非行":15,"無気力・不安":16}
        col=mapcol.get(category)
        if len(matches)!=1 or col is None:
            result["errors"].append(f"line {i}: scope row ambiguous: {owner}/{factor_row} -> {matches}")
            continue
        base,section,row_label=matches[0]
        if y==2018:
            r=base+(0 if unit=="人" else (2 if p["ratio_context"]=="縦構成割合" else 1))
            col_label=val(matrix,base-1,col)
            # All sections have their own column heading, not necessarily row immediately above.
        else:
            r=base+(0 if unit=="人" else 1)
        # Resolve nearest preceding original heading row in the same section.
        for header_ri in range(base-1,max(base-40,0),-1):
            heading=val(matrix,header_ri,col)
            if isinstance(heading,str) and (norm(category) in norm(heading) or norm(heading) in norm(category)):
                col_label=heading
                break
        # In 2018 original, the factor labels use 「いじめ」/「いじめを除く友人関係...」 in column D/E.
        if col_label is None or not (("いじめ" in col_label) if category=="いじめ"
                                    else (("友人関係" in col_label) if "友人関係" in category
                                    else (("生活リズム" in col_label) if "生活リズム" in category
                                    else "無気力" in col_label))):
            result["errors"].append(f"line {i}: category header not verified for {y}/{owner}/{category}: {col_label!r}")
            continue
    else:
        # 2022 source has explicit ownership, school type, '主たるもの'
        # and unit on EACH row (A/B/C/D); category headers in row 4.
        ownerCode=("国公私計" if owner.startswith("国公私立") else "公立")
        schoolCode=("中学校" if "中学校" in owner else "小・中合計")
        m=[]
        for ri in range(5,len(matrix)+1):
            if val(matrix,ri,1)==ownerCode and val(matrix,ri,2)==schoolCode and                 val(matrix,ri,3)=="主たるもの" and val(matrix,ri,4)=="（人）":
                m.append(ri)
        if len(m)!=1:
            result["errors"].append(f"line {i}: 2022 row not unique: {ownerCode}/{schoolCode} -> {m}")
            continue
        r=m[0];row_label=f"{ownerCode} {schoolCode} 主たるもの （人）";section=row_label
        col={"いじめ":6,"無気力・不安":18}.get(category)
        col_label=val(matrix,4,col) if col else None
        if col_label is None or not (("いじめ" in col_label) if category=="いじめ" else ("無気力" in col_label)):
            result["errors"].append(f"line {i}: 2022 header not verified")
            continue
    excel=val(matrix,r,col)
    if isinstance(excel,bool) or not isinstance(excel,(float,int)):
        matched=False;normalized=None
    elif unit=="人":
        normalized=Decimal(str(excel))
        matched=normalized==expected and normalized==normalized.to_integral_value()
    else:
        normalized=(Decimal(str(excel))*100).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)
        matched=normalized==expected
    if not matched:
        result["errors"].append(f"line {i}: {y} {owner}/{factor_row}/{category} source {r},{col}={excel!r}, expected {expected}")
    result["compared_records"].append({"csv_line":i,"fiscal_year":y,"population_label":owner,
       "factor_row":factor_row,"category":category,"unit":unit,"ratio_context":p["ratio_context"],
       "source_sheet":source_paths[y]["sheet"],
       "source_row":r,"source_col":col,"excel_cell":f"{chr(64+col)}{r}",
       "source_row_header":row_label,"source_col_header":col_label,"source_scope":section,
       "original_excel_value":excel,"normalized_to_pdf_printed_units":str(normalized) if normalized is not None else None,
       "official_errata_correct_value":p["value_after_correct"],"match":bool(matched),
       "official_errata_wrong_value":p["value_before_wrong"]})
result["expected_records"]=len(corrections)
result["matched_records"]=sum(x["match"] for x in result["compared_records"])
result["mismatches"]=result["expected_records"]-result["matched_records"]
result["all_60_official_excel_corrected_cells_match"]=(result["matched_records"]==60 and not result["errors"])
result["analysis_adoption_status"]="SOURCE_CELLS_VERIFIED__HISTORICAL_DEFINITION_GATE_HOLD" if result["all_60_official_excel_corrected_cells_match"] else "HOLD_SOURCE_CELL_MISMATCH"
p=META/"c01_fy2018_2019_2022_factor47_all60_estat_direct_semantic_reconciliation_20261201.json"
p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
perYear=Counter(x["fiscal_year"] for x in result["compared_records"] if x["match"])
lines=["# C01：2018・2019・2022年度 不登校の要因4-7 訂正【正】60セルとe-Stat公式Excelの直接照合",
       "",f"記録日時（日本時間）：{now}",
       "",f"対象：60訂正セル、原本SHA256 3冊検証。照合成功：**{result['matched_records']}/{result['expected_records']}**。",
       f"不一致・検証不能：{len(result['errors'])}件。",
       "", "|年度|照合成功|期待値|","|---|---:|---:|",
       *[f"|{y}|{perYear[y]}|{sum(int(x['fiscal_year'])==y for x in corrections)}|" for y in (2018,2019,2022)],
       "", "2018は学校種・設置者別の交差表の正しい節と行・項目列を照合。2019は主たるもの行の人数と直後の割合セルを照合。2022は学校設置者・校種・回答区分・人数単位が同じ行の列を照合。",
       "e-Stat Excel内の割合は0.066のような**小数比率**で保存されているため、百分率へ×100し小数第1位の政府表示値に換算。別の数値が偶然一致するだけの検査をしていない。",
       "不登校要因の表4-7は、不登校児童生徒の全国実人数の表とは異なる。時系列定義統合と独自分析は保留。",
       "", "不一致や検証不能：",*([f"- {v}" for v in result["errors"]] if result["errors"] else ["- なし"]),
       "",f"完全な出典SHA256・原表座標・比較記録：`{p.relative_to(ROOT)}`"]
(DOC/"C01_FY2018_2019_2022_FACTOR47_ESTAT_ALL60_DIRECT_CELL_RECONCILIATION_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"matched":result["matched_records"],
  "total":result["expected_records"],"errors":result["errors"][:20],"error_count":len(result["errors"])},ensure_ascii=False))
if result["errors"]:raise SystemExit("4-7 source-cell verification incomplete; see JSON and report")
