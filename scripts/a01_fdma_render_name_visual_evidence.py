#!/usr/bin/env python3
"""Render source-PDF evidence of 125 inconsistent department names, without claiming visual verification."""
import csv, hashlib, json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/metadata/a01/fdma_2024fy_text_layer_name_reconciliation_20261130.csv"
PDFDIR = ROOT / "data/raw/fdma/weekly_pdf_2024fy"
EVIDENCE = ROOT / "data/metadata/a01/name_visual_evidence_2024fy"
MANIFEST = ROOT / "data/metadata/a01/fdma_2024fy_name_visual_evidence_manifest_20261130.json"
QUEUE = ROOT / "data/metadata/a01/fdma_2024fy_name_visual_review_queue_20261130.csv"
COLS = ["week_start","row_number","prefecture","csv_original","pdf_text","candidate","pdf_sha256","evidence_png","evidence_sha256","render_scale","human_visual_verified","review_decision","reviewed_at_jst","reviewer","review_notes"]
EXPECTED = {2:"青森地域広域事務組合消防本部",3:"盛岡地区広域消防組合消防本部",13:"東京消防庁",21:"甲府地区広域行政事務組合消防本部",35:"鳥取県東部広域行政管理組合消防局",46:"佐賀広域消防局"}

def main():
    with SOURCE.open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=125:
        raise ValueError("Expected 125 name differences")
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    result=[]; seen=set(); distribution=Counter()
    for item in rows:
        week=item["week_start"]; n=int(item["row_number"])
        if (week,n) in seen or n not in EXPECTED or item["pdf_digital_text_name"]!=EXPECTED[n]:
            raise ValueError(f"Invalid row key or name: {week} / {n}")
        seen.add((week,n))
        binary=(PDFDIR/f"fdma_{week}.pdf").read_bytes()
        sha=hashlib.sha256(binary).hexdigest()
        if sha!=item["source_pdf_sha256"]:
            raise ValueError(f"SHA256 mismatch: {week}")
        with fitz.open(stream=binary,filetype="pdf") as doc:
            page=doc[0]
            side=0 if n<=26 else 1
            # Anchor each crop using the same numeric-column row coordinates as the digital-text audit.
            center=138 if side==0 else 528
            candidates=sorted(float(y) for x,y,x1,y1,txt,*_ in page.get_text("words")
                              if 72<y<480 and txt.replace(",","").isdigit()
                              and abs((x+x1)/2-center)<10)
            if len(candidates)!=26:
                raise ValueError(f"Unexpected numeric row count for {week}, side {side}: {len(candidates)}")
            y=candidates[(n-1)%26]
            name_tokens=sorted((x,txt) for x,wy,x1,y1,txt,*_ in page.get_text("words")
                               if ((45<=x<120) if side==0 else (432<=x<512))
                               and abs(wy-y)<7 and "消防" in txt)
            name="".join(txt for x,txt in name_tokens)
            if name!=item["pdf_digital_text_name"]:
                raise ValueError(f"PDF name/row mismatch at {week} row {n}: {name}")
            rect=fitz.Rect(27 if side==0 else 415,max(55,y-10),369 if side==0 else 759,
                           min(page.rect.height-10,y+21))
            png=page.get_pixmap(matrix=fitz.Matrix(3,3),clip=rect,alpha=False).tobytes("png")
        filename=f"{week}_r{n:02d}.png"
        (EVIDENCE/filename).write_bytes(png)
        distribution[n]+=1
        result.append({"week_start":week,"row_number":str(n),"prefecture":item["prefecture"],
            "csv_original":item["original_csv_name"],"pdf_text":item["pdf_digital_text_name"],
            "candidate":item["normalized_name"],"pdf_sha256":sha,
            "evidence_png":f"data/metadata/a01/name_visual_evidence_2024fy/{filename}",
            "evidence_sha256":hashlib.sha256(png).hexdigest(),"render_scale":"3.0",
            "human_visual_verified":"false","review_decision":"PENDING",
            "reviewed_at_jst":"","reviewer":"","review_notes":""})
    with QUEUE.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=COLS)
        writer.writeheader();writer.writerows(result)
    MANIFEST.write_text(json.dumps({"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds"),
        "status":"EVIDENCE_RENDERED_NOT_VISUALLY_VERIFIED",
        "source":SOURCE.relative_to(ROOT).as_posix(),"rendered_image_count":len(result),
        "source_pdf_weeks":len({v["week_start"] for v in result}),
        "human_visual_verified_count":0,"human_visual_pending_count":len(result),
        "row_slots":dict(sorted(distribution.items())),
        "review_queue":QUEUE.relative_to(ROOT).as_posix(),
        "caveat":"Rendering evidence PNGs does not constitute independent visual verification",
        "adoption":"NOT_APPROVED"},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(MANIFEST.read_text())

if __name__=="__main__":
    main()
