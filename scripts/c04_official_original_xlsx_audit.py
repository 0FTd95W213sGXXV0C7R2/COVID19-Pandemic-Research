#!/usr/bin/env python3
"""C04 original XLSX verification, structure only, no public redistribution of uncertain rights."""
import hashlib,json,re,io,zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"data/metadata/c04";DOCS=ROOT/"docs"
NAME="c04_original_official_workbook_structural_audit_20261201"
D={
 "government_monthly_202610":"https://www.chusho.meti.go.jp/koukai/chousa/tousan/bankruptcy.xlsx?202610",
 "whitepaper_2025_bankruptcy_b1_1_60":"https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_60.xlsx",
 "whitepaper_2025_closure_b1_1_62":"https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_62.xlsx",
 "whitepaper_2025_bankruptcy_breakdown_b1_1_61":"https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_61.xlsx"
}
listing=json.loads((OUT/"c04_primary_source_links_probe_20261201.json").read_text(encoding="utf-8"))["sources"]
all_urls={item["href"] for page in listing.values() for item in page["excel_links"]}
if not set(D.values()) <= all_urls:raise ValueError("Official original XLSX links not present in prior government HTML verification")
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (compatible; ResearchSourceVerification/1.0)","Accept":"*/*"})
results={}
for key,url in D.items():
    record={"source":url,"fetch_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds"),"http_status":None,"size_bytes":None,"sha256":None,"zip_ok":False,"xlsx_ok":False,"sheets":[],"error":None}
    try:
        response=s.get(url,timeout=35)
        record["http_status"]=response.status_code
        response.raise_for_status()
        b=response.content
        record["size_bytes"]=len(b);record["sha256"]=hashlib.sha256(b).hexdigest()
        if not zipfile.is_zipfile(io.BytesIO(b)):raise ValueError("Not a zipped OOXML xlsx")
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            assert z.testzip() is None
            record["zip_ok"]=True
        wb=load_workbook(io.BytesIO(b),read_only=True,data_only=False)
        for ws in wb.worksheets:
            preview=[]
            for row in ws.iter_rows(min_row=1,max_row=min(8,ws.max_row),max_col=min(14,ws.max_column),values_only=True):
                preview.append([str(c)[:140] if c is not None else None for c in row])
            record["sheets"].append({"name":ws.title,"rows":ws.max_row,"columns":ws.max_column,"first_rows":preview})
        wb.close();record["xlsx_ok"]=True
    except Exception as e:record["error"]=f"{type(e).__name__}: {str(e)[:400]}"
    results[key]=record
    print(json.dumps({"key":key,"http":record["http_status"],"sha256":record["sha256"],"sheets":[{k:s[k] for k in ("name","rows","columns")} for s in record["sheets"]],"error":record["error"]},ensure_ascii=False))
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
result={"schema":"c04_official_original_xlsx_binary_structure_v1","recorded_at_jst":at,"files":results,
        "raw_bytes_committed":False,
        "reason_raw_not_redistributed":"Public repo and government whitepaper contains TSR/TDB third-party compiled data; agency standard license may have third-party exceptions. Preserve URL/hash/structure until individual reuse approval is verified.",
        "source_adoption":"SOURCE_BINARY_VERIFIED__RIGHTS_HOLD__DATA_ADOPTION_HOLD",
        "statistical_analysis":False}
OUT.mkdir(parents=True,exist_ok=True)
(OUT/(NAME+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C04 公開Excel原本4ファイルの取得・バイナリ構造監査","",
f"記録日時（日本時間）：{at}","","政府の掲載ページの<a> href実測で特定したリンクから、対応するXLSX原本を実際に取得した。SHA256・bytes・ZIP CRC・openpyxlのシート名/形状を記録。**統計系列の加工や数値推定は行わない。**",
"","| 原本 | HTTP | bytes | SHA256 | シート数 | 判定 |","|---|---:|---:|---|---:|---|"]
for k,v in results.items():
    lines.append(f"| [{k}]({v['source']}) | {v['http_status']} | {v['size_bytes']} | {v['sha256']} | {len(v['sheets'])} | {'OK' if v['xlsx_ok'] and v['zip_ok'] else 'UNRESOLVED'} |")
lines.extend(["","**再配布保留**：本GitHubは公開リポジトリ。白書掲載Excelの出所にはTSR/TDBの民間調査が含まれる。第三者権利の所在・具体的な再配布条件が確定するまでは元のXLSXをGitHub mainにコミットしない（Actions実行内で一時取得のみ）。原本の提供URL、取得日時JST、SHA256、表の寸法・冒頭セルによって再現性を確保。明確に許諾が判明した後だけ原本を保管する。",
"","最新の中小企業庁「倒産の状況」月別XLSXと、2025白書の倒産件数・休廃業/解散の年次出典Excelは**異なる刊行物**。暦年・年度を混同せず、企業倒産と休廃業/解散も統合しない。",
"","一次URL・監査JSON：data/metadata/c04/"+NAME+".json","行政への照会なし、統計分析なし。"])
(DOCS/"C04_OFFICIAL_ORIGINAL_WORKBOOK_STRUCTURAL_AUDIT_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
