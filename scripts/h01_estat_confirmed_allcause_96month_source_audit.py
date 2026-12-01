#!/usr/bin/env python3
"""H01 official e-Stat table 5-4: source-cell extraction, not statistical analysis."""
import csv,hashlib,json,re
from decimal import Decimal
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
root=Path(__file__).resolve().parents[1]
raw=root/"data/raw/mortality/h01/h01_estat_5_4_000040502537_csv_primary.csv"
out=root/"data/metadata/h01";docs=root/"docs"
sha="282c778f438725ade2170ff290584b5f53365ee3ad02d5bc0fbfabfc26c44d40"
source_url="https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040502537&fileKind=1"
recorded=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
data=raw.read_bytes()
assert len(data)==6090 and hashlib.sha256(data).hexdigest()==sha
rows=list(csv.reader(data.decode("cp932").splitlines()))
assert rows[0][0].startswith("令和７年") and "第５．４表" in rows[1][0]
head=next(i for i,r in enumerate(rows) if len(r)>14 and r[0]=="年次" and r[2]=="総数")
assert rows[head][3:15]==["１月","２月","３月","４月","５月","６月","７月","８月","９月","10月","11月","12月"]
def integral(s):
    s=s.strip()
    assert re.fullmatch(r"\d+(?:\.0+)?",s),"invalid death-count "+repr(s)
    d=Decimal(s)
    assert d==d.to_integral_value() and d>=0
    return int(d)
monthly=[];years=[];section=None
for i,row in enumerate(rows):
    if i<=head or not row:continue
    if row[0]=="死亡数":section="counts"
    if row[0]=="死亡率":section="rate"
    if section!="counts" or len(row)<16 or not row[1].strip().isdigit():continue
    year=int(row[1])
    if year not in range(2017,2025):continue
    annual=integral(row[2])
    vals=[integral(s) for s in row[3:15]]
    assert row[15].strip() in ("-","0","")
    assert sum(vals)==annual,"year mismatch "+str(year)
    years.append({"year":year,"annual_total":annual,"sum_months":sum(vals),"original_annual_cell":f"C{i+1}","source_row":i+1,"status":"PASS"})
    for month,n in enumerate(vals,1):
        monthly.append({"yearmonth":f"{year}-{month:02d}","year":year,"month":month,"confirmed_allcause_deaths":n,
          "region":"Japan","date_basis":"month_of_death","unit":"persons",
          "source_report_year":2025,"original_table_id":"0003411651","original_file_id":"000040502537",
          "original_csv_line":i+1,"source_month_cell":f"{chr(67+month)}{i+1}",
          "annual_source_cell":f"C{i+1}","original_url":source_url,
          "source_sha256":sha,"adoption":"SOURCE_VERIFIED_ANALYSIS_HOLD","recorded_at_jst":recorded})
expected={2017:1340567,2018:1362470,2019:1381093,2020:1372755,2021:1439856,2022:1569050,2023:1576016,2024:1605378}
assert len(monthly)==96 and len(years)==8 and [x["year"] for x in years]==list(expected)
assert all(x["annual_total"]==expected[x["year"]] for x in years)
assert len({x["yearmonth"] for x in monthly})==96
out.mkdir(parents=True,exist_ok=True)
name="h01_estat_confirmed_allcause_2017_2024_monthly_20261201"
with (out/(name+".csv")).open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(monthly[0]));w.writeheader();w.writerows(monthly)
manifest={"schema":"h01_estat_2025_report_2017_24_confirmed_death_months_v1",
"recorded_at_jst":recorded,"source_url":source_url,"original_report_year":2025,
"original_path":str(raw.relative_to(root)),"original_sha256":sha,"original_bytes":len(data),
"months":96,"years":8,"yearwise_12_month_sum_verified":years,
"unknown_month":"original '-' or blank; no imputation; all 8 years reconciled",
"status":"SOURCE_VERIFIED__STUDY_ANALYSIS_HOLD","statistical_analysis":False,
"definitions":"Confirmed vital statistics by death month; not COVID-reported deaths or modeled excess deaths."}
(out/(name+".json")).write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
"# H01：人口動態統計の全国月別確定死亡数96セル原表照合",
"",f"記録日時（日本時間）：{recorded}","",
"公式原本："+source_url,"統計表：https://www.e-stat.go.jp/dbview?sid=0003411651",
"配布年次：2025年版。2017～2024暦年を同一原本から抽出。SHA256："+sha,
"",
"死亡数行の月別12セル×8年＝96件。重複年月0、欠けた月0、各年の12月合計と同じ表の年計8/8一致。",
"後続の人口千対死亡率は抽出しない。死亡月と受理月を同一視しない。",
"2017年は政府が掲示する都道府県報告漏れの再集計済み2025年版を利用。",
"2026-11-19訂正は死亡上巻5-3表の告知であり、本5-4表の訂正とはしない。",
"",
"原CSV：data/raw/mortality/h01/h01_estat_5_4_000040502537_csv_primary.csv",
"転記：data/metadata/h01/"+name+".csv",
"監査：data/metadata/h01/"+name+".json",
"",
"この検査は原資料のセル転記と同表内の整合性確認であり、別の独立ソースの数値確認・超過死亡推定・疫学分析は実施していない。",
"正式研究分析は保留。行政機関への照会なし。"]
(docs/"H01_CONFIRMED_ALLCAUSE_2017_2024_96MONTH_SOURCE_AUDIT_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":recorded,"monthly_cells":len(monthly),"verified_years":len(years),"annual_totals":expected},ensure_ascii=False))
