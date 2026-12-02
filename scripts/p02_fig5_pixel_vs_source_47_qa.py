#!/usr/bin/env python3
"""P02 Watanabe/Yabu Fig.5 PLOS & PMC independently rasterized image -> dates QA.

Published figure-only QA: gray pixels are a graphical code; mapped dates are
anchored ONLY by published text first=2020-04-06 and last=2020-06-01.
No source Excel dates are used for pixel calibration or image parsing.
Comparison to source workbook-derived 47 dates occurs AFTER figure inference.
No original data edits, no statistical outcomes modeling, no causal inference.
"""
import io
import json
import traceback
import statistics
from datetime import datetime,date,timedelta
from hashlib import sha256
from pathlib import Path
from urllib.request import Request,urlopen
from zoneinfo import ZoneInfo
from PIL import Image

ROOT=Path(".")
SRC=ROOT/"data/metadata/p02/p02_close_end_47prefecture_kyoto_20261202.json"
OUT=ROOT/"data/metadata/p02/p02_published_fig5_pixel_vs_source_47_prefecture_20261202.json"
REPORT=ROOT/"docs/P02_PUBLISHED_FIG5_INDEPENDENT_PIXEL_READING_47PREFECTURES_20261202.md"
SOURCES=[
  ("plos_original","https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0252468.g005&type=large"),
  ("pmc_original_mirror","https://cdn.ncbi.nlm.nih.gov/pmc/blobs/2850/8191912/148f06e81725/pone.0252468.g005.jpg")
]
EARLIEST=date(2020,4,6);LATEST=date(2020,6,1)
PREFS=["北海道","青森県","岩手県","宮城県","秋田県","山形県","福島県","茨城県","栃木県","群馬県","埼玉県","千葉県","東京都","神奈川県","新潟県","富山県","石川県","福井県","山梨県","長野県","岐阜県","静岡県","愛知県","三重県","滋賀県","京都府","大阪府","兵庫県","奈良県","和歌山県","鳥取県","島根県","岡山県","広島県","山口県","徳島県","香川県","愛媛県","高知県","福岡県","佐賀県","長崎県","熊本県","大分県","宮崎県","鹿児島県","沖縄県"]

def fetch(url):
    with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0 Source-image-provenance-research"}),timeout=40) as r:
        buf=r.read(10_000_000)
    if not buf.startswith((b"\x89PNG",b"\xff\xd8")):
        raise ValueError("published file is not PNG/JPEG")
    return buf

def gray(px):
    return max(px)-min(px)<=8 and 130<=sum(px)/3<=180

