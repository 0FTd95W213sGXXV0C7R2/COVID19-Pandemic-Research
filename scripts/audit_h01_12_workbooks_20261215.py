import json, hashlib, subprocess, io, datetime
from decimal import Decimal
from pathlib import Path
from openpyxl import load_workbook

audit = json.loads(Path("data/audits/CHATGPT_H01_12_WHO_2019_COVID19_METHODS_AND_ELIGIBILITY_20261215.json").read_text())
targets = audit["workbook_comparison_targets"]["rows"]
results = []
files = []
for entry in audit["workbook_path_probe"]["results"]:
    sha = entry["sha"]
    raw = subprocess.check_output(["git", "cat-file", "blob", sha])
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == sha
    wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True, keep_links=False)
    notes = [[str(v) for v in row if v is not None] for row in wb["Notes"].iter_rows(max_row=40,max_col=20,values_only=True)]
    header_sheet=wb["All ages"]
    header_sheet.reset_dimensions()
    headers=[[str(v) for v in row if v is not None] for row in header_sheet.iter_rows(max_row=12,max_col=15,values_only=True)]
    files.append({"headers":headers,"notes":notes,"blob":sha,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"sheets":wb.sheetnames})
    for target in targets:
        year, metric, sex, age = target["key"].split("|")
        if int(year)!=entry["y"] or metric.lower()!=entry["m"]: continue
        result = {"key":target["key"],"status":"INDETERMINATE"}
        try:
            ws=wb[age]
            ws.reset_dimensions()
            rownum={"TOTAL":61,"MALE":282,"FEMALE":503}[sex]
            # Historical coordinates are candidates only. Preserve row and column headers for independent semantic review.
            rows=list(ws.iter_rows(min_row=1,max_row=rownum,max_col=91,values_only=True))
            row=rows[rownum-1]
            value=row[90]
            result.update({"cell":f"CM{rownum}","raw":value,"row_labels":[str(v) for v in row[:12]],"column_headers":[str(r[90]) for r in rows[:20]]})
            observed=Decimal(str(value))*1000
            expected=Decimal(str(target["expected_years"]))
            tolerance=Decimal("0.005")*len(target["components"])
            result.update({"observed_years":str(observed),"expected_years":str(expected),"residual":str(observed-expected),"tolerance":str(tolerance),"numeric_candidate_match":abs(observed-expected)<=tolerance})
        except Exception as e:
            result["error"]=str(e)
        results.append(result)
    wb.close()
out={"recorded_at_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"files":files,"results":results,"formal_status":"HOLD","note":"Candidate coordinates require semantic review of headers and units before PASS."}
Path("h01_12_workbook_audit_result.json").write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str))
print(json.dumps({"file_metadata":files},ensure_ascii=False,default=str))
print(json.dumps({"files":len(files),"rows":len(results),"numeric_candidate_matches":sum(r.get("numeric_candidate_match",False) for r in results)}))
