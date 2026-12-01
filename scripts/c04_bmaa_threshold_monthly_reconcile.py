#!/usr/bin/env python3
"""C04: source-traceable 2017-2024 BMAA bankruptcies >=10M JPY.
This operation classifies published categories and compares source cells,
not research statistics, modelling, or causal inference. Preserve 2019 mismatch."""
import csv,json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
R=Path(__file__).resolve().parents[1]
P=R/"data/metadata/c04"
D=R/"docs"
source=P/"c04_bmaa_2017_2024_monthly_source_comparison_20261201.csv"
prev=P/"c04_2022_2024_monthly_bankruptcy_original_cells_20261201.csv"
annual=P/"c04_2017_2024_annual_source_cell_transcriptions_20261201.csv"
m=json.loads((P/"c04_bmaa_2017_2024_source_audit_20261201.json").read_text(encoding="utf-8"))
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
with source.open(newline="",encoding="utf-8-sig") as f: a=list(csv.DictReader(f))
with prev.open(newline="",encoding="utf-8-sig") as f: b=list(csv.DictReader(f))
with annual.open(newline="",encoding="utf-8-sig") as f: yr=list(csv.DictReader(f))
if len(a)!=96 or len(b)!=36:raise ValueError("Unexpected source comparison sizes")
ym_b={r["month"]:int(r["national_bankruptcies"]) for r in b}
annual_b={int(r["year"]):int(r["count"]) for r in yr if r["concept"]=="corporate_bankruptcy"}
if set(annual_b)!=set(range(2017,2025)):raise ValueError("Annual originals missing")
byyear=defaultdict(list)
rows=[]
monthly_matches=0
mismatches=[]
for r in a:
    key=r["yearmonth"]
    components=[int(v) for v in r["category_values"].split("|")]
    if len(components)!=7:raise ValueError("Missing one of 7 bankruptcy debt bands "+key)
    n=int(r["total"])
    if sum(components)!=n:raise ValueError("Debt bands don't total official reported subtotal "+key)
    eligible=sum(components[1:])
    if eligible!=n-components[0]:raise ValueError("Threshold subtotal inconsistent "+key)
    year=int(r["year"])
    byyear[year].append(key)
    if key in ym_b:
        if eligible!=ym_b[key]:
            mismatches.append({"month":key,"bmaa_excluding_below_10m":eligible,"whitepaper":ym_b[key]})
        else:monthly_matches+=1
    row={"yearmonth":key,"source_total_all_debt_bands":n,
        "below_10m_excluded":components[0],"bankruptcies_debt_at_least_10m":eligible,
        "definition":"BMAA nationally published monthly data; seven bands; sum 6 >=10m bands",
        "region":"Japan","count_unit":"cases","month_type":"calendar_month",
        "original_source_url":r["source_url"],"original_file_sha256":r["source_file_sha256"],
        "original_worksheet":r["sheet"],
        "total_source_cell":r["cell_total"],
        "sub_10m_source_cell":"E"+r["source_row"],
        "six_included_source_cells":"|".join(chr(c)+r["source_row"] for c in range(ord("F"),ord("L"))),
        "included_original_category_counts":"|".join(str(x) for x in components[1:]),
        "source_row":r["source_row"],
        "verification_status":"CATEGORY_SOURCE_VERIFIED__YEAR2019_CONFLICT_PENDING" if year==2019 else "CATEGORY_SOURCE_VERIFIED__NO_KNOWN_CONFLICT",
        "formal_adoption":"HOLD","recorded_at_jst":at}
    rows.append(row)
expected=[f"{y}-{mo:02d}" for y in range(2017,2025) for mo in range(1,13)]
if [r["yearmonth"] for r in rows]!=expected:raise ValueError("96-month coverage or ordering problem")
if monthly_matches!=36 or mismatches:raise ValueError("2022-2024 Whitepaper direct monthly reconciliation failed "+repr(mismatches))
annual_compare=[]
for year in range(2017,2025):
    if len(byyear[year])!=12:raise ValueError("Some year not covered")
    c=sum(r["bankruptcies_debt_at_least_10m"] for r in rows if r["yearmonth"].startswith(str(year)))
    d=annual_b[year]
    annual_compare.append({"year":year,"monthly_sum_from_bmaa":c,"official_tsr_calendar_year":d,
                           "difference":c-d,"status":"MATCH" if c==d else "UNRESOLVED_SOURCE_VERSION_OR_DEFINITION_DIFFERENCE"})
notmatch=[x for x in annual_compare if x["status"]!="MATCH"]
if len(notmatch)!=1 or notmatch[0]["year"]!=2019 or notmatch[0]["difference"]!=1:
    raise ValueError("Unexpected annual discrepancies "+repr(notmatch))
