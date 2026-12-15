"""Read-only diagnostic for the five fixed e-Stat NCR 5-1-A originals."""
import hashlib
import json
import sys
import zipfile
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

import openpyxl

root = Path(sys.argv[1])
ans = []
for year in range(2019, 2024):
    p = root / f"ncr-{year}-5-1-A.xlsx"
    pdf = root / f"ncr-{year}-report.pdf"
    with zipfile.ZipFile(p) as z:
        s = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    dims = s.find("{*}dimension").attrib["ref"]
    body = s.findall("{*}sheetData/{*}row")
    b = openpyxl.load_workbook(p, read_only=True, data_only=True)
    sheet = b["Sheet1"]
    default = len(list(sheet.iter_rows(values_only=True)))
    sheet.reset_dimensions()
    rows = list(sheet.iter_rows(values_only=True))
    assert dims == "A1:J1" and default == 1 and len(rows) == len(body) == 28
    assert rows[0][1:] == ("部位","ICD-10","集計対象数","限局","リンパ節転移","隣接臓器浸潤","遠隔転移","不明","領域")
    assert rows[-2][1] == "多発性骨髄腫" and rows[-1][1] == "白血病"
    assert all(x is None for row in rows[-2:] for x in row[3:])
    d = []
    for ix,r in enumerate(rows[1:-2],2):
        assert isinstance(r[3],int) and r[3]>0
        assert all(isinstance(x,(float,int)) for x in r[4:10])
        vals = [Decimal(str(x)) for x in r[4:10]]
        s0 = Decimal(100)-sum(vals[:5])
        s1 = vals[5]-sum(vals[1:3])
        assert abs(s1)<Decimal("0.00000001")
        d.append({"row":ix,"site":r[1],"icd10":r[2],"five_share_shortfall_percentage_points":str(s0),"area_minus_two_components_pp":str(s1)})
    sha = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
    ans.append({"diagnosis_year":year,"workbook_sha256":sha(p),"report_sha256":sha(pdf),"workbook_dimension":dims,"default_readonly_rows":default,"actual_xml_rows":len(body),"after_reset_rows":len(rows),"numeric_rows":len(d),"not_applicable_rows":[27,28],"regional_subtotal_consistent_rows":len(d),"five_share_shortfall_rows_gt_0_001pp":sum(Decimal(x["five_share_shortfall_percentage_points"])>Decimal(".001") for x in d),"largest_shortfall":max(d,key=lambda x:Decimal(x["five_share_shortfall_percentage_points"])),"row_diagnostics":d})
    b.close()
print(json.dumps({"openpyxl_version":openpyxl.__version__,"workbooks":ans},ensure_ascii=False))
