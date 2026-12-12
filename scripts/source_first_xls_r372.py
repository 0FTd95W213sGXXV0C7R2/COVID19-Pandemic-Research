import json,subprocess,tempfile,datetime,math
from source_first_pipeline import ROOT,sha,put,dump,now
import xlrd
from openpyxl import load_workbook
from source_first_biff import physical_cells
def main():
 d=json.loads((ROOT/"data/audits/CODEX_ISSUE20_PHASE1_3_CHECKPOINT.json").read_bytes())
 r=next(x for x in d["official_responses"] if x.get("archive",{}).get("path","").endswith(".xls"))
 a=r["archive"];p=ROOT/a["path"];b=p.read_bytes();assert sha(b)==r["sha256"]==a["sha256"]
 result={"items":r["ids"],"source_sha256":sha(b),"source_url":r["url"],"acquired_at_jst":r["retrieved_at_jst"],"research_qa":"HOLD"}
 try:
  book=xlrd.open_workbook(file_contents=b)
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run(["libreoffice","-env:UserInstallation=file://"+tmp+"/profile","--headless","--convert-to","xlsx","--outdir",tmp,str(p)],check=True,timeout=120,capture_output=True)
   converted=load_workbook(tmp+"/"+p.stem+".xlsx",data_only=True)
   assert book.sheet_names()==converted.sheetnames
   physical=physical_cells(b)
   assert len(physical)==book.nsheets
   formulas=load_workbook(tmp+"/"+p.stem+".xlsx",data_only=False)
   bounded_checks=[]
   for sheet,physical_sheet in zip(formulas.worksheets,physical):
    for (i,j),(kind,data) in physical_sheet.items():
     value=sheet.cell(i,j)
     matched=(value.data_type=="f") if kind=="FORMULA" else (value.value is None)
     bounded_checks.append({"sheet":sheet.title,"row":i,"column":j,"kind":kind,
                            "source_record_sha256":sha(data),"matched":matched})
   formulas.close()
   records=[];issues=[]
   for s,w in zip(book.sheets(),converted.worksheets):
    seen=set()
    for i in range(s.nrows):
     for j in range(s.ncols):
      c=s.cell(i,j);v=w.cell(i+1,j+1).value
      if c.ctype in (xlrd.XL_CELL_EMPTY,xlrd.XL_CELL_BLANK):continue
      seen.add((i+1,j+1))
      if c.ctype==xlrd.XL_CELL_DATE:expected=xlrd.xldate_as_datetime(c.value,book.datemode);ok=expected==v
      elif c.ctype==xlrd.XL_CELL_BOOLEAN:ok=type(v) is bool and bool(c.value)==v
      elif c.ctype==xlrd.XL_CELL_ERROR:ok=xlrd.error_text_from_code.get(c.value)==v
      elif c.ctype==xlrd.XL_CELL_NUMBER:ok=type(v) in (int,float) and c.value==v
      else:ok=c.value==v
      rec={"sheet":s.name,"row":i+1,"column":j+1,"xls_type":c.ctype,"raw_value":c.value,"converted_value":v,"match":ok}
      records.append(rec)
      if not ok:issues.append(rec)
    for row in w.iter_rows():
     for c in row:
      if c.value is not None and (c.row,c.column) not in seen:issues.append({"sheet":s.name,"row":c.row,"column":c.column,"extra":str(c.value)})
   converted.close()
   for check in bounded_checks:
    if not check["matched"]:issues.append(check)
   payload="".join(json.dumps(x,ensure_ascii=False,default=str)+"\n" for x in records).encode()
   out=ROOT/"data/provisional/source_first/r372_H04-9.jsonl";put(out,payload)
   result.update(technical="PASS" if not issues else "HOLD",cells=len(records),mismatches=len(issues),issues=issues[:100],scope="NONEMPTY_VALUES_AND_PHYSICAL_BLANK_FORMULA_PRESENCE_FORMULA_EXPRESSION_UNVERIFIED",physical_checks=bounded_checks,output=str(out.relative_to(ROOT)),output_sha256=sha(payload))
 except Exception as e:result.update(technical="HOLD",error=type(e).__name__+": "+str(e))
 dump(ROOT/"data/audits/source_first/r372_xls.json",{"recorded_at_jst":now(),"result":result,"analysis":"NOT_RUN"})
if __name__=="__main__":main()
