#!/usr/bin/env python3
"""Screen all 102 archived FDMA PDF pages for exception markings.

This is page-by-page visual-layer geometry + text/object inspection.
It is NOT human inspection and does not attest that images have no hidden text.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date,datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz
ROOT=Path(__file__).resolve().parents[1]
PDFS=ROOT/"data/raw/fdma/weekly_pdf_2024fy"
META=ROOT/"data/metadata/a01"
DOCS=ROOT/"docs"
NAME="fdma_2024fy_all_pages_exception_inspection_20261201"
COLUMNS=["week_start","page_number","pdf_sha256","page_width","page_height","text_chars",
         "words_count","image_objects","vector_drawing_objects","annotation_count",
         "revision_terms","rights_terms","provisional_terms","page_has_ocr_only_risk",
         "status","error"]
TERMS={
 "revision_terms":["訂正","修正","差替","差し替え","改訂","正誤"],
 "rights_terms":["著作権","利用規約","転載","複製禁止","無断転載","CCBY","クリエイティブ・コモンズ","第三者の権利"],
 "provisional_terms":["速報値","暫定値","確定値"],
}
def now(): return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def audit():
    expected=[(date(2024,4,8)+timedelta(weeks=i)).isoformat() for i in range(51)]
    records={}
    for p in sorted(META.glob("fdma_2024fy_pdf_binary_manifest_*.json")):
        for r in json.loads(p.read_text(encoding="utf-8"))["records"]:
            if r["week_start"] in records: raise ValueError("duplicate manifest week")
            records[r["week_start"]]=r
    if sorted(records)!=expected: raise ValueError("manifest coverage invalid")
    details=[]
    for week in expected:
        entry=records[week]
        pdf=(PDFS/f"fdma_{week}.pdf").read_bytes()
        sha=hashlib.sha256(pdf).hexdigest()
        if sha!=entry["sha256"]: raise ValueError("archived source PDF hash mismatch: "+week)
        with fitz.open(stream=pdf,filetype="pdf") as d:
            if len(d)!=2: raise ValueError(f"Expected exactly two pages: {week}")
            for pi,page in enumerate(d,1):
                o={k:"" for k in COLUMNS}
                o.update(week_start=week,page_number=pi,pdf_sha256=sha)
                try:
                    text=page.get_text("text",sort=True)
                    normalized=re.sub(r"\s+","",text).lower()
                    o.update(page_width=round(page.rect.width,2),page_height=round(page.rect.height,2),
                             text_chars=len(text),words_count=len(page.get_text("words")),
                             image_objects=len(page.get_images(full=True)),
                             vector_drawing_objects=len(page.get_drawings()),
                             annotation_count=len(list(page.annots() or [])))
                    for col,terms in TERMS.items():
                        o[col]="|".join(t for t in terms if t.replace(" ","").lower() in normalized)
                    o["page_has_ocr_only_risk"]=str(len(text.strip())<40 or len(page.get_images(full=True))>0).lower()
                    o["status"]="SCREENED"
                except Exception as err:
                    o["status"]="ERROR";o["error"]=repr(err)
                details.append(o)
    with (META/(NAME+".csv")).open("w",newline="",encoding="utf-8") as f:
        wr=csv.DictWriter(f,fieldnames=COLUMNS);wr.writeheader();wr.writerows(details)
    c=Counter(r["status"] for r in details)
    findings={name:[f"{r['week_start']}:p{r['page_number']}" for r in details if r[name]]
              for name in ("revision_terms","rights_terms","provisional_terms")}
    flagged=[r for r in details if r["page_has_ocr_only_risk"]=="true" or r["status"]=="ERROR"]
    summary={"schema":"a01_fdma_all_pages_exception_inspection_v1",
        "recorded_at_jst":now(),"expected_pages":102,"pages_scanned":len(details),
        "statuses":dict(c),"revision_marker_pages":findings["revision_terms"],
        "rights_marker_pages":findings["rights_terms"],
        "provisional_marker_pages":findings["provisional_terms"],
        "image_or_low_text_risk_pages":[f"{r['week_start']}:p{r['page_number']}" for r in flagged],
        "human_visual_review":0,"formal_adoption":0,
        "scope":"Page-level extractable text, page geometry, embedded image objects, vector drawings, annotations; no full-image human review.",
        "limitations":"Text extraction and structural image inspection cannot rule out notices drawn as vectors, embedded text outlines or raster content. Absence of keyword is not absence of historical correction."}
    (META/(NAME+".json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report=(
        "# A01 2024年度原PDF 全102ページの例外注記・レイアウト構造検査\n\n"
        f"記録日時（日本時間）：{summary['recorded_at_jst']}\n\n"
        f"対象：51週×各2ページ、計{len(details)}ページ。検査状態：{dict(c)}。\n\n"
        f"訂正関連語のあるページ：{len(findings['revision_terms'])}、権利関連語のあるページ：{len(findings['rights_terms'])}、速報・暫定等のあるページ：{len(findings['provisional_terms'])}。\n\n"
        f"テキスト量が少ない・画像オブジェクトあり等の要注意ページ数：{len(flagged)}。\n\n"
        "## 検査方法と限界\n"
        "各ページの文字層、寸法、ワード数、埋込み画像数、ベクトル描画オブジェクト数、PDF注釈数を取得した。"
        "**この検査は人間の独立目視確認ではなく、全ページ画像を人間が読んだとも主張しない。** "
        "画像にしか含まれない条件や、字形をベクトル図形として描いた注記は判別できない。"
        "公表前からの過去の訂正履歴は未確定のまま。\n\n"
        "結果CSV：data/metadata/a01/"+NAME+".csv\n\n"
        "正式採用0件、既存CSV・PDF・PNGおよび human_visual_verified=false、review_decision=PENDING を維持する。\n"
    )
    (DOCS/"A01_FDMA_2024FY_ALL_PAGES_EXCEPTION_INSPECTION_20261201.md").write_text(report,encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k not in ("provisional_marker_pages","image_or_low_text_risk_pages")},ensure_ascii=False))
    if len(details)!=102 or c.get("SCREENED",0)!=102: raise SystemExit("incomplete page inspection")
if __name__=="__main__": audit()
