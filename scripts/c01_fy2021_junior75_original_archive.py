#!/usr/bin/env python3
"""C01 source archive of FY2021 junior high table75 new four-owner-sheet official XLSX."""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01";RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
ID="000032155927";N="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
OUT=M/"c01_fy2021_junior75_original_four_owner_source_audit_20261201.json"
DOC=ROOT/"docs/C01_FY2021_JUNIOR75_ORIGINAL_OWNER_SOURCE_20261201.md"
errors=[];checks=0
def ck(x,label):
 global checks
 checks+=1
 if not x:errors.append(label)
obj={"schema":"c01_fy2021_junior75_four_owner_original_v1","recorded_at_jst":NOW,
     "official_stat_infid":ID,"official_metadata_url":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+ID,
     "official_category":"https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&page=1&tclass1=000001161251&tclass2=000001161406&tclass3=000001161407&tclass4=000001161412&toukei=00400001&tstat=000001011528",
     "official_download":"https://www.e-stat.go.jp/stat-search/file-download?statInfId="+ID+"&fileKind=0",
     "identity":"EXACT_2021_ESTAT_TABLE75_SAME_ROW_LINK_AND_EXCEL",
     "original_sha256":None,"archive_path":None,"sheets":[],"owner_total_c7":{},"status":"HOLD"}
try:
 r=requests.get(obj["official_download"],timeout=(6,18),headers={"User-Agent":"Mozilla/5.0 (primary source verification)"})
 obj["http"]=r.status_code;r.raise_for_status();blob=r.content
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  ck(z.testzip() is None,"Original ZIP CRC mismatch")
  book=ET.fromstring(z.read("xl/workbook.xml"))
  names=[e.get("name") for e in book.findall(N+"sheets/"+N+"sheet")]
  ck(names==["75(4-1)","75(4-2)","75(4-3)","75(4-4)"],"2021 original table75 worksheet names incorrect")
  ss=[]
  if "xl/sharedStrings.xml" in z.namelist():
   root=ET.fromstring(z.read("xl/sharedStrings.xml"))
   ss=["".join(v.text or "" for v in s.iter(N+"t")) for s in root.findall(N+"si")]
  for i,name in enumerate(names,1):
   node=ET.fromstring(z.read("xl/worksheets/sheet"+str(i)+".xml"));cells={}
   for c in node.iter(N+"c"):
    a=c.get("r","");m=re.search(r"\d+$",a)
    if not m or int(m.group())>9:continue
    n=c.find(N+"v");v=n.text if n is not None else None
    if c.get("t")=="s" and v is not None:v=ss[int(v)]
    if c.get("t")=="inlineStr":v="".join(t.text or "" for t in c.iter(N+"t"))
    if v is not None:cells[a]=str(v)
   obj["sheets"].append({"sheet":name,"first9":cells})
   owner=("all","national","public","private")[i-1]
   ck(cells.get("A3","").startswith(str(i)+"．"),owner+": original owner heading unverified")
   ck(cells.get("A7","").startswith("令和3") and cells.get("B7")=="計",owner+": FY2021 total row6 invalid")
   total=cells.get("C7")
   ck(total is not None and total.isdecimal(),owner+": original source C7 missing")
   if total is not None and total.isdecimal():obj["owner_total_c7"][owner]=int(total)
  if len(obj["owner_total_c7"])==4:
   t=obj["owner_total_c7"]
   ck(t["all"]==t["national"]+t["public"]+t["private"],"2021 original table75 owner totals mismatch")
 if not errors:
  RAW.mkdir(parents=True,exist_ok=True)
  file=RAW/("2021_junior_high_statInfId_"+ID+"_original.xlsx");file.write_bytes(blob)
  obj["original_sha256"]=hashlib.sha256(blob).hexdigest()
  obj["archive_path"]=str(file.relative_to(ROOT))
  obj["bytes"]=len(blob)
  obj["status"]="PASS_FY2021_TABLE75_ORIGINAL_FOUR_OWNER_SOURCES"
except Exception as e:errors.append(type(e).__name__+": "+str(e)[:350])
obj["checks_total"]=checks;obj["errors"]=errors;obj["passed"]=not errors
OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
text=["# C01・2021年度中学校表75原Excel直接取得","",
      "記録日時（日本時間）："+NOW,"",
      "原資料："+obj["official_metadata_url"],"",
      "原本SHA256："+str(obj["original_sha256"]),"",
      "検査件数："+str(checks)+"、不一致："+str(len(errors)),"",
      "年度新形式の4設置者シートを直接確認。国立・私立の義務教育学校の課程別セルは別途HOLD。"]
if errors:text+=["","エラー："]+["- "+e for e in errors]
DOC.write_text("\n".join(text)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"checks":checks,"errors":errors,"owners":obj["owner_total_c7"]},ensure_ascii=False))
if errors:raise SystemExit("2021 junior75 original source not verified")
