#!/usr/bin/env python3
"""Independently read 280 healthy-life expectancy values from official PDF word coordinates."""
from __future__ import annotations
import csv,hashlib,json,sys,unicodedata
from collections import Counter
from datetime import datetime,timedelta,timezone
from pathlib import Path
import pymupdf

SOURCE=Path("data/raw/h01/healthy_life_expectancy/mhlw_20241224_healthy_life_expectancy.pdf")
CSV=Path("data/curated/public_source_transcriptions/h01_mhlw_healthy_life_prefectures_2016_2019_2022_280_source_vector_cells_20261207.csv")
OUTPUT=Path("data/audits/H01_HEALTHY_LIFE_PREFECTURE_280_INDEPENDENT_PDF_READBACK_20261207.json")
SOURCE_SHA="16447afe7041fc0ed1c0750c84623c334dd0d21d377f15178593cf3f9ebff5c6"
JST=timezone(timedelta(hours=9))
PREFS=set("北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄".split())
def norm(s):
    s=unicodedata.normalize("NFKC",s)
    return s.replace("⻑","長").replace("⻘","青").replace("⼭","山")
def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_SHA
    with CSV.open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f,strict=True))
    assert len(rows)==280
    pdf=pymupdf.open(SOURCE)
    assert len(pdf)==12
    boxes={i:pdf[i].get_text("words",sort=False) for i in (3,4)}
    seen=set()
    totals=Counter()
    mismatches=[]
    for item in rows:
        year=int(item["calendar_year"])
        sex=item["sex"]
        pref=item["prefecture"]
        assert year in (2016,2019,2022) and sex in ("male","female") and pref in PREFS
        key=(year,sex,pref)
        assert key not in seen
        seen.add(key)
        expected_page=3 if sex=="male" else 4
        page_number=int(item["source_pdf_page_number"])-1
        assert page_number==expected_page
        assert item["original_pdf_sha256"]==SOURCE_SHA
        p_y=float(item["source_prefecture_y0_pdf"])
        v_y=float(item["source_value_y0_pdf"])
        assert abs(p_y-v_y)<2
        # Three year-panels share vertical positions. Limit matches to this original chart column.
        column=int(item["chart_column"])-1
        width=pdf[page_number].rect.width
        assert column in (0,1,2)
        def in_column(w):
            center=(w[0]+w[2])/2
            return column*width/3<=center<(column+1)*width/3
        pref_matched=[w for w in boxes[page_number] if in_column(w) and norm(str(w[4]))==pref and abs(w[1]-p_y)<0.1]
        val_matched=[w for w in boxes[page_number] if in_column(w) and str(w[4])==item["healthy_life_expectancy_years"] and abs(w[1]-v_y)<0.1]
        if len(pref_matched)!=1 or len(val_matched)!=1 or (val_matched[0][0]-pref_matched[0][0])<10:
            mismatches.append({"key":key,"source_prefecture_count":len(pref_matched),"source_value_count":len(val_matched)})
        totals[(year,sex)]+=1
    for year in (2016,2019,2022):
        expected=PREFS-({"熊本"} if year==2016 else set())
        for sex in ("male","female"):
            assert totals[(year,sex)]==len(expected)
            assert {p for y,s,p in seen if y==year and s==sex}==expected
    assert not mismatches,mismatches[:5]
    audit={
        "recorded_at_jst":datetime.now(JST).isoformat(),
        "source_original_pdf":str(SOURCE),
        "source_sha256":SOURCE_SHA,
        "extracted_csv":str(CSV),
        "extracted_csv_sha256":hashlib.sha256(CSV.read_bytes()).hexdigest(),
        "independent_pdf_prefecture_and_value_coordinates_matched":len(rows),
        "mismatches":mismatches,
        "group_counts":[{"year":y,"sex":s,"count":totals[(y,s)]} for y in (2016,2019,2022) for s in ("male","female")],
        "preserved_source_missing":[{"year":2016,"sex":s,"prefecture":"熊本"} for s in ("male","female")],
        "original_pdf_pages_inspected":[4,5],
        "source_measure":"日常生活に制限のない期間の平均、年",
        "limits":["Vector-coordinate matching is not independent recalculation of Sullivan life expectancy","Published chart lacks transcribed 95% confidence intervals","Only 2019 and 2022 lie in the 2017-2024 study window","Other calendar years cannot be interpolated"],
        "formal_adoption":"HOLD",
        "analysis":"STOPPED",
        "status":"INDEPENDENT_PDF_280_OF_280_EXACT_COORDINATE_MATCH"
    }
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    OUTPUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"verified":len(rows),"missing_original":[["2016","male","熊本"],["2016","female","熊本"]],"mismatch":len(mismatches)},ensure_ascii=False))
    return 0
if __name__=="__main__":sys.exit(main())
