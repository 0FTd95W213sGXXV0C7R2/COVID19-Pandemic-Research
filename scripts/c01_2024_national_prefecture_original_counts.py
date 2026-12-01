#!/usr/bin/env python3
"""C01 FY2024 MEXT original government XLSX: primary-cell transfer and verification.
School-level count and five absentee-duration bands; 47 prefecture middle-school
reason-specific 30+ day absenteeism, including not-truancy reasons as separate data.
No rates, policy-effect estimates, or cross-year trend inference.
"""
import hashlib,csv,json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
a=json.loads((META/"c01_estat_2024_3_source_xlsx_integrity_20261201.json").read_text(encoding="utf-8"))
original={x["id"]:x for x in a["originals"]}
def book(fid):
    s=original[fid];p=ROOT/s["raw_path"]
    if hashlib.sha256(p.read_bytes()).hexdigest()!=s["sha256"]:raise ValueError("Government source SHA mismatch")
    wb=load_workbook(p,read_only=True,data_only=True)
    if len(wb.worksheets)!=1:raise ValueError("Unexpected sheet count")
    allrows=list(wb.worksheets[0].iter_rows(values_only=True));wb.close()
    return s,allrows
src333,r=book("000040366333")
src344,t=book("000040366344")
def n(row,col):
    val=row[col-1]
    if isinstance(val,bool) or not isinstance(val,(int,float)) or val!=int(val) or val<0:
        raise ValueError(f"Invalid original published integer at col {col}: {val!r}")
    return int(val)
def cell(col,row):return f"{get_column_letter(col)}{row}"
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
nat=[]
for rownum,school in [(10,"elementary"),(14,"junior_high"),(18,"elementary_and_junior_high")]:
    row=r[rownum-1]
    if row[1]!="計" or row[0] not in {"小学校","中学校","小・中合計"}:
        raise ValueError("National school count row label mismatch")
    totals=[n(row,c) for c in (3,5,7,9,11)]
    total=n(row,13)
    if sum(totals)!=total:raise ValueError("Absence period original band sum mismatch")
    nat.append({"fiscal_year":2024,"school":school,"ownership":"national_public_private_combined",
                "nonattendance_count":total,"unit":"persons","original_count_cell":cell(13,rownum),
                "original_period_cells":"|".join(cell(c,rownum) for c in (3,5,7,9,11)),
                "original_period_counts":"|".join(map(str,totals)),
                "source_sha256":src333["sha256"],"original_statInfId":"000040366333",
                "absence_definition":"30 or more days of absence; truancy subject to MEXT classification, not all long absence",
                "adoption":"SOURCE_VERIFIED_CORRECTIONS_GATE_PENDING","recorded_at_jst":at})
if nat[0]["nonattendance_count"]+nat[1]["nonattendance_count"]!=nat[2]["nonattendance_count"]:
    raise ValueError("Elementary and middle school total is inconsistent")
if nat[2]["nonattendance_count"]!=353970:
    raise ValueError("Published MEXT 2024 corrected PDF count independent reference mismatch")
pref=[]
for rownum in range(6,54):
    row=t[rownum-1]
    if rownum==53:
        if row[0]!="00" or row[1]!="全国":raise ValueError("National prefecture source row mismatch")
    else:
        if str(row[0])!=f"{rownum-5:02d}":raise ValueError("Missing prefecture code")
    vals=[n(row,c) for c in range(3,23)]
    # 4 long-absence reasons and 3 ownership 5-column groups.
    if vals[0]!=sum(vals[1:5]):
        raise ValueError(f"reason categories don't sum {row[1]} {rownum}")
    if any(vals[c*5]!=sum(vals[c*5+1:c*5+5]) for c in range(4)):
        raise ValueError(f"per-ownership source total doesn't match reason sum: {rownum}")
    if vals[0]!=sum(vals[i] for i in (5,10,15)):
        raise ValueError(f"national/public/private counts discrepancy: {rownum}")
    if vals[3]!=sum(vals[i] for i in (8,13,18)):
        raise ValueError(f"national/public/private truancy discrepancy: {rownum}")
    pref.append({"fiscal_year":2024,"prefecture_code":str(row[0]),
                "prefecture":str(row[1]),"school":"junior_high",
                "long_absence_30d_count":vals[0],"sickness_long_absence":vals[1],
                "economic_reason_long_absence":vals[2],"truancy_30d_count":vals[3],
                "other_long_absence":vals[4],"unit":"persons",
                "source_row":rownum,"source_cells":"|".join(cell(c,rownum) for c in range(3,23)),
                "original_20_source_values":"|".join(map(str,vals)),
                "source_sha256":src344["sha256"],"original_statInfId":"000040366344",
                "adoption":"SOURCE_VERIFIED_CORRECTIONS_GATE_PENDING","recorded_at_jst":at})
