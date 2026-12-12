import json,collections,unicodedata,subprocess
import pymupdf
from source_first_pipeline import ROOT,sha,dump,now
def norm(s):return "".join(unicodedata.normalize("NFC",s or "").split())
def main():
 audit=json.loads((ROOT/"data/audits/source_first/r374_tables.json").read_bytes())
 receipts=json.loads((ROOT/"data/audits/CODEX_ISSUE20_PHASE1_3_CHECKPOINT.json").read_bytes())
 results=[]
 for r in audit["results"]:
  item=r["items"][0];out={"item":item,"technical":"HOLD"}
  try:
   a=next(x for x in receipts["official_responses"] if item in x["ids"] and x.get("archive",{}).get("path","").endswith(".pdf"))
   b=(ROOT/a["archive"]["path"]).read_bytes();assert sha(b)==a["sha256"]==r["source_sha256"]
   payload=(ROOT/r["output"]).read_bytes();assert sha(payload)==r["output_sha256"]
   rows=[json.loads(x) for x in payload.splitlines()]
   counts=collections.Counter();issues=[]
   with pymupdf.open(stream=b,filetype="pdf") as doc:
    for c in rows:
     if c["status"]!="MATCH" or not c.get("left_bbox"):
      counts["NOT_ELIGIBLE"]+=1;continue
     p=doc[c["page"]-1];x0,y0,x1,y1=c["left_bbox"]
     # Poppler uses raster-coordinate crop at 72 dpi; integer inward rounding.
     import math
     x,y=math.ceil(x0),math.ceil(y0);w,h=math.floor(x1)-x,math.floor(y1)-y
     if w<=0 or h<=0 or p.rotation:
      counts["UNSUPPORTED_GEOMETRY"]+=1;continue
     if counts["MATCH"]+counts["MISMATCH"]>=500:
      counts["BUDGET_HOLD"]+=1;continue
     cmd=["pdftotext","-f",str(c["page"]),"-l",str(c["page"]),"-r","72","-x",str(x),"-y",str(y),"-W",str(w),"-H",str(h),"-layout",str(ROOT/a["archive"]["path"]),"-"]
     v=subprocess.check_output(cmd,timeout=15).decode("utf-8")
     status="MATCH" if norm(v)==norm(c["left"]) else "MISMATCH"
     counts[status]+=1
     if status!="MATCH":issues.append({"page":c["page"],"row":c["row"],"column":c["column"],"bbox":c["left_bbox"],"expected":c["left"],"poppler":v})
   out.update(counts=dict(counts),issues=issues,source_sha256=sha(b),scope="POPLER_CROP_TEXT_ONLY_EXISTING_CELL_GEOMETRY_NOT_INDEPENDENT_TABLE_DISCOVERY")
  except Exception as e:out["error"]=type(e).__name__+": "+str(e)
  results.append(out)
 dump(ROOT/"data/audits/source_first/r375_poppler.json",{"recorded_at_jst":now(),"results":results,"analysis":"NOT_RUN"})
if __name__=="__main__":main()
