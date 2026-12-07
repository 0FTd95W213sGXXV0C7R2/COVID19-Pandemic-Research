#!/usr/bin/env python3
"""Archive the official 2024-12-24 MHLW healthy-life expectancy briefing.
Source-document extraction only; no imputation, causal inference, or statistical adoption.
"""
from __future__ import annotations
import hashlib, json, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from pypdf import PdfReader

JST=timezone(timedelta(hours=9))
URL="https://www.mhlw.go.jp/content/10904750/001363069.pdf"
RAW=Path("data/raw/h01/healthy_life_expectancy/mhlw_20241224_healthy_life_expectancy.pdf")
AUDIT=Path("data/audits/H01_HEALTHY_LIFE_OFFICIAL_PDF_SOURCE_ACQUISITION_20261207.json")
EXPECTED={"2016":{"male":"72.14","female":"74.79"},
          "2019":{"male":"72.68","female":"75.38"},
          "2022":{"male":"72.57","female":"75.45"}}
def now(): return datetime.now(JST).isoformat(timespec="seconds")
def save(obj):
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def main():
    obj={"recorded_at_jst":now(),"source_url":URL,
         "document":"第4回健康日本21（第三次）推進専門委員会（2024年12月24日）資料1-1",
         "observation_years":[2016,2019,2022],
         "target_variable":"H01-10",
         "status":"FAILED_CLOSED","formal_adoption":"HOLD","statistical_analysis":"STOPPED"}
    try:
        req=urllib.request.Request(URL,headers={"User-Agent":"COVID19-Pandemic-Research-Source-Audit/1.0","Accept":"application/pdf"})
        with urllib.request.urlopen(req,timeout=55) as response:
            obj["http_status"]=response.status
            obj["response_content_type"]=response.headers.get("Content-Type")
            raw=response.read(18*1024*1024+1)
        if obj["http_status"]!=200 or not raw.startswith(b"%PDF-") or len(raw)>18*1024*1024:
            raise ValueError("PDF signature, HTTP status, or size mismatch")
        obj["source_bytes"]=len(raw)
        obj["source_sha256"]=hashlib.sha256(raw).hexdigest()
        from io import BytesIO
        pdf=PdfReader(BytesIO(raw),strict=True)
        obj["pdf_pages"]=len(pdf.pages)
        if not 4<=len(pdf.pages)<=40:
            raise ValueError("Unexpected page count for original briefing")
        text="\n".join((page.extract_text(extraction_mode="plain") or "") for page in pdf.pages[:4])
        import re
        obj["first4pages_extracted_text_length"]=len(text)
        checks={}
        for year,sexes in EXPECTED.items():
            for sex,value in sexes.items():
                checks[f"{year}_{sex}"]={"expected":value,"found":re.search(r"(?<![0-9])"+re.escape(value)+r"(?![0-9])",text) is not None}
        obj["text_verification"]=checks
        if any(not x["found"] for x in checks.values()):
            raise ValueError("MHLW PDF source content missing one or more expected printed figures")
        if RAW.exists() and hashlib.sha256(RAW.read_bytes()).hexdigest()!=obj["source_sha256"]:
            raise ValueError("Existing original differs, refuse overwrite")
        RAW.parent.mkdir(parents=True,exist_ok=True)
        RAW.write_bytes(raw)
        obj["raw_path"]=str(RAW)
        obj["status"]="OFFICIAL_PDF_ARCHIVED_6_NATIONAL_SOURCE_VALUES_FOUND"
        obj["caveats"]=[
            "2016 is a contextual baseline, outside the 2017-2024 research window.",
            "2019 and 2022 are the only two measured waves in the research window.",
            "Text extraction confirms occurrence but does not assign all values to chart coordinates; official visual page 2 was separately checked.",
            "2016 Kumamoto prefectural survey omitted, so prefecture-series comparability needs its own audit.",
            "No interpolation for 2017, 2018, 2020, 2021, 2023 or 2024.",
            "2019 to 2022 change not statistically significant in MHLW's official statement."
        ]
    except Exception as e:
        obj["error"]=repr(e)
        print(json.dumps({"status":"FAILED_CLOSED","error":repr(e)},ensure_ascii=False))
    save(obj)
    if obj["status"].startswith("OFFICIAL_PDF_ARCHIVED"):
        print(json.dumps({"status":obj["status"],"pages":obj["pdf_pages"],"sha256":obj["source_sha256"]},ensure_ascii=False))
        return 0
    return 1
if __name__=="__main__":sys.exit(main())
