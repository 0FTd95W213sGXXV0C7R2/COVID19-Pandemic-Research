#!/usr/bin/env python3
"""H03: original e-Stat School Health Statistics latest historical sheet.
Pin the exact source table ID; preserve original binary and provenance only.
Do not compute eyesight prevalence, estimate myopia, or infer policy effects."""
import csv,hashlib,io,json,zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/child_health/h03";META=ROOT/"data/metadata/h03";DOC=ROOT/"docs"
RAW.mkdir(parents=True,exist_ok=True);META.mkdir(parents=True,exist_ok=True)
fid="000040409506"
link="https://www.e-stat.go.jp/stat-search/file-download?statInfId="+fid+"&fileKind=0"
detail="https://www.e-stat.go.jp/stat-search/files?stat_infid="+fid
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
e={"schema":"h03_mext_school_health_original_history_2025_first_download_v1",
"retrieved_at_jst":at,"statInfId":fid,"source_url":link,"dataset_page":detail,
"expected_title":"学校種別　疾病・異常被患率等の推移（昭和２３年度～令和７年度）",
"http":None,"bytes":None,"sha256":None,"raw_path":None,"encoding":None,
"original_type":None,"row_count":None,"column_count":None,"preview":[],"error":None,
"formal_adoption":"HOLD_UNTIL_EXACT_VISION_COLUMN_AND_2020_EDITION_REVIEW",
"statistical_analysis":False}
try:
    s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (government source verification)","Accept":"*/*"})
    r=s.get(link,timeout=35);e["http"]=r.status_code;r.raise_for_status()
    b=r.content
    if b.lstrip().lower().startswith((b"<!doctype",b"<html",b"<?xml")):raise ValueError("Government endpoint returned HTML/XML")
    if b.startswith(b"PK") and zipfile.is_zipfile(io.BytesIO(b)):
        e["original_type"]="zip_xlsx_or_zip"
        dest=RAW/f"mext_school_health_2025_history_statInfId_{fid}.xlsx"
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            e["zip_members"]=[{"filename":i.filename,"size":i.file_size} for i in z.infolist()[:20]]
    else:
        e["original_type"]="text_csv"
        options=[]
        for enc in ["cp932","utf-8-sig"]:
            try:
                text=b.decode(enc)
                rows=list(csv.reader(io.StringIO(text)))
                if len(rows)>10 and max(map(len,rows))>2:options.append((enc,rows))
            except UnicodeDecodeError:pass
        enc,rows=next(((enc,rows) for enc,rows in options if "学校" in "\n".join(",".join(x) for x in rows[:10])),(None,None))
        if rows is None:raise ValueError("Not valid official school health CSV")
        e["encoding"]=enc;e["row_count"]=len(rows);e["column_count"]=max(map(len,rows))
        e["preview"]=[row[:17] for row in rows[:16]]
        dest=RAW/f"mext_school_health_2025_history_statInfId_{fid}.csv"
    e["bytes"]=len(b);e["sha256"]=hashlib.sha256(b).hexdigest()
    dest.write_bytes(b);e["raw_path"]=str(dest.relative_to(ROOT))
except Exception as ex:e["error"]=type(ex).__name__+": "+str(ex)[:300]
(META/"h03_school_health_historical_source_download_20261201.json").write_text(json.dumps(e,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# H03 学校保健統計：学校種別疾病・異常被患率の長期原表取得監査","",
f"記録日時（日本時間）：{at}","","一次資料："+detail,"直接配布："+link,"",
"取得結果：HTTP "+str(e["http"])+"、bytes "+str(e["bytes"])+"、SHA256 "+str(e["sha256"])+"、エラー "+str(e["error"]),
"原本： "+str(e["raw_path"]),"",
"『学校種別 疾病・異常被患率等の推移（1948年度～2025年度）』の公表表IDを固定した。**この調査における『裸眼視力1.0未満』は眼鏡の処方/近視診断と同義ではない**。",
"裸眼・矯正者・非矯正者、学校種、年度・検査期間の定義が異なる系列を無条件に結合しない。",
"2020年度の健診実施期間はCOVID下の条件変更があったため、原調査の対象年・検査方法・公表値の存在を確認するまで補完しない。",
"政府の解説 https://www.mext.go.jp/b_menu/toukei/chousa05/hoken/yougo/1268655.htm 、2024年度確定数 https://www.mext.go.jp/b_menu/toukei/chousa05/hoken/kekka/k_detail/2024.htm 。",
"研究上の正式採用・データの数値抽出は別のセル・定義監査を経る。行政機関への照会・統計分析は実施しない。",
"監査JSON：data/metadata/h03/h03_school_health_historical_source_download_20261201.json"]
(DOC/"H03_SCHOOL_HEALTH_HISTORICAL_OFFICIAL_SOURCE_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
print(json.dumps({"at":at,"http":e["http"],"bytes":e["bytes"],"type":e["original_type"],"sha":e["sha256"],"error":e["error"]},ensure_ascii=False))
