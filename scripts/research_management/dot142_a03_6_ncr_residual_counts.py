"""Read saved Table 5-1-A percentages and test count reconstructions."""
import json
import sys
from decimal import Decimal
from pathlib import Path
import openpyxl

root = Path(sys.argv[1])
tol = Decimal("0.000001")
a_labels = ("部位","ICD-10","集計対象数","限局","リンパ節転移","隣接臓器浸潤","遠隔転移","不明","領域")
b_labels = a_labels[:3]+("上皮内",)+a_labels[3:]
ids = ["000032202450","000040162835","000040265894","000040398949","000040399539"]
def rows(path):
    with path.open("rb") as f:
        w = openpyxl.load_workbook(f, read_only=True, data_only=True)
        s = w.active
        s.reset_dimensions()
        ans = list(s.values)
        w.close()
    return ans
def counts(vals, n):
    result=[]
    errors=[]
    for v in vals:
        k=Decimal(str(v))*n/100
        pk=round(k)
        result.append(pk)
        errors.append(abs(k-pk))
    return result,errors
out={}
for y,id_ in zip(range(2019,2024),ids):
    a=rows(root/f"ncr-{y}-5-1-A.xlsx")
    b=rows(next(root.glob(f"A03-6-{id_}-*.xlsx")))
    assert a[0][1:]==a_labels
    assert len(a)==28 and all(not any(v is not None for v in r[3:]) for r in a[26:])
    bclass="B_SCOPE_SUPPORTED_BY_HEADER_AND_ICD" if b[0][1:]==b_labels and b[1][2]=="C00-C96 D00-D09" and len(b)==13 else "EXCLUDE_NOT_CONFIRMED_5_1_B"
    a_main={}
    pending=[]
    for ir,r in enumerate(a[1:26],2):
        n=r[3]
        nums,errors=counts(r[4:9],n)
        item={"excel_row":ir,"site":r[1],"icd10":r[2],"cases_D":n,"five_category_integer_candidates":nums,"max_integer_deviation":str(max(errors)),"residual_cases":None}
        if max(errors)<=tol and sum(nums)<=n and min(nums)>=0:
            item["residual_cases"]=n-sum(nums)
        pending.append(item)
        a_main[r[1]]=item
    bs=[]
    if bclass.startswith("B_SCOPE"):
        for ir,r in enumerate(b[1:],2):
            aa=a_main.get(r[1])
            assert aa and str(r[2]).split()[0]==aa["icd10"]
            n=r[3]
            nums,errors=counts(r[4:10],n)
            st="NOT_COMPARABLE_DIFFERENT_DENOMINATOR" if aa["cases_D"]!=n else "NOT_COMPARABLE_DIFFERENT_CATEGORY_COUNTS"
            if aa["cases_D"]==n and aa["five_category_integer_candidates"]==nums[1:] and max(errors)<=tol and aa["residual_cases"] is not None:
                st="MATCH" if aa["residual_cases"]==nums[0] else "MISMATCH"
            bs.append({"B_row":ir,"A_row":aa["excel_row"],"site":r[1],"B_cases":n,"A_cases":aa["cases_D"],"status":st})
    out[y]={"A_rows":pending,"B_identity_status":bclass,"B_candidates":bs}
print(json.dumps(out,ensure_ascii=False))
