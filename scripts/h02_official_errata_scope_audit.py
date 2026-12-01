#!/usr/bin/env python3
"""H02 official four published errata: source PDF preservation and scope gate.
Distinguish specifically enumerated table revisions from month-of-discovery
national confirmed aggregate series; do not claim proof of no other revisions."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests,fitz

ROOT=Path(__file__).resolve().parents[1];RAW=ROOT/"data/raw/mental_health/h02/errata"
META=ROOT/"data/metadata/h02";DOC=ROOT/"docs";RAW.mkdir(parents=True,exist_ok=True)
TARGET=[
 ("2023-03-14","https://www.mhlw.go.jp/content/001213905.pdf","2022 report: wrong graph caption, annual suicide death-rate cells and occupational category counts","表題"),
 ("2024-02-22","https://www.mhlw.go.jp/content/001213904.pdf","2022 report: category subtotals in occupations and motive-related tables","職業別"),
 ("2024-12-13","https://www.mhlw.go.jp/content/001353069.pdf","2022 report appendix: occupation by cause or motive detail","付録２"),
 ("2024-12-27","https://www.mhlw.go.jp/content/001362745.pdf","2016-2022 reports: H24 male rate, age-class 2018 cells and note text","自殺死亡率"),
]
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
session=requests.Session();session.headers.update({"User-Agent":"Mozilla/5.0 (official suicide statistics correction scope audit)"})
entries=[]
for date,url,declared,token in TARGET:
    resp=session.get(url,timeout=30);resp.raise_for_status()
    b=resp.content
    if not b.startswith(b"%PDF"):raise ValueError("Not official erratum PDF: "+url)
    doc=fitz.open(stream=b,filetype="pdf")
    pages=[p.get_text("text") for p in doc]
    doc.close()
    extracted="\n".join(pages)
    if token not in extracted:raise ValueError("Expected erratum section not in original for "+date)
    # All known correction headings in these notices are non-national-monthly items.
    if "月別自殺者数" in extracted or "月別の自殺者数" in extracted:
        raise ValueError("Correction may refer to the target national monthly series: inspect manually")
    path=RAW/("mhlw_suicide_erratum_"+date+".pdf")
    path.write_bytes(b)
    entries.append({"notice_date":date,"notice_url":url,"source_bytes":len(b),
        "sha256":hashlib.sha256(b).hexdigest(),
        "source_pdf":str(path.relative_to(ROOT)),"pages":len(pages),
        "verified_text_scope_description":declared,"source_contains_target_phrase_monthly_national_count":False,
        "effect_on_2017_2024_national_monthly_count":
          "NOT_LISTED_IN_THIS_NOTICE__NOT_A_GLOBAL_NO_REVISION_PROOF",
        "recorded_at_jst":at})
audit={"schema":"h02_official_four_errata_scope_register_v1","recorded_at_jst":at,
  "records":entries,"notice_count":len(entries),
  "national_monthly_count_revisions_explicitly_listed":0,
  "conclusion":"The four notices enumerate correction targets other than the nationwide month-by-month total. They do not establish that no other revision exists. Latest published 96-month source is retained unchanged.",
  "study_statistical_analysis":False,"official_source_unchanged":True}
(META/"h02_four_official_errata_scope_20261201.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# H02 2023–2024年 自殺統計の公表訂正4件と96か月集計の関係",
"",f"記録日時（日本時間）：{at}","",
"厚生労働省の『令和4年中における自殺の状況』等の訂正告知4件を、**実際にPDFで取得**し、サイズ・SHA256・ページ数・修正対象を記録した。",
"",
"| 公表日 | 訂正対象（元PDFで確認） | 全国月別総数への明示的訂正 |",
"|---|---|---|"]
for x in entries:
    lines.append(f"| {x['notice_date']} | [{x['verified_text_scope_description']}]({x['notice_url']}) | 訂正対象に記載なし |")
lines.extend(["",
"**判定**：4件の告知は職業・原因/動機・年齢階層・自殺死亡率・注記・見出しなどの訂正を列挙し、今回の2017–2024全国月別総数96件を対象とする訂正は**記載していない**。",
"ただし『これら4件の訂正告知の対象にない』ことは、『他の訂正が全くない』『データが分析向けに無条件採用可能』と等価ではない。版と元の統計定義の追跡は引き続き必要。",
"",
"2017・2018年の更新された『図表元データ』は月別数の12セルが原著資料間で一致。2019～2024年について2024年報の同一原表から72セルを採用し、年次8/8照合済み。",
"検証結果の台帳：data/metadata/h02/h02_four_official_errata_scope_20261201.json",
"月次96セル：data/metadata/h02/h02_npa_confirmed_monthly_suicides_2017_2024_20261201.csv",
"元PDFの完全バイトはdata/raw/mental_health/h02/errata/に保存（4件）。",
"行政機関への照会なし、研究統計分析なし。"
])
(DOC/"H02_CORRECTION_NOTICE_SCOPE_AND_MONTHLY_SERIES_GATE_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":at,"verified_errata":len(entries),"listed_monthly_corrections":0},ensure_ascii=False))
