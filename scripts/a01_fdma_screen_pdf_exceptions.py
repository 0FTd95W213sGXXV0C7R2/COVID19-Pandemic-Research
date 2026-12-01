#!/usr/bin/env python3
"""A01: text/metadata screening for historical corrections and special reuse notices.

This is a keyword and metadata SCREEN, not proof that past corrections did not happen.
Do not modify source PDFs, provisional CSV or human-review state.
"""
from __future__ import annotations
import csv, hashlib, json, re
from datetime import datetime, date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/a01"
PDFS=ROOT/"data/raw/fdma/weekly_pdf_2024fy"
DOCS=ROOT/"docs"
STEM="fdma_2024fy_pdf_exception_screen_20261201"
KEYS={
 "revision":("訂正","修正","差替","差し替え","正誤","再掲","改訂"),
 "rights":("著作権","利用規約","転載","複製禁止","無断転載","CC BY","クリエイティブ・コモンズ","使用許諾","二次利用","All rights reserved"),
 "provisional":("速報値","暫定値","確定値")
}
COLS=["week_start","pdf_sha256","manifest_sha256_match","page_count",
      "pdf_creation_date","pdf_mod_date","revision_terms","rights_terms","provisional_terms",
      "explicit_revision_marker","explicit_special_rights_marker","verification_status","error"]
def jst():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def main():
    manifests={}
    for p in sorted(META.glob("fdma_2024fy_pdf_binary_manifest_*.json")):
        for r in json.loads(p.read_text(encoding="utf-8"))["records"]:
            k=r["week_start"]
            if k in manifests: raise ValueError(f"Duplicate week {k}")
            manifests[k]=r
    expected=[(date(2024,4,8)+timedelta(days=i*7)).isoformat() for i in range(51)]
    if sorted(manifests)!=expected: raise ValueError("51-week archive manifest incomplete")
    rows=[]
    for week in expected:
        m=manifests[week]
        result={key:"" for key in COLS}
        result["week_start"]=week
        try:
            pdf=(PDFS/f"fdma_{week}.pdf").read_bytes()
            result["pdf_sha256"]=hashlib.sha256(pdf).hexdigest()
            result["manifest_sha256_match"]=str(result["pdf_sha256"]==m["sha256"]).lower()
            if result["manifest_sha256_match"]!="true": raise ValueError("PDF SHA256 differs from manifest")
            with fitz.open(stream=pdf,filetype="pdf") as document:
                result["page_count"]=len(document)
                metadata=document.metadata
                result["pdf_creation_date"]=metadata.get("creationDate") or ""
                result["pdf_mod_date"]=metadata.get("modDate") or ""
                combined="\n".join(page.get_text("text",sort=True) for page in document)
            normalized=re.sub(r"\s+","",combined)
            for category,terms in KEYS.items():
                hits=[x for x in terms if x.replace(" ","").lower() in normalized.lower()]
                result[category+"_terms"]="|".join(hits)
            result["explicit_revision_marker"]=str(bool(result["revision_terms"])).lower()
            result["explicit_special_rights_marker"]=str(bool(result["rights_terms"])).lower()
            result["verification_status"]="SCREENED"
        except Exception as e:
            result["verification_status"]="ERROR"
            result["error"]=f"{type(e).__name__}: {e}"
        rows.append(result)
    with (META/(STEM+".csv")).open("w",newline="",encoding="utf-8") as file:
        writer=csv.DictWriter(file,fieldnames=COLS);writer.writeheader();writer.writerows(rows)
    count=lambda k:sum(r[k]=="true" for r in rows)
    errors=[r["week_start"] for r in rows if r["verification_status"]!="SCREENED"]
    summary={
       "schema":"a01_fdma_pdf_exception_screen_v1",
       "recorded_at_jst":jst(),
       "weeks":len(rows),
       "screened":len(rows)-len(errors),
       "errors":errors,
       "pdf_sha256_verified_count":count("manifest_sha256_match"),
       "weeks_with_revision_keywords":count("explicit_revision_marker"),
       "weeks_with_special_rights_keywords":count("explicit_special_rights_marker"),
       "weeks_with_provisional_keywords":sum(bool(r["provisional_terms"]) for r in rows),
       "limitation":"Searches only digitally extractable PDF text and PDF metadata, not scanned images, publishing history, source page snapshots or legal determinations. No terms found is not evidence of no corrections or no special rights.",
       "adoption":"PENDING",
       "human_visual_verified":0
    }
    (META/(STEM+".json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    exceptions=[r for r in rows if r["explicit_revision_marker"]=="true" or r["explicit_special_rights_marker"]=="true" or r["verification_status"]=="ERROR"]
    header="# A01 51週PDF：訂正・権利例外の文字層・メタデータスクリーニング\n\n"
    msg=(f"記録日時（日本時間）：{summary['recorded_at_jst']}\n\n"
         f"処理週数：{summary['screened']}/{summary['weeks']}。SHA256一致：{summary['pdf_sha256_verified_count']}。"
         f"訂正関連語を検出した週：{summary['weeks_with_revision_keywords']}。"
         f"権利関連語を検出した週：{summary['weeks_with_special_rights_keywords']}。"
         f"速報・暫定・確定関連語を検出した週：{summary['weeks_with_provisional_keywords']}。\n\n"
         "検出結果は**文字列による一次スクリーニングのみ**。特に「訂正」などがないことは過去の非公開差し替えがない証拠ではない。"
         "権利関連語の検出だけで特別利用規約があると判定することもできない。"
         "PDF作成・変更メタデータとHTTP Last-Modifiedを初回公開時刻と混同しない。\n\n"
         "## 要確認ファイル\n")
    msg += "\n".join(f"- {r['week_start']}: revision={r['revision_terms'] or 'none'}, rights={r['rights_terms'] or 'none'}, status={r['verification_status']}" for r in exceptions) if exceptions else "このスクリーニングでの検出・取得エラーはなし"
    msg += ("\n\n## 残課題\n初回公開後の履歴・訂正通知・過去版の外部アーカイブ照合、"
            "表示画像に埋め込まれた個別条件の確認、原PDF独立レビュー、分子・分母の整合性監査を継続する。"
            "正式採用0、human_visual_verified=false、review_decision=PENDINGを維持。"
            "元PDF、PNG、暫定CSVは一切上書きしない。\n\n"
            "データ：data/metadata/a01/"+STEM+".csv\n"
            "一次資料：総務省消防庁各週公表PDF（data/metadata/a01/fdma_2024fy_pdf_version_coverage_20261201.csvにURL掲載）。"
            "\n利用条件：https://www.fdma.go.jp/about/others/post3.html\n")
    (DOCS/"A01_FDMA_2024FY_PDF_EXCEPTION_SCREEN_20261201.md").write_text(header+msg,encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":main()