out=P/"c04_bmaa_2017_2024_96month_debt_threshold_source_cells_20261201.csv"
with out.open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
result={"schema":"c04_bmaa_96month_10m_plus_source_comparison_v1",
        "recorded_at_jst":at,
        "original_bmaa_sha256":m["source_metadata"]["national_debt_band_counts"]["sha256"],
        "original_source_url":"https://docs.google.com/spreadsheets/d/1Jkf_kPS2fbN5dObwn3s2aNVh4q-1O6Lj/edit",
        "publisher_source":"https://ri.bmaa.jp/home/tosan/datasheets",
        "months":96,"period":"2017-01 through 2024-12","included_six_categories":True,
        "sum_published_bands_matches_total":True,
        "source_monthly_crosscheck":{"months":36,"exact_matches":monthly_matches,"mismatches":mismatches,
        "other_source":"data/metadata/c04/c04_2022_2024_monthly_bankruptcy_original_cells_20261201.csv"},
        "annual_comparison":annual_compare,"annual_match_count":7,
        "annual_unresolved":[x for x in annual_compare if x["status"]!="MATCH"],
        "original_xlsx_redistributed":False,
        "conclusion":"96 source-traceable eligible-month figures recorded, distinct original source; 2019 discrepancy +1 preserved. Not fully unconditionally adopted.",
        "statistics_or_causal_analysis":False,"formal_adoption":"HOLD"}
(P/"c04_bmaa_2017_2024_96month_debt_threshold_audit_20261201.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
"# C04 全国2017～2024年96か月：負債1,000万円以上の原資料区分照合",
"",f"記録日時（日本時間）：{at}","",
"元公開原表：企業共済協会『負債規模別倒産件数』 https://ri.bmaa.jp/home/tosan/datasheets",
"原表：Google Sheets https://docs.google.com/spreadsheets/d/1Jkf_kPS2fbN5dObwn3s2aNVh4q-1O6Lj/edit",
"比較原資料：中小企業庁2025年版中小企業白書 https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html",
"",
"## 実施手順",
"公表された月次小計には**負債1,000万円未満**の倒産が含まれていたため、TSRの1,000万円以上の定義と一致しなかった。",
"原表に掲載された7つの負債規模区分から、1,000万円未満1区分を除き、残る6区分を合算した公表事実を別列に記録。元の各区分セル、表中行番号、原表SHA256、原本URLを保持。",
"2017-01～2024-12：96か月×7負債規模区分の欠落なし。",
"",
"## 独立原資料との数値一致",
"- **2022～2024年の各月36/36一致**：第1-1-61図の従業員規模別6区分の合計と、企業共済協会の負債規模別6区分からの再構築値が月ごとに一致。",
"- **2017～2024年の8年中7年で年次合計一致**：原白書第1-1-60図の暦年数値と照合。",
"- **2019年に1件差**：BMAA 8,384件、白書8,383件。原因となるデータの改訂・集計定義は未確定。勝手に1件を減らしたり2019年だけ年次総数で按分したりしない。",
"- BMAAの元の小計から各年の1000万円未満倒産を除くと7年一致する一方、元の小計をそのままTSR数値として採用するとすべての年に差が生じる。",
"",
"## 研究上の品質ゲート",
"- 2019年の年次不一致を保留とし、それ以外も同一統計体系であることの形式的証明とは区別する。",
"- 2022～2024の独立資料による月次36件一致は統計的な政策効果を意味しない。",
"- 二つの独立公表版で数値が合致しても集計の観測過程の完全独立性を保証しない。両出典の元調査は東京商工リサーチに由来しうる。",
"- 原本Excelは第三者再配布条件未確認につき公開GitHubへ複製しない。出典・SHA256・セル対応・復元コードのみ保存。",
"- 行政機関への照会・統計分析なし、正式採用保留。",
"",
"## 機械可読の結果",
"- data/metadata/c04/c04_bmaa_2017_2024_96month_debt_threshold_source_cells_20261201.csv",
"- data/metadata/c04/c04_bmaa_2017_2024_96month_debt_threshold_audit_20261201.json",
"","次工程：2019年の版・訂正履歴の公開原資料調査。並行して月次休廃業・解散の調査の有無を明確に区分し、入手できなければH01/H02へ移行する。"]
(D/"C04_BMAA_96MONTH_THRESHOLD_RECONCILIATION_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":at,"months":96,"monthly_matched":monthly_matches,
                   "yearly_matched":7,"unresolved":notmatch},ensure_ascii=False))
