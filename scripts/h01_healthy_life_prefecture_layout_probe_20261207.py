#!/usr/bin/env python3
"""Inspect native PDF vector text coordinates without OCR or image inference."""
import hashlib,json,re
from datetime import datetime,timedelta,timezone
from pathlib import Path
import pymupdf

JST=timezone(timedelta(hours=9))
PATH=Path("data/raw/h01/healthy_life_expectancy/mhlw_20241224_healthy_life_expectancy.pdf")
OUT=Path("data/audits/H01_HEALTHY_LIFE_PREFECTURE_VECTOR_LAYOUT_PROBE_20261207.json")
PDF_SHA="16447afe7041fc0ed1c0750c84623c334dd0d21d377f15178593cf3f9ebff5c6"
if hashlib.sha256(PATH.read_bytes()).hexdigest()!=PDF_SHA:raise RuntimeError("PDF SHA changed")
d=pymupdf.open(PATH)
a={"recorded_at_jst":datetime.now(JST).isoformat(),"original_pdf_sha256":PDF_SHA,"source":"MHLW official 2024-12-24 briefing","pages":[],"analysis":"STOPPED","adoption":"HOLD"}
for idx in (3,4):
    page=d[idx]
    words=page.get_text("words",sort=False)
    w=page.rect.width
    s={"page_zero_index":idx,"page_width":w,"page_height":page.rect.height,"word_count":len(words),"columns":[]}
    for col in range(3):
        c=[(round(x0,2),round(y0,2),round(x1,2),round(y1,2),str(word)) for x0,y0,x1,y1,word,*_ in words if col*w/3<=((x0+x1)/2)<(col+1)*w/3]
        s["columns"].append({"index":col,"n":len(c),"values":[list(x) for x in c if re.fullmatch(r"7[0-9]\\.[0-9]{2}",x[4])][:55],"samples":[list(x) for x in sorted(c,key=lambda x:(x[1],x[0]))[:28]],"word_coordinates":[list(x) for x in c]})
    a["pages"].append(s)
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(a,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps([{"page":p["page_zero_index"],"total":p["word_count"],"columns":[{"index":c["index"],"n":c["n"],"numeric_values":len(c["values"]),"sample":c["values"][:4]} for c in p["columns"]]} for p in a["pages"]],ensure_ascii=False))
