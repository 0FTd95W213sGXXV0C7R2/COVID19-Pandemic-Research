#!/usr/bin/env python3
"""Read-only exploratory pixel calibration of published Watanabe/Yabu Fig. 5.
No per-prefecture date is inferred from source data. No causal analysis.
Published figure is downloaded into memory only, never redistributed in Git.
"""
import hashlib, io, json
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen,Request
from zoneinfo import ZoneInfo
from PIL import Image

SOURCES={
"plos_original":"https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0252468.g005&type=large",
"nih_pmc_mirror":"https://cdn.ncbi.nlm.nih.gov/pmc/blobs/2850/8191912/148f06e81725/pone.0252468.g005.jpg"
}
OUT=Path("data/metadata/p02/p02_original_fig5_source_image_pixel_probe_20261202.json")

def fetch(url):
    with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0 Research-source-verification/1.0"}),timeout=45) as response:
        buf=response.read(12_000_000)
        ctype=response.headers.get("Content-Type")
    return buf,ctype

def analyze(data):
    im=Image.open(io.BytesIO(data)).convert("RGB")
    width,height=im.size
    r={
      "image_format":Image.open(io.BytesIO(data)).format,"width":width,"height":height,
      "sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),
      "horizontal_slices":[], "vertical_slices":[]
    }
    # Cross-section histogram from actual published image; no OCR and no source workbook input.
    for fracy in [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.75,0.80,0.85,0.90,0.95]:
        y=min(height-1,round(fracy*(height-1)))
        reds=[];gray=Counter()
        for x in range(0,width,max(1,width//700)):
            p=im.getpixel((x,y));gray[p]+=1
        r["horizontal_slices"].append({"frac_y":fracy,"y":y,
            "dominant_rgb":gray.most_common(7),
            "nonwhite_pixels":sum(count for p,count in gray.items() if max(p)<245),
            "colored_pixels":sum(count for p,count in gray.items() if max(p)-min(p)>15)})
    for fracx in [0.025,0.05,0.075,0.10,0.125,0.15,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.85,0.9,0.95,0.975]:
        x=min(width-1,round(fracx*(width-1)))
        gray=Counter()
        for y in range(0,height,max(1,height//700)):
            p=im.getpixel((x,y));gray[p]+=1
        r["vertical_slices"].append({"frac_x":fracx,"x":x,"dominant_rgb":gray.most_common(6),
        "nonwhite_pixels":sum(count for p,count in gray.items() if max(p)<245)})
    r["global_downscaled_20x20_rgb"]=[
         [list(p) for p in row] for row in
         [list(Image.Image.getdata(im.resize((20,20))))[i*20:(i+1)*20] for i in range(20)]
    ]
    return r

def main():
    out={"at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds"),
         "scope":"original PLOS Fig.5 image pixel properties only; no Ocr or index date extraction",
         "files_distributed":False,"extracted_47_dates":False,"publisher_figure":SOURCES["plos_original"],
         "sources":{}}
    for source,url in SOURCES.items():
        try:
            b,ctype=fetch(url)
            out["sources"][source]={"url":url,"mime":ctype,"probe":analyze(b)}
        except Exception as exc:
            out["sources"][source]={"url":url,"error":type(exc).__name__+": "+str(exc)[:300]}
    if not any("probe" in x for x in out["sources"].values()):
        raise RuntimeError("PLOS/PMC publisher figures not fetchable; do not write misleading probe result")
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"at_jst":out["at_jst"],"image_sources":{k:{kk:vv for kk,vv in v.items() if kk!="probe"}|({"size":(v["probe"]["width"],v["probe"]["height"]),"sha256":v["probe"]["sha256"]} if "probe" in v else {}) for k,v in out["sources"].items()},"figure_47_dates_all_verified":False,"source_cells_changed":0},ensure_ascii=False))
if __name__=="__main__":main()
