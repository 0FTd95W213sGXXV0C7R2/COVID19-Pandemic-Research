#!/usr/bin/env python3
"""Independently extract FDMA numeric text with Poppler and compare all 15,912 CSV cells.

Different PDF text engine from earlier PyMuPDF check. Not an image/visual check.
Do not change source CSV/PDF or approval flags.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/fdma/weekly_pdf_2024fy"
PROVISIONAL = ROOT / "data/provisional/fdma"
META = ROOT / "data/metadata/a01"
DOCS = ROOT / "docs"
STEM = "fdma_2024fy_poppler_independent_numeric_audit_20261201"
FIELDS = ["week_start", "row_number", "field", "csv_value", "poppler_value", "status", "error"]
HEAD = ["week_start", "week_end", "prefecture", "fire_department", "difficulty_current",
        "difficulty_previous_week", "difficulty_previous_year", "dispatch_current",
        "dispatch_previous_week", "dispatch_previous_year", "source_pdf_url", "record_status"]
NUM_COLS = HEAD[4:10]
CENTERS = [(138,165,192,266,293,320),(528,555,582,656,683,710)]
DIGITS = re.compile(r"\d[\d,]*\Z")

def jst():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")

def weeks_from_csv():
    weeks = defaultdict(list)
    for path in sorted(PROVISIONAL.glob("a01_*.csv")):
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != HEAD:
                continue
            for r in reader:
                wk = r["week_start"]
                if "2024-04-08" <= wk <= "2025-03-24":
                    weeks[wk].append(r)
    expected = [(date(2024,4,8)+timedelta(weeks=i)).isoformat() for i in range(51)]
    if sorted(weeks) != expected or any(len(v)!=52 for v in weeks.values()):
        raise ValueError("Expected 51 consecutive weeks, exactly 52 records each")
    return weeks

def week_manifests():
    rows = {}
    for p in sorted(META.glob("fdma_2024fy_pdf_binary_manifest_*.json")):
        for r in json.loads(p.read_text(encoding="utf-8"))["records"]:
            if r["week_start"] in rows: raise ValueError("duplicate original manifest")
            rows[r["week_start"]] = r
    return rows

def cells_via_poppler(path):
    p = subprocess.run(["pdftotext", "-f", "1", "-l", "1", "-bbox-layout", "-enc", "UTF-8",
                        str(path), "-"], capture_output=True, text=True, timeout=20)
    if p.returncode: raise RuntimeError("pdftotext failed: "+p.stderr[:250])
    doc=ET.fromstring(p.stdout)
    pages=[x for x in doc.iter() if x.tag.split("}")[-1]=="page"]
    if len(pages)!=1: raise ValueError(f"Expected 1 bbox page; got {len(pages)}")
    page=pages[0]
    width=float(page.attrib["width"])
    if abs(width-780)>3: raise ValueError("Unexpected page width "+str(width))
    words=[]
    for tag in page.iter():
        if tag.tag.split("}")[-1] != "word": continue
        txt="".join(tag.itertext()).strip()
        if not DIGITS.fullmatch(txt): continue
        x=(float(tag.attrib["xMin"])+float(tag.attrib["xMax"]))/2
        y=float(tag.attrib["yMin"])
        if 65 < y < 490: words.append((x,y,txt))
    data=[]
    for side,centers in enumerate(CENTERS):
        cols=[]
        for center in centers:
            matches=sorted([(y,t) for x,y,t in words if abs(x-center)<10], key=lambda t:t[0])
            if len(matches)!=26:
                raise ValueError(f"bbox side={side} center={center}: {len(matches)} numeric words, expected 26; examples={matches[:4]}")
            cols.append(matches)
        for ri in range(26):
            yvals=[col[ri][0] for col in cols]
            if max(yvals)-min(yvals)>4:
                raise ValueError(f"Misaligned numeric words side={side} row={ri+1}: {yvals}")
            data.append([int(col[ri][1].replace(",","")) for col in cols])
    if len(data)!=52: raise ValueError("Expected 52 rows")
    return data

def main():
    weeks=weeks_from_csv()
    manifests=week_manifests()
    if set(weeks)!=set(manifests): raise ValueError("Missing archived manifest week")
    details=[]
    week_counts=[]
    totals=Counter()
    for week,rows in sorted(weeks.items()):
        path=RAW/f"fdma_{week}.pdf"
        actual_sha=hashlib.sha256(path.read_bytes()).hexdigest()
        if actual_sha!=manifests[week]["sha256"]:
            raise ValueError(f"Archive SHA256 mismatch: {week}")
        try:
            numbers=cells_via_poppler(path)
        except Exception as exc:
            totals["unparsed_weeks"]+=1
            week_counts.append(dict(week_start=week,status="PARSE_FAILED",equal=0,
                                    mismatches=0,error=str(exc)))
            continue
        mismatches=0
        for ri,(actual,source) in enumerate(zip(numbers,rows),1):
            for fld,extracted in zip(NUM_COLS,actual):
                expected=int(source[fld])
                totals["compared"]+=1
                if expected==extracted:
                    totals["equal"]+=1
                else:
                    totals["mismatches"]+=1
                    mismatches+=1
                    details.append(dict(week_start=week,row_number=ri,field=fld,
                                        csv_value=expected,poppler_value=extracted,
                                        status="MISMATCH",error=""))
        week_counts.append(dict(week_start=week,status="PARSED",equal=312-mismatches,
                                mismatches=mismatches,error=""))
        totals["parsed_weeks"]+=1
    with (META/(STEM+"_issues.csv")).open("w",newline="",encoding="utf-8") as f:
        wr=csv.DictWriter(f,fieldnames=FIELDS);wr.writeheader();wr.writerows(details)
    result={
      "schema":"a01_fdma_poppler_independent_numeric_audit_v1",
      "recorded_at_jst":jst(),
      "source":"51 archived FDMA official PDFs with SHA256 checked against original manifest",
      "method":"Poppler pdftotext -bbox-layout to parse text-layer number bboxes; PyMuPDF not used",
      "weeks":51,"expected_numeric_cells":15912,
      "counts":dict(totals),"per_week":week_counts,
      "issues":len(details),"adoption":"NOT_APPROVED",
      "limitation":"Independent PDF text engine but still PDF text layer, NOT raster-image independent reading. Header/footnote interpretation and initial-publication revisions remain separate. Provisional PDF and CSV not changed."
    }
    (META/(STEM+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    errors=[r for r in week_counts if r["status"]!="PARSED"]
    report=(
      "# A01 原PDF数値15,912セル：別抽出エンジンによる照合\n\n"
      f"記録日時（日本時間）：{result['recorded_at_jst']}\n\n"
      "Poppler pdftotext -bbox-layout で原PDF第1ページの数字を列位置・行位置により独立抽出し、"
      "既存PyMuPDF文字層抽出から作成された暫定CSVの6数値列と照合。\n\n"
      f"対象51週×52消防本部×6数値列＝15,912セル。実際の照合{totals['compared']}、"
      f"一致{totals['equal']}、不一致{totals['mismatches']}、PDF構造解析不能{totals['unparsed_weeks']}週。\n\n"
      "## 解析に失敗した週\n"
      + ("\n".join(f"- {r['week_start']}: {r['error']}" for r in errors) if errors else "なし")
      + "\n\n"
      "## 解釈\n同じPDFの文字層を異なるライブラリで抽出した検証であり、"
      "**数字の画像を直接読んだ独立した視覚検査ではない**。"
      "一部の文字層自体が誤っている場合は共通の誤りを排除できない。"
      "また、速報値の定義・過去の訂正履歴・権利表示・分子分母の整合性は別の検証項目。"
      "元PDF/暫定CSVを変更せず、正式採用0件、human_visual_verified=falseを維持する。\n\n"
      "詳細：data/metadata/a01/"+STEM+".json、"+STEM+"_issues.csv\n"
    )
    (DOCS/"A01_FDMA_2024FY_POPPLER_INDEPENDENT_NUMERIC_AUDIT_20261201.md").write_text(report,encoding="utf-8")
    print(json.dumps({"recorded_at_jst":result["recorded_at_jst"],"counts":result["counts"],
                      "problem_weeks":errors[:6]},ensure_ascii=False))
    if totals["compared"]!=15912 or totals["unparsed_weeks"] or totals["mismatches"]:
        raise SystemExit("Not all 15,912 cells independently matched; inspect generated results")
if __name__=="__main__": main()