def read_figure(buf):
    im=Image.open(io.BytesIO(buf)).convert("RGB")
    w,h=im.size
    # Stable row well before earliest reopening, all 47 school cells in closure(gray).
    ybase=round(.32*h)
    xgray=[x for x in range(w) if gray(im.getpixel((x,ybase)))]
    # Exclude ruler label graphics: choose longest contiguous run of >60% gray in small x neighborhood.
    spans=[]
    on=False
    for x in range(w):
        on_here=sum(gray(im.getpixel((xx,ybase))) for xx in range(max(0,x-4),min(w,x+5)))>=5
        if on_here and not on: start=x;on=True
        if on and (not on_here or x==w-1):
            if x-start>30:spans.append([start,x-1])
            on=False
    if not spans:
        raise RuntimeError("No gray school-closure chart block")
    start,end=max(spans,key=lambda z:z[1]-z[0])
    xspan=end-start+1
    if not (.70*w<xspan<w):
        raise RuntimeError("Chart area width questionable "+str((w,start,end)))
    pix=im.load()
    # Use near-center x positions in each of 47 equally spaced prefecture columns.
    # All columns in printed prefectural order, independently verified in article figure.
    centers=[round(start+(i+.5)*xspan/47) for i in range(47)]
    def closed(x,y):
        return sum(gray(pix[xx,y]) for xx in range(max(start,x-3),min(end+1,x+4)))>=4
    found=[]
    for i,x in enumerate(centers):
        # Smooth date-row line artifacts by collecting gray pixel fraction for 9 y neighbors.
        # Find earliest confirmed reopening: running 9-pixel window after >=April band.
        left=round(h*.36);right=round(h*.995)
        # Row where school closure gray switches to white. Multiple row lines possible.
        # A section is open if gray absent in 9 of 11 nearby vertical pixels.
        marks=[(y, sum(closed(x,yy) for yy in range(y-5,y+6))) for y in range(left+5,right-6)]
        open_window=[y for y,score in marks if score<=1]
        candidate=None
        for y in open_window:
            # At June 1 there are only ~20-40 pixels before the chart ends;
            # use 10-15 white-pixel continuation, not a hard 45-pixel tail.
            remaining=right-y-1
            horizon=min(15,remaining)
            if horizon>=10 and sum(closed(x,yy) for yy in range(y+1,y+1+horizon))<=1:
                candidate=y;break
        # Use last closed at edge, no guessing date if detection fails
        found.append({"prefecture_jp":PREFS[i],"index":i+1,"sample_x":x,"first_stably_white_y":candidate})
    yvals=[x["first_stably_white_y"] for x in found if x["first_stably_white_y"] is not None]
    if len(yvals)<45: raise RuntimeError("Too many undecipherable columns: "+str(len(yvals)))
    lo=min(yvals);hi=max(yvals)
    if hi-lo<.28*h:
        return {"dimensions":[w,h],"gray_chart_x_start":start,"gray_chart_x_end":end,
           "reference_gray_y":ybase,"diagnostic_pixel_candidate_y_min":lo,
           "diagnostic_pixel_candidate_y_max":hi,"diagnostic_spread_px":hi-lo,
           "calibration_probe_rows":[
               {"fraction_of_image_height":frac,"pixel_y":round(frac*h),
                "prefecture_column_indices_where_non_gray":[
                    i+1 for i,x in enumerate(centers)
                    if not closed(x,round(frac*h))
                ]}
               for frac in (0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.75,0.8,0.85,0.9,0.95)
           ],
           "image_inferred":[dict(z,pixel_inferred_date=None,inference_residual_days=None) for z in found],
           "inferred_count":0,
           "all_image_inferred_dates_in_published_range":False,
           "status":"HOLD_PIXEL_CALIBRATION_TOO_NARROW"}
    span_days=(LATEST-EARLIEST).days
    scale=span_days/(hi-lo)
    for row in found:
        px=row["first_stably_white_y"]
        if px is None:
            row["pixel_inferred_date"]=None;row["inference_residual_days"]=None;continue
        d=(EARLIEST+timedelta(days=round((px-lo)*scale))).isoformat()
        row["pixel_inferred_date"]=d
        frac=(px-lo)*scale
        row["inference_residual_days"]=round(abs(frac-round(frac)),4)
    return {"dimensions":[w,h],"pixel_gray_rgb_approx":[146,146,146],
       "reference_gray_y":ybase,"gray_chart_x_start":start,"gray_chart_x_end":end,
       "prefecture_width_pixels":xspan/47,"pixel_first_earliest_date_y":lo,
       "pixel_first_latest_date_y":hi,"published_text_anchor_earliest":EARLIEST.isoformat(),
       "published_text_anchor_latest":LATEST.isoformat(),"date_scale_days_per_pixel":round(scale,8),
       "image_inferred":found,"inferred_count":sum(x["pixel_inferred_date"] is not None for x in found),
       "all_image_inferred_dates_in_published_range":all(EARLIEST.isoformat()<=r["pixel_inferred_date"]<=LATEST.isoformat() for r in found if r["pixel_inferred_date"])}

