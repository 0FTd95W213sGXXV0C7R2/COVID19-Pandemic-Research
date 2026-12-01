#!/usr/bin/env python3
"""Reproduce 125 FDMA source-PDF name crops and check row text/numeric provenance.

AI name readings remain preliminary; no human sign-off or source mutations.
"""
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz

ROOT = Path(__file__).resolve().parents[1]
META = ROOT/"data/metadata/a01"
PDFDIR = ROOT/"data/raw/fdma/weekly_pdf_2024fy"
QUEUE = META/"fdma_2024fy_name_visual_review_queue_20261130.csv"
RESULT = META/"fdma_2024fy_crop_provenance_recheck_20261201.csv"
JSONFILE = META/"fdma_2024fy_crop_provenance_recheck_20261201.json"
REPORT = ROOT/"docs/A01_FDMA_2024FY_CROP_PROVENANCE_RECHECK_20261201.md"
COLS = ["week_start","row_number","pdf_sha256_matches_queue","png_sha256_matches_queue",
        "rerender_png_identical","pdf_row_name_matches_candidate","ai_row_name_matches_candidate",
        "pdf_first_three_values","ai_first_three_values","numeric_triple_matches",
        "validation_status","error"]
def now():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def file_sha(binary):
    return hashlib.sha256(binary).hexdigest()
def get_manifest_names():
    names={}
    for n in range(1,8):
        with (META/f"fdma_2024fy_ai_visual_batch{n:02d}_20261130.csv").open(encoding="utf-8",newline="") as f:
            for r in csv.DictReader(f):
                k=(r["week_start"],int(r["row_number"]))
                if k in names: raise ValueError("duplicate AI row "+str(k))
                names[k]=r
    if len(names)!=125: raise ValueError("expected 125 AI rows")
    return names
def audit_one(item,ai):
    week=item["week_start"];n=int(item["row_number"])
    out={k:"" for k in COLS}
    out.update(week_start=week,row_number=n)
    try:
        original=(PDFDIR/f"fdma_{week}.pdf").read_bytes()
        out["pdf_sha256_matches_queue"]=str(file_sha(original)==item["pdf_sha256"]).lower()
        evidence=(ROOT/item["evidence_png"]).read_bytes()
        out["png_sha256_matches_queue"]=str(file_sha(evidence)==item["evidence_sha256"]).lower()
        if not all(out[k]=="true" for k in ("pdf_sha256_matches_queue","png_sha256_matches_queue")):
            raise ValueError("Source-PDF or PNG recorded SHA256 differs from archived file")
        with fitz.open(stream=original,filetype="pdf") as doc:
            page=doc[0]
            side=0 if n<=26 else 1
            center=138 if side==0 else 528
            words=page.get_text("words")
            anchor=sorted(float(y) for x,y,x1,y1,txt,*_ in words
                          if 72<y<480 and txt.replace(",","").isdigit()
                          and abs((x+x1)/2-center)<10)
            if len(anchor)!=26: raise ValueError(f"Expected 26 numeric anchors; got {len(anchor)}")
            y=anchor[(n-1)%26]
            name="".join(t for x,wy,x1,y1,t,*_ in sorted(words,key=lambda w:w[0])
                        if ((45<=x<120) if side==0 else (432<=x<512))
                        and abs(wy-y)<7 and "消防" in t)
            out["pdf_row_name_matches_candidate"]=str(name==item["candidate"]).lower()
            out["ai_row_name_matches_candidate"]=str(ai["visual_read_name"]==item["candidate"]).lower()
            numeric=sorted((x,t.replace(",","")) for x,wy,x1,y1,t,*_ in words
                           if ((120<=x<235) if side==0 else (510<=x<625))
                           and abs(wy-y)<7 and t.replace(",","").isdigit())
            triple=",".join(t for x,t in numeric[:3])
            out["pdf_first_three_values"]=triple
            out["ai_first_three_values"]=ai["first_three_numeric_cells"]
            out["numeric_triple_matches"]=str(len(numeric)>=3 and triple==ai["first_three_numeric_cells"]).lower()
            clip=fitz.Rect(27 if side==0 else 415,max(55,y-10),369 if side==0 else 759,min(page.rect.height-10,y+21))
            rerendered=page.get_pixmap(matrix=fitz.Matrix(3,3),clip=clip,alpha=False).tobytes("png")
            out["rerender_png_identical"]=str(file_sha(rerendered)==item["evidence_sha256"]).lower()
        out["validation_status"]="PASS" if all(out[k]=="true" for k in (
            "pdf_sha256_matches_queue","png_sha256_matches_queue",
            "rerender_png_identical","pdf_row_name_matches_candidate",
            "ai_row_name_matches_candidate","numeric_triple_matches")) else "REVIEW_NEEDED"
    except Exception as exc:
        out["validation_status"]="REVIEW_NEEDED"
        out["error"]=f"{type(exc).__name__}: {exc}"
    return out
def main():
    with QUEUE.open(encoding="utf-8-sig",newline="") as f:
        src=list(csv.DictReader(f))
    if len(src)!=125 or len({(x["week_start"],x["row_number"]) for x in src})!=125:
        raise ValueError("Review queue is not 125 unique rows")
    names=get_manifest_names()
    rows=[]
    for item in src:
        k=(item["week_start"],int(item["row_number"]))
        if k not in names: raise ValueError("AI row missing "+str(k))
        rows.append(audit_one(item,names[k]))
    with RESULT.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=COLS);w.writeheader();w.writerows(rows)
    counts=dict(Counter(r["validation_status"] for r in rows))
    recorded=now()
    summary={
        "schema":"a01_fdma_crop_provenance_recheck_v1",
        "recorded_at_jst":recorded,
        "rows_checked":len(rows),
        "counts":counts,
        "pass_count":counts.get("PASS",0),
        "review_needed_count":counts.get("REVIEW_NEEDED",0),
        "limitations":"Rerender uses the original clipping algorithm and pinned renderer. This is reproducibility/integrity evidence, not blinded independent human visual verification, proof of all-cell correctness or approval.",
        "human_visual_verified_count":0,
        "formal_adoption_count":0,
    }
    JSONFILE.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    issues=[r for r in rows if r["validation_status"]!="PASS"]
    REPORT.write_text(
        "# A01 PDF原本と125件の行切出しPNGの再現性・位置補助検証\n\n"
        f"記録日時（日本時間）：{recorded}\n\n"
        f"対象：125件。PASS：{summary['pass_count']}、要確認：{summary['review_needed_count']}。\n\n"
        "PDF原本とPNGの保存SHA256を検証し、元の切出しアルゴリズムと同じPyMuPDF 1.26.5で画像を再生成してSHA256を照合した。"
        "またPDFの対象行の名称と左側数値3欄を、先に保存したAI判読結果と突合した。\n\n"
        "## 未解決の行\n"
        + ("\n".join(f"- {r['week_start']} r{r['row_number']}: PDF={r['pdf_first_three_values']}, AI={r['ai_first_three_values']}, error={r['error']}" for r in issues) if issues else "なし")
        + "\n\n"
        "## 解釈上の注意\n"
        "この再現性検証は同じ切出し座標ロジックを使用するため完全に独立した視覚審査ではない。"
        "人間の最終承認、歴史的な訂正履歴の確認、個別利用条件と数値全セルの検証を代替しない。"
        "human_visual_verified=false、review_decision=PENDING、正式採用0件を維持し、原本PDF・PNG・暫定CSVを上書きしない。\n\n"
        "詳細CSV：data/metadata/a01/fdma_2024fy_crop_provenance_recheck_20261201.csv\n",
        encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":main()