p48=pref[-1]
if p48["prefecture"]!="全国" or len(pref)!=48:raise ValueError("Missing 47 prefectures plus Japan")
for key in ("long_absence_30d_count","sickness_long_absence","economic_reason_long_absence",
            "truancy_30d_count","other_long_absence"):
    if sum(v[key] for v in pref[:47])!=p48[key]:
        raise ValueError("47 prefectures don't sum national "+key)
if p48["truancy_30d_count"]!=nat[1]["nonattendance_count"]:
    raise ValueError("2024 middle school nonattendance not reconciled between 2 source tables")
def write(name,rows):
    with (META/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
write("c01_2024_national_school_absence_period_original_cells_20261201.csv",nat)
write("c01_2024_junior_high_prefecture_absence_reasons_original_cells_20261201.csv",pref)
report={"schema":"c01_fy2024_mext_national_prefecture_original_absence_counts_v1",
 "recorded_at_jst":at,"statistical_analysis":False,"official_statistic_code":"00400304",
 "school_counts":{z["school"]:z["nonattendance_count"] for z in nat},
 "school_period_bands_all_match":True,
 "prefectures_verified":47,"prefecture_and_national_rows":48,
 "prefecture_original_reasons_and_ownership_additivity":True,
 "prefecture_sum_matches_national":True,
 "junior_high_count_cross_table_matches":True,
 "primary_source_sha256":{"000040366333":src333["sha256"],"000040366344":src344["sha256"]},
 "source_notice":"Original e-Stat downloaded FY2024 source vs MEXT report revised January 16 2026; school total count 353970 matches 2026 published report. Detailed corrections still require table/field-specific audit.",
 "definitions":"MEXT school classification, 30+ day absence due to truancy distinct from total long-term absence including sickness/economic/other",
 "status":"SOURCE_CELLS_RECONCILED__HISTORICAL_CORRECTIONS_PENDING"}
(META/"c01_2024_national_prefecture_source_cell_reconciliation_20261201.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01：2024年度不登校・理由別長期欠席の全国・都道府県原Excelセル照合",
"",f"記録日時（日本時間）：{at}","",
"## 正規原資料",
"- e-Stat第4-1-2表（欠席期間別）：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040366333",
"- e-Stat第4-5-3表（中学校の都道府県別理由別）：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040366344",
"- 文科省2024年度本体修正版：https://www.mext.go.jp/content/20260116-mxt_jidou02-100002753_1_3.pdf",
"",
"## 結果",
f"- 小学校不登校 {nat[0]['nonattendance_count']:,}人、中学校不登校 {nat[1]['nonattendance_count']:,}人、合計 {nat[2]['nonattendance_count']:,}人（公表原表2024年度）。",
"- 欠席期間別5区分が各学校種の元総数と3/3組一致。",
f"- 中学校の理由別長期欠席者数 {p48['long_absence_30d_count']:,}人、そのうち不登校 {p48['truancy_30d_count']:,}人。病気・経済的理由・その他は別に保存。",
"- 都道府県47行＋全国1行の48件で、公表の理由別4分類・国公私立別内訳を原表の各行で照合。",
"- 47都道府県の各理由列の合計＝全国行、5分類すべて一致。中学校不登校の全国人数は独立するe-Statの欠席期間別表とも一致。",
"",
"## 研究への採用制限",
"- e-Statの2024年度元Excelと2026年1月16日改訂済の文科省PDFの一部セルまで一致するという保証はない。全国の小中計353,970人は本体公表値と整合。",
"- 2017～2023の旧年度は公表正誤表の適用範囲が未整理。旧年度値を2024年度と無条件につないだ増減率や疫学・因果評価を禁止。",
"- 30日以上欠席の『不登校』と、疾病・経済的理由・その他を含む長期欠席総数は別指標。長期欠席の原因を一括して『不登校』と呼ばない。",
"- e-Statの学籍・分母の学校種、調査年度、訂正日と原表の所在を保全。人数から欠席率を推定しない。",
"","元セル台帳：",
"- data/metadata/c01/c01_2024_national_school_absence_period_original_cells_20261201.csv",
"- data/metadata/c01/c01_2024_junior_high_prefecture_absence_reasons_original_cells_20261201.csv",
"- data/metadata/c01/c01_2024_national_prefecture_source_cell_reconciliation_20261201.json",
"",
"行政機関への照会・独自統計分析なし。"]
(DOC/"C01_FY2024_SCHOOL_PREFECTURE_OFFICIAL_COUNT_RECONCILIATION_20261201.md").write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"jst":at,"national":report["school_counts"],"prefecture_count":47,"national_middle_long_absence":p48["long_absence_30d_count"],"all_checks":"PASS"},ensure_ascii=False))