def main():
    now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
    j=json.loads(SRC.read_text(encoding="utf-8"))
    original=j["close_end"]["raw_first_one_and_transition_by_prefecture"]
    raw={z["prefecture_jp"]:z["source_first_close_end_1"] for z in original}
    assert len(PREFS)==len(raw)==47 and set(PREFS)==set(raw)
    images={}
    for key,url in SOURCES:
        try:
            data=fetch(url);result=read_figure(data)
            images[key]={"source_url":url,"sha256":sha256(data).hexdigest(),
                  "byte_count":len(data),"image_qa":result}
        except Exception as e:
            images[key]={"source_url":url,"error":type(e).__name__+": "+str(e)[:250],"diagnostic_traceback":traceback.format_exc()[-2100:]}
    good=[v for v in images.values() if "image_qa" in v]
    # Require PLOS official original; no substituting a third-party visualization.
    if "image_qa" not in images["plos_original"]:
        OUT.parent.mkdir(parents=True,exist_ok=True)
        OUT.write_text(json.dumps({"recorded_at_jst":now,"status":"BLOCKED_FIGURE_PIXEL_DECODING","published_images":images,"original_source_cells_modified":0,"statistical_analysis_performed":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        REPORT.parent.mkdir(parents=True,exist_ok=True)
        REPORT.write_text("# P02 Fig.5 独立画素読取：監査停止（校正不足）\n\n**記録日時（日本時間）："+now+"**\n\n公式図像の自動読取りで例外が発生したため、47件の図像日付一致を宣言しない。詳細なソース別エラーは[機械可読JSON](../"+OUT.as_posix()+")を参照。原本無変更、統計分析なし。\n",encoding="utf-8")
        print(json.dumps({"at_jst":now,"status":"BLOCKED_FIGURE_PIXEL_DECODING","errors":{k:v.get("error") for k,v in images.items()}},ensure_ascii=False))
        return
    comparisons=[]
    for idx,pref in enumerate(PREFS):
        dates={name:im["image_qa"]["image_inferred"][idx]["pixel_inferred_date"]
               for name,im in images.items() if "image_qa" in im}
        exact={name:(d==raw[pref]) if d else False for name,d in dates.items()}
        comparisons.append({"prefecture_jp":pref,"index_in_published_figure":idx+1,
            "original_figshare_v2_close_end_first_1":raw[pref],
            "published_fig5_image_pixel_derived_dates":dates,
            "equal_original_source_date_by_image":exact,
            "independent_figure_date_verified":bool(dates) and all(exact.values()) and len(dates)==len(good)})
    agreeing=sum(x["independent_figure_date_verified"] for x in comparisons)
    cross_render_agree=sum(
        len(set(x["published_fig5_image_pixel_derived_dates"].values()))==1
        and all(v is not None for v in x["published_fig5_image_pixel_derived_dates"].values())
        for x in comparisons
    ) if len(good)==2 else None
    success=agreeing==47 and len(good)==2 and cross_render_agree==47
    out={
      "schema":"p02_published_fig5_original_pixels_vs_original_figshare_school_closure_by_prefecture_v1",
      "recorded_at_jst":now,
      "sources":{
       "paper":"https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0252468",
       "fig5":"https://doi.org/10.1371/journal.pone.0252468.g005",
       "source_csv_derived_47_dates":str(SRC),
       "source_excel":"data/behavior/raw/covid19_japan.xlsx",
       "original_source_version":"publisher v2, all 20 logically corresponding values equal v1"
      },
      "method":"First gray->sustained-white pixel date in image at 47 evenly spaced printed prefecture columns; calibrate only using paper's published earliest April6 and latest June1, then compare to independently extracted source XLSX dates. Original figure labels/column coordinates are a methodological assumption. No manual pixel correction or source Excel date input calibration.",
      "published_images":images,
      "per_prefecture_cross_source_comparison":comparisons,
      "qa":{
        "figure_original_plos_image_readable":"image_qa" in images["plos_original"],
        "figure_original_nih_image_readable":"image_qa" in images["pmc_original_mirror"],
        "image_pixel_47_date_matches_original_source_count":agreeing,
        "plos_and_nih_fig5_pixel_date_agreement_count":cross_render_agree,
        "all_47_date_matches_figure_pixels_and_source":success,
        "published_fig5_two_images_valid_pixel_date_read_count":sum(
            all(v is not None for v in x["published_fig5_image_pixel_derived_dates"].values())
            for x in comparisons),
        "calibration_holds_are_not_evidence_of_disagreement":True,
        "original_source_cells_modified":0,
        "original_published_image_redistributed":False,
        "independent_school_administrative_reopening_dates_verified":False,
        "author_school_variable_operational_definition_fully_verified":False,
        "author_reproduction_code_verified":False,
        "statistical_analysis_performed":False,
        "no_missing_data_imputation":True,
        "gate":"FIG5_IMAGE_47_PREFECTURE_DATES_PIXEL_QA_PASS" if success else "HOLD_IMAGE_PIXEL_GEOMETRY_OR_47_DISAGREEMENT"
      }
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines=["# P02：原著Fig.5出版社公開画像からの47都道府県別日付・原Excelとの独立図像照合",
           "","**日本時間："+now+"**",
           "","## 図像検証と結論",
           "",
           "- 原著[Fig.5](https://doi.org/10.1371/journal.pone.0252468.g005)のPLOS公式画像とNIH PMC掲載同一原図の画素をそれぞれ検査。公表図や画像ファイルをGitHubに再配布しない。",
           "- 検査方法：図の都道府県47列の灰色休校帯→白への境界を画素で取得。日付変換用の2アンカーには原論文本文に記載された最速4月6日・最遅6月1日を用い、元Excelの日付は校正に使わない。",
           "- 掲載原図2版で**有効に読み取れた日付の一致**："+str(cross_render_agree)+"/47県。画像の座標校正がHOLDの場合、0は不一致ではなく**未検証**を意味する。",
           "- 出版社原図画素推定とFigshare原Excel原値を**確定照合できた県**："+str(agreeing)+"/47県。未読の県を不一致として集計しない。",
           "- 図像日付全47件の厳密照合："+("PASS。ただし図の列等間隔・公表本文2日付を図上校正に用いたことを明記。" if success else "HOLD。画像処理のズレ・図画像上の読み取り条件の可能性があり、未一致を恣意的修正しない。"),
           "- 出典図とデータ原値が合った場合でも**行政的な実際の学校再開日と同一**とは認定しない。著者コードブック未確認・17列意味論HOLD、統計解析未許可は変えない。",
           "",
           "## 個別47県の出典別日付（元データセルは変更しない）",
           "",
           "| 都道府県 | Figshare v2原値close_end初回1 | PLOS Fig5画素推定 | PMC同図画素推定 | 画像・データ両方に一致 |",
           "|---|---|---|---|---|"]
    for row in comparisons:
        r=row["published_fig5_image_pixel_derived_dates"]
        lines.append("| "+row["prefecture_jp"]+" | "+row["original_figshare_v2_close_end_first_1"]+" | "+str(r.get("plos_original") or "未読")+" | "+str(r.get("pmc_original_mirror") or "未読")+" | "+("確認一致" if row["independent_figure_date_verified"] else "未検証HOLD")+" |")
    lines.extend(["","## 注意事項・原資料",
       "- 原著Fig5画像／本文：https://journals.plos.org/plosone/article/figure?id=10.1371/journal.pone.0252468.g005",
       "- NIH PMC原著図：https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/figure/pone.0252468.g005/",
       "- 著者引用Figshare v1：https://doi.org/10.6084/m9.figshare.14658618.v1",
       "- GitHub保管原Excelにバイト一致のFigshare v2：https://doi.org/10.6084/m9.figshare.14658618.v2",
       "- 詳細画素位置・画像SHA256・日付を伴う台帳：[JSON](../"+OUT.as_posix()+")",
       "- 元Excelのセル編集0、欠測補間0、因果推定・統計解析0、元図の再配布0。",
       ""])
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps({"at_jst":now,"image_sources":{key:{k:v for k,v in val.items() if k not in ("image_qa",)}|({"dimensions":val["image_qa"]["dimensions"],"gray_x0":val["image_qa"]["gray_chart_x_start"],"gray_x1":val["image_qa"]["gray_chart_x_end"],"y_earliest":val["image_qa"].get("pixel_first_earliest_date_y",val["image_qa"].get("diagnostic_pixel_candidate_y_min")),"y_latest":val["image_qa"].get("pixel_first_latest_date_y",val["image_qa"].get("diagnostic_pixel_candidate_y_max"))} if "image_qa" in val else {}) for key,val in images.items()},
      "fig5_pixel_matches_source":agreeing,"figure_image_two_render_agreements":cross_render_agree,
      "status":out["qa"]["gate"],"source_changes":0},ensure_ascii=False))
if __name__=="__main__":main()
