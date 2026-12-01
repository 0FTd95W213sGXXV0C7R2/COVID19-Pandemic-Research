#!/usr/bin/env python3
"""H02: extract official 2017-2024 confirmed national monthly suicide counts.
Primary PDFs are byte-hash pinned. No smoothing, causality or cross-series merge.
Fail closed on missing pages, altered table text, annual mismatch or coverage gaps."""
import csv,hashlib,json,re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/mental_health/h02"
META=ROOT/"data/metadata/h02"
DOC=ROOT/"docs"
source_manifest=json.loads((META/"h02_official_2017_2018_chart_and_2024_pdf_probe_20261201.json").read_text(encoding="utf-8"))
source={x["tag"]:x for x in source_manifest["sources"]}
expected={
 "2017_chart":("mhlw_2017_chart.pdf","104fe90a6d25f9c5c246c84b85144b937ef730463133ecb1b2bddaa340bf3633",2),
 "2018_chart":("mhlw_2018_chart.pdf","f7db6b261c21e25469dd24c3fa2fdc40bde909dcf6665c4019cee10d2e675d67",2),
 "npa_2024":("npa_2024_annual_confirmed_report.pdf","6be72a5d166e91da78c9b8d75cd332713e9c2b51dc16ad5366b35d3d48222965",9)}
docs={}
for tag,(filename,sha,page) in expected.items():
    b=(RAW/filename).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha,"source SHA drift "+tag
    assert source[tag]["sha256"]==sha and source[tag]["bytes"]==len(b)
    pdf=fitz.open(stream=b,filetype="pdf")
    assert len(pdf)>page and pdf[page].get_text().strip()
    docs[tag]=pdf
def extract(tag,page,block,year,strip_prefix=None):
    blocks=docs[tag][page].get_text("blocks")
    text=blocks[block][4]
    chunks=[x.strip() for x in text.splitlines() if x.strip()]
    if strip_prefix is not None:
        assert chunks[0]==strip_prefix,"changed sex label"
        chunks=chunks[1:]
    if len(chunks)!=12:
        raise ValueError(f"{year} expected 12 monthly published cells in block {block}: {chunks}")
    out=[]
    for s in chunks:
        if not re.fullmatch(r"\d{1,3}(?:,\d{3})?|\d{3,5}",s):
            raise ValueError(f"{year} non-count token {s!r}")
        n=int(s.replace(",",""))
        if not 0<=n<=100000:raise ValueError("invalid published death count")
        out.append(n)
    return out
monthly={}
row_sources={}
monthly[2017]=extract("2017_chart",2,2,2017)
row_sources[2017]=("2017_chart",2,2)
monthly[2018]=extract("2018_chart",2,2,2018)
row_sources[2018]=("2018_chart",2,2)
if extract("2018_chart",2,4,2017)!=monthly[2017]:
    raise ValueError("2017 monthly totals differ between two original MHLW releases")
for year in range(2019,2025):
    block=year-2018
    monthly[year]=extract("npa_2024",9,block,year)
    row_sources[year]=("npa_2024",9,block)
male=extract("npa_2024",9,7,2024,"男性")
female=extract("npa_2024",9,8,2024,"女性")
if any(a+b!=c for a,b,c in zip(male,female,monthly[2024])):
    raise ValueError("Published 2024 sex counts do not reconcile with the total for each month")
# These published annual confirmed totals are referenced by the original official source reports.
official_annual={2017:21321,2018:20840,2019:20169,2020:21081,2021:21007,2022:21881,2023:21837,2024:20320}
year_checks=[]
for year in range(2017,2025):
    annual=sum(monthly[year])
    if annual!=official_annual[year]:
        raise ValueError(f"{year}: source months {annual} != annual confirmed {official_annual[year]}")
    year_checks.append({"year":year,"sum_of_original_monthly_cells":annual,
         "confirmed_official_annual_count":official_annual[year],"status":"PASS",
         "source_tag":row_sources[year][0],"pdf_page_index":row_sources[year][1],
         "original_block_index":row_sources[year][2]})
recorded=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
rows=[]
for year in range(2017,2025):
    tag,page,block=row_sources[year]
    for month,n in enumerate(monthly[year],1):
        rows.append({"yearmonth":f"{year}-{month:02d}","year":year,"month":month,
          "suicide_deaths_npa":n,"region":"Japan","definition":"NPA/MHLW national suicide statistics; found-date basis",
          "count_unit":"persons","statistic_version":"annual_confirmed",
          "source_publication_year":2017 if tag=="2017_chart" else 2018 if tag=="2018_chart" else 2024,
          "source_original_pdf":source[tag]["raw_path"],"source_url":source[tag]["source_url"],
          "source_sha256":source[tag]["sha256"],"source_page_1based":page+1,
          "source_text_block_index_0based":block,
          "source_cell_month_index":month,"status":"OFFICIAL_SOURCE_CELL_RECONCILED__ANALYSIS_HOLD",
          "recorded_at_jst":recorded})
