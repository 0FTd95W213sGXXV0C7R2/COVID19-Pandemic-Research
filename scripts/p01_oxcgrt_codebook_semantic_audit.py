#!/usr/bin/env python3
"""Source-codebook-aware P01 field audit; never compute policy effects or change source data."""
import csv,hashlib,json,re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"data/policy/verified"
O=ROOT/"data/metadata/p01"
D=ROOT/"docs"
NAME="p01_oxcgrt_codebook_semantic_boundary_20261201"
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def load_csv(path):
    with path.open(newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f); return list(r),r.fieldnames
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    records,columns=load_csv(P/"oxcgrt_jpn_compact_national_v1.csv")
    adoption,adoption_cols=load_csv(P/"oxcgrt_adoption_registry.csv")
    domains,domain_cols=load_csv(P/"oxcgrt_official_ordinal_domains.csv")
    vacc,vacc_cols=load_csv(P/"oxcgrt_v_official_domains.csv")
    if len(records)!=1096 or len(columns)!=56:raise ValueError("Unexpected raw matrix size")
    if any(r["CountryCode"]!="JPN" or r["Jurisdiction"]!="NAT_TOTAL" for r in records):
        raise ValueError("Non Japanese/national observation detected")
    lookup={r["variable"]:r for r in adoption}
    if set(lookup)!=set(columns):raise ValueError("Adoption registry columns do not cover raw OxCGRT")
    checks=[];errors=[]
    for spec in domains+vacc:
        col=spec["field"]
        if col not in columns:errors.append(f"unknown field {col}");continue
        missing=sum(r[col]=="" for r in records)
        expected_missing=int(spec["missing"])
        bounds=spec["allowed"]
        nonmissing=[r[col] for r in records if r[col]!=""]
        if bounds.startswith("0.."):
            hi=int(bounds.split("..")[1])
            invalid=sum(not re.fullmatch(r"(?:\d+)(?:\.0+)?",s) or not 0<=float(s)<=hi for s in nonmissing)
        elif bounds=="age bands or 0":
            invalid=sum(not (s=="0" or re.fullmatch(r"\d{1,2}-\d{1,2} yrs",s)) for s in nonmissing)
        else:
            errors.append("Unknown recorded domain spec "+bounds);continue
        row={"field":col,"type":"V" if col.startswith("V") else "ordinal",
             "expected_missing":expected_missing,"actual_missing":missing,
             "allowed":bounds,"invalid":invalid,
             "registered_status":lookup[col]["status"],
             "registered_missing":int(lookup[col]["missing"]),
             "status":"PASS" if invalid==0 and missing==expected_missing and missing==int(lookup[col]["missing"]) else "RECHECK"}
        checks.append(row)
        if row["status"]!="PASS":errors.append(f"domain review needed for {col}")
    flags=[]
    for field in columns:
        if field.endswith("_Flag"):
            values=Counter(r[field] for r in records)
            valid=set(values)-{"","0","1"}
            if valid:errors.append(f"nonbinary flag {field}")
            mainfield=field.replace("_Flag","")
            flags.append({"field":field,"nonempty":len(records)-values[""],
                          "blank":values[""],"n0":values["0"],"n1":values["1"],
                          "status":"PASS" if not valid else "RECHECK"})
    if len(checks)!=26:errors.append(f"expected 26 ordinal/vaccine fields, got {len(checks)}")
    if len(flags)!=12:errors.append(f"expected 12 scope/sector/cost flags, got {len(flags)}")
    result={"schema":"p01_oxcgrt_codebook_semantic_boundary_v1",
            "recorded_at_jst":jst(),
            "source_codebook":"https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md",
            "source_codebook_edition":"June 2023 technical appendix",
            "archived_source_sha256":digest(P/"oxcgrt_jpn_compact_national_v1.csv"),
            "observations":len(records),"fields":len(columns),
            "ordinal_vaccine_domains_reviewed":len(checks),"passed_domains":sum(r["status"]=="PASS" for r in checks),
            "flag_columns_reviewed":len(flags),"issues":errors,"columns":checks,"flags":flags,
            "semantics_verified":[
                "C1-C7 H1 H6 H8 flags: geographic targeted=0 versus general=1, not compliance measures",
                "E1 flag: policy coverage of worker groups, not geography",
                "H7 flag: cost to individual versus public funding, not geography",
                "NAT_TOTAL reports the national overall policy environment; maximum within a limited area may be represented with targeted flag",
                "V2B and V2C values are categorical age bands, not continuous ages",
                "V4 missing is not absence of a vaccination mandate",
                "ordinal policy codes reflect recorders' judgment, may not be legal enforcement or actual compliance"
            ],
            "not_verified":[
                "Individual source notes and prefecture-level underlying legal implementation",
                "Official legal bindingness, exemptions and penalties for each policy instance",
                "Effectiveness of any policy",
                "Publication-specific revisions since archived codebook"
            ],
            "new_download":False,"statistical_analysis":False,"adoption_changed":False}
    O.mkdir(parents=True,exist_ok=True)
    (O/(NAME+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["field","type","expected_missing","actual_missing","allowed","invalid","registered_status","registered_missing","status"]
    with (O/(NAME+"_fields.csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(checks)
    report=[
      "# P01: OxCGRT公式コードブックと保存データの値域・地域適用境界",
      "",f"記録日時（日本時間）：{result['recorded_at_jst']}","",
      "一次資料："+result["source_codebook"]+" （2023年6月技術文書）",
      "対象：国内NAT_TOTAL、1096日・56列。既存公式コードブック対応表と採用登録を独立に再照合した。",
      f"序数・V項目：{len(checks)}項目、整合{result['passed_domains']}、警告{len(errors)}。",
      f"フラグ列：{len(flags)}項目。非0/1値は警告対象。","",
      "## 解釈が確定した項目",
      "- **C1-C7、H1、H6、H8のflag**：0は地理的に限定された施策、1は全体に広く適用される施策。政策の遵守率・効果・法的拘束力を直接示さない。",
      "- **E1 flag**：所得支援が対象とする雇用部門の区別であり、地理的なflagではない。",
      "- **H7 flag**：ワクチン政策の個人負担の区別であり、地理的なflagではない。",
      "- **NAT_TOTAL**：一部の地方にのみ適用された厳しい政策の値を含みうる。全国民が同一措置下に置かれたことを示すものではない。",
      "- **V2B/V2C**：年齢帯文字列を持つカテゴリ。連続値として演算しない。**V4の空欄は義務化が存在しない証拠ではない。**",
      "- **序数コードの判断と正式法規、実際の行動遵守は別の事実**。政策効果や因果関係の推定を行わない。","",
      "## 残す制約",
      "- 個別自治体の政策・法的強制力・罰則・適用例外の根拠をNAT_TOTAL値だけから確定できない。",
      "- データのnotesを時点別に検査していない。地理的対象や法改正は今後一次資料との対応が必要。",
      "- 諸領域の統計分析はユーザーが明示的に再開を指示するまで停止。",
      "- 元CSVと既存採用台帳は変更しない。行政機関への照会は行わない。",
      "",
      "## machine checks",
      *[f"- {x['field']} : {x['status']}" for x in checks if x["status"]!="PASS"],
      *([f"- {x}" for x in errors] if errors else ["不一致なし"]),
      "結果JSON：data/metadata/p01/"+NAME+".json",
      "結果項目別CSV：data/metadata/p01/"+NAME+"_fields.csv",
      ""];
    (D/"P01_OXCGRT_CODEBOOK_SEMANTIC_BOUNDARY_20261201.md").write_text(report.join("\n")+"\n",encoding="utf-8")
    print(json.dumps({"recorded_at_jst":result["recorded_at_jst"],"passes":result["passed_domains"],"flags":len(flags),"issues":errors},ensure_ascii=False))
    if errors:raise SystemExit("P01 codebook audit requires field review")
if __name__=="__main__":main()
