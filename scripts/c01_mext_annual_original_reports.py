#!/usr/bin/env python3
"""C01: preserve MEXT original annual school absenteeism source PDF binaries (FY2017-2024).
Only source acquisition, byte-integrity, page/header/provenance checks.
No numerical adoption, cross-year combination, estimation or policy analysis.
"""
from __future__ import annotations
import hashlib,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests,fitz

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/education/c01"
META=ROOT/"data/metadata/c01"
DOC=ROOT/"docs"
RAW.mkdir(parents=True,exist_ok=True);META.mkdir(parents=True,exist_ok=True)
SOURCES={
 2017:"https://www.mext.go.jp/component/a_menu/education/detail/__icsFiles/afieldfile/2019/10/25/1412082-29.pdf",
 2018:"https://www.mext.go.jp/component/a_menu/education/detail/__icsFiles/afieldfile/2019/10/25/1412082-30.pdf",
 2019:"https://www.mext.go.jp/content/20211008-mext_jidou01-100002753_01.pdf",
 2020:"https://www.mext.go.jp/content/20211007-mxt_jidou01-100002753_1.pdf",
 2021:"https://www.mext.go.jp/content/20221021-mxt_jidou02-100002753_1.pdf",
 2022:"https://www.mext.go.jp/content/20231004-mxt_jidou01-100002753_1.pdf",
 2023:"https://www.mext.go.jp/content/20241031-mxt_jidou02-100002753_1_2.pdf",
 2024:"https://www.mext.go.jp/content/20260116-mxt_jidou02-100002753_1_3.pdf"
}
def now():
 return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (public Japanese education source-provenance audit)","Accept":"application/pdf,*/*"})
manifest={"schema":"c01_mext_absenteeism_annual_report_eight_original_pdf_audit_v1",
 "recorded_at_jst":now(),"publisher":"Ministry of Education, Culture, Sports, Science and Technology (MEXT)",
 "official_index":"https://www.mext.go.jp/a_menu/shotou/seitoshidou/1302902.htm",
 "source_years":list(range(2017,2025)),"documents":[],
 "statistical_analysis":False,"adoption":"ORIGINAL_REPORTS_ARCHIVED__TABLE_DEFINITIONS_NOT_RECONCILED"}
for year,url in SOURCES.items():
    rec={"fiscal_year":year,"official_url":url,"checked_at_jst":now(),"http":None,
         "bytes":None,"sha256":None,"pages":None,"raw_path":None,
         "first_page_text_excerpt":None,"text_extractability":"UNVERIFIED","error":None}
    try:
        response=session.get(url,timeout=60)
        rec["http"]=response.status_code
        response.raise_for_status()
        data=response.content
        if not data.startswith(b"%PDF"):raise ValueError("MEXT endpoint did not return a PDF")
        doc=fitz.open(stream=data,filetype="pdf")
        pages=len(doc)
        if not 40<=pages<=400:raise ValueError("Unexpected original report page count")
        extracted="\n".join(doc[p].get_text("text") for p in range(min(5,pages)))
        doc.close()
        rec["first_page_text_excerpt"]=extracted[:440]
        rec["text_extractability"]="TEXT_LAYER_PRESENT" if len(extracted.strip())>100 else "TEXT_LAYER_WEAK__CHECK_PAGE_IMAGES"
        output=RAW/f"mext_school_guidance_absenteeism_fy{year}_published_report.pdf"
        output.write_bytes(data)
        rec.update({"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),
                    "pages":pages,"raw_path":str(output.relative_to(ROOT))})
    except Exception as e:
        rec["error"]=type(e).__name__+": "+str(e)[:240]
    manifest["documents"].append(rec)
    print(json.dumps({"year":year,"http":rec["http"],"bytes":rec["bytes"],
                      "pages":rec["pages"],"sha256":rec["sha256"],"error":rec["error"]},ensure_ascii=False))
manifest["recorded_at_jst"]=now()
manifest["source_download_success_count"]=sum(x["raw_path"] is not None for x in manifest["documents"])
manifest["source_download_failed_years"]=[x["fiscal_year"] for x in manifest["documents"] if not x["raw_path"]]
(META/"c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").write_text(
 json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01：2017～2024年度の文科省『児童生徒の問題行動・不登校等生徒指導上の諸課題に関する調査』の年次原本取得",
"","記録日時（日本時間）："+manifest["recorded_at_jst"],
"","一次公表一覧：https://www.mext.go.jp/a_menu/shotou/seitoshidou/1302902.htm",
"","## 各年度公式PDF原本と証拠","",
"| 調査年度 | 正本URL | 原本bytes | ページ | SHA256 |","|---|---|---:|---:|---|"]
for x in manifest["documents"]:
    md.append(f"| {x['fiscal_year']} | {x['official_url']} | {x['bytes'] or '未取得'} | {x['pages'] or '未取得'} | {x['sha256'] or '未取得'} |")
md+=["",
 f"原本取得成功：{manifest['source_download_success_count']}/8。未取得年度：{manifest['source_download_failed_years']}。",
 "2024年度版は2026-01-16に修正したPDFで、調査年度と公表・修正日を別管理。2017・2018年度も現行MEXTの公表リンクから取得した過年度原本を優先する。",
 "今回の検証は各年度の原PDFバイト、SHA256、ページ数、先頭ページのテキスト層の存在だけ。**不登校件数の抽出・欠席理由の分類・増減の分析・正式採用はまだ行わない**。",
 "小中学校と高等学校の不登校・長期欠席は別の表、30日以上欠席の定義、病気とその他の扱い、学校種・年度ごとの母集団、2020年度のCOVID特例と訂正履歴は後続の品質監査対象。",
 "一次表の公表年と改訂の記録：https://www.mext.go.jp/a_menu/shotou/seitoshidou/1300356_00003.htm",
 "GitHubの原本保存先：data/raw/education/c01/",
 "監査JSON：data/metadata/c01/c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json",
 "行政機関への照会なし、新規研究の統計分析なし。"]
(DOC/"C01_2017_2024_MEXT_ANNUAL_REPORTS_ORIGINAL_PROVENANCE_20261201.md").write_text("\n".join(md)+"\n",encoding="utf-8")
if manifest["source_download_success_count"]!=8:
    raise RuntimeError("C01 original report acquisition incomplete: "+repr(manifest["source_download_failed_years"]))