for doc in docs.values():doc.close()
if len(rows)!=96 or len({r["yearmonth"] for r in rows})!=96:
    raise ValueError("96-month source extraction incomplete or duplicates")
base="h02_npa_confirmed_monthly_suicides_2017_2024_20261201"
with (META/(base+".csv")).open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
audit={"schema":"h02_npa_mhlw_original_pdf_2017_24_national_months_v1",
 "recorded_at_jst":recorded,"months":96,"years":8,"first_month":"2017-01","last_month":"2024-12",
 "yearly_confirmed_total_checks":year_checks,"year_sum_matches":8,
 "duplicate_months":0,"missing_months":0,"cross_report_2017_months_match":True,
 "2024_male_female_monthly_check":"PASS_12_OF_12",
 "raw_source_sha256":{tag:v[1] for tag,v in expected.items()},
 "source_change_notice":"MHLW 2024-12-27 correction for 2016–2022 suicide data exists. Current listed PDFs (2017/18 MHLW chart data and 2024 NPA annual) verified; exact correction impact on month-by-month totals remains to be independently audited.",
 "population_difference":"Police/NPA found-date national suicide record includes foreign residents, unlike MHLW vital-statistics Japan-national death date.",
 "no_interpolation":True,"no_statistical_analysis":True,
 "formal_research_adoption":"SOURCE_VERIFIED_AND_RECONCILED__REVISION_AND_DEFINITION_GATE_PENDING"}
(META/(base+".json")).write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
"# H02：警察庁自殺統計の月別確定数2017～2024、全国96か月の一次原表監査",
"",f"記録日時（日本時間）：{recorded}","",
"## 一次原本の対応",
"- 2017年：厚生労働省が公開する平成29年の『図表元データ』PDF（原表p.3）。https://www.mhlw.go.jp/content/001362224.pdf",
"- 2018年：厚生労働省が公開する平成30年の『図表元データ』PDF（原表p.3）。https://www.mhlw.go.jp/content/001362226.pdf",
"- 2019～2024年：警察庁2024年『令和６年中における自殺の状況』PDF（原表p.10、図表2-3の表。印刷ページは8）。https://www.npa.go.jp/safetylife/seianki/jisatsu/R07/R6jisatsunojoukyou.pdf",
"PDF原本3本の出典URL・サイズ・SHA256は data/metadata/h02/h02_official_2017_2018_chart_and_2024_pdf_probe_20261201.json に収録し、PDFもGitHubに保全済み。",
"",
"## 結果と品質ゲート",
"- 発見日ベースの全国月別自殺者数：**2017-01～2024-12、96か月**。月の欠落0、重複0。",
"- 年12か月の合計が年次公表確定値と**8/8年一致**。2017年の12か月について2017版と2018版の2つの政府原表が**12/12一致**。",
"- 2024年の男女別月次値を合計した数値が、同じ表の総数と**12/12一致**。",
"- 原PDF上の位置（ページ番号、テキストブロック番号、月番号）を各CSV行に保持。PDFを画像閲覧したのは2017・2018のp.3、2024のp.10。画像のピクセル単位・全セル独立OCR検証とは区別する。",
"- **注意：2016～2022年について2024年12月27日に訂正告知**がある。現在公開されるPDFに掲載の96値を原本として保存したが、全対象表と訂正表のセル単位照合は未完了。元値を手作業で改変せず、版の差異を保留。",
"- 警察庁の発見日ベースの統計と厚労省の人口動態統計の死亡日ベース（日本人のみ）は異なり、相互代用しない。",
"",
"## 再現・対象の制限",
"- 原本SHA256が既定と一致しなければプログラムは停止。3原本とも生ファイルは変更しない。",
"- 月別・年間の公式掲載人数の取り出し、公開原表同士の突合のみを行う。政策・感染症との相関分析や因果推定は行わない。",
"- 記録：data/metadata/h02/"+base+".csv / "+base+".json",
"- 検証コード：scripts/h02_npa_monthly_confirmed_96month_audit.py",
"- 行政機関への照会なし。正式採用は訂正影響や系列の母集団定義を確認するまで保留。"
]
(DOC/"H02_CONFIRMED_SUICIDE_2017_2024_MONTHLY_96_SOURCE_AUDIT_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":recorded,"months":len(rows),"annual_matches":len(year_checks),
"crosscheck_2017":"PASS","crosscheck_2024_sex":"PASS","years":official_annual},ensure_ascii=False))
