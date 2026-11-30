import json,datetime,re,unicodedata,collections,zipfile,io,csv
from pathlib import Path
import pandas as pd
p=Path("data/metadata/a05")
def norm(s):return re.sub(r"\s+","",unicodedata.normalize("NFKC",str(s)))
pref="北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄".split()
def region(v):
 n=norm(v)
 return n if n in pref else re.sub(r"[都府県]$","",n)
assert [region(v) for v in pref]==pref
assert region("京都府")=="京都" and region("東京都")=="東京"
result=[]; cells=[]
with zipfile.ZipFile("data/raw/a05/monthly/historical/mhlw-a05-historical-46361977220.zip") as z:
 for m in json.loads(z.read("manifest.json")):
  candidates=[]
  for x in m["records"]:
   if not x.get("file","").endswith((".xls",".xlsx")):continue
   book=pd.ExcelFile(io.BytesIO(z.read(x["file"])))
   for sheet in book.sheet_names:
    df=pd.read_excel(book,sheet_name=sheet,header=None,keep_default_na=False,dtype=object)
    for c in range(df.shape[1]):
     rr=[(i,region(v)) for i,v in enumerate(df.iloc[:,c]) if region(v) in pref]
     if len(rr)==47 and [v for i,v in rr]==pref:
      candidates.append((x,sheet,df,c,rr))
  record=dict(month=m["month"],candidates=[dict(file=x["file"],sheet=s,region_column=c+1,shape=list(d.shape)) for x,s,d,c,rr in candidates])
  record["status"]="unique_region_layout" if len(candidates)==1 else "ambiguous" if candidates else "missing"
  if len(candidates)==1:
   x,s,d,c,rr=candidates[0]
   record["header"]=d.iloc[:rr[0][0]].astype(str).values.tolist()
   for i,v in rr:
    for j in range(c+1,d.shape[1]):
     cells.append([m["month"],v,x["url"],x["file"],s,i+1,j+1,str(d.iat[i,j])])
  result.append(record)
with (p/"historical_t3_candidate_cells.csv").open("w",encoding="utf-8",newline="") as f:
 w=csv.writer(f);w.writerow(["month","prefecture","url","file","sheet","row","column","raw_value"]);w.writerows(cells)
counts=collections.Counter(x["status"] for x in result)
(p/"historical_t3_region_audit.json").write_text(json.dumps(dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),counts=counts,cells=len(cells),months=result,status="raw_cells_not_adopted"),ensure_ascii=False,indent=2))
print(dict(counts),len(cells))
