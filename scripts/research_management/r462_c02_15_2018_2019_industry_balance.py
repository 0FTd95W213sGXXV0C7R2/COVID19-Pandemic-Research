#!/usr/bin/env python3
"""R462 independently disambiguates 2018–2019 LFS employment industry tables.

Use saved original PDF bytes only. A publication's 就業者 industry row is identified
by the published total number of employed persons, never by matching the archived
e-Stat value. The separate 雇用者 table row is not substituted.
"""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path
import fitz
sys.path.insert(0,str(Path(__file__).parent))
import r461_c02_15_2018_2023_as_issued_sources as source

ROOT=source.ROOT
R461=ROOT/"data/audits/R461_C02_15_2018_2023_ISSUED_ORIGINALS_VINTAGE.json"
OUT=ROOT/"data/audits/R462_C02_15_2018_2019_EMPLOYED_INDUSTRY_BALANCE_DIRECT_QA.json"

def run():
    prior=json.loads(R461.read_text(encoding="utf-8"))
    assert prior["downloaded_pdf_count"]==67 and prior["direct_cell_comparison_count"]==153
    assert prior["errors"]==[]
    lookup,api_sha=source.archive()
    originals={(s["year"],s["month"]):s for s in prior["official_monthly_originals"]}
    prior_observations={(s["year"],s["month"]):s for s in prior["pdf_extraction_diagnostics"]}
    compared=[];rows=[];errors=[];source_receipts=[]
    for year in (2018,2019):
        for month in range(1,13):
            key=(year,month)
            receipt=originals[key]
            path=ROOT/receipt["local_path"]
            data=path.read_bytes()
            assert source.digest(data)==receipt["sha256"],("original changed",key)
            obs=prior_observations[key]
            total=obs["total"]
            assert obs["identity_year_found"] and obs["identity_month_found"] and isinstance(total,int)
            doc=fitz.open(stream=data,filetype="pdf")
            candidates=[]
            try:
                for idx,page in enumerate(doc):
                    if "産業" not in page.get_text("text"):continue
                    for row in source.table_candidates(page):
                        candidates.append({"pdf_page":idx+1,"pdf_y_rounded":row["page_y_rounded"],
                                           "values":row["values"],"row_employed_sum":sum(row["values"][:2])})
            finally:
                doc.close()
            unique={(x["pdf_page"],tuple(x["values"])):x for x in candidates}
            valid=[v for v in unique.values() if abs(v["row_employed_sum"]-total)<=2]
            if len(unique)!=2 or len(valid)!=1:
                errors.append({"year":year,"month":month,"candidate_count":len(unique),
                               "balance_matches":len(valid),"original_total":total})
                continue
            actual=valid[0]
            rows.append({"year":year,"month":month,"source_total":total,
                         "source_employed_component_total":actual["row_employed_sum"],
                         "balance_error":actual["row_employed_sum"]-total,
                         "candidate_row_count":len(unique),"unique_balance_match_count":len(valid),
                         "pdf_page":actual["pdf_page"],"pdf_y_rounded":actual["pdf_y_rounded"],
                         "source_values_15":actual["values"],
                         "excluded_employee_rows":[{"pdf_page":x["pdf_page"],"first_two_sum":x["row_employed_sum"],
                             "first_two_vs_employed_total":x["row_employed_sum"]-total}
                            for x in unique.values() if x is not actual]})
            source_receipts.append({"year":year,"month":month,"url":receipt["url"],
                "original_path":receipt["local_path"],"original_sha256":receipt["sha256"],
                "bytes":receipt["bytes"],"reused_prior_original":True})
            for code,index in (("10",3),("67",10)):
                value=actual["values"][index]; prior_value=lookup[(year,month,code)]
                compared.append({"year":year,"month":month,"industry_code":code,
                    "original_employed_industry_value":value,"archived_estat_value":prior_value,
                    "archived_minus_original":prior_value-value,"unit":"ten_thousand_persons",
                    "original_url":receipt["url"],"pdf_page":actual["pdf_page"],
                    "original_sha256":receipt["sha256"],"selection_rule":
                    "unique main-industry row whose agriculture plus nonagriculture equals the independently reported employed total (within original rounding ±2)"})
    counts=Counter("same" if c["archived_minus_original"]==0 else "different" for c in compared)
    result={"audit_id":"R462","item_id":"C02-15","recorded_at_jst":source.jst(),
        "method":"saved-original PDF, independent structural selection by published employment total",
        "source_vintage_audit":"data/audits/R461_C02_15_2018_2023_ISSUED_ORIGINALS_VINTAGE.json",
        "saved_estat_wrapper_sha256":api_sha,"new_http_downloads":0,
        "independently_reused_verified_original_pdf_count":len(source_receipts),
        "originals":source_receipts,"industry_rows":rows,
        "new_independently_verified_source_cells":compared,
        "new_comparison_count":len(compared),"equal_count":counts["same"],
        "different_count":counts["different"],"errors":errors,
        "combined_R461_R462_distinct_coordinate_count":prior["direct_cell_comparison_count"]+len(compared),
        "research_scope_limits":["The two competing rows in 2018-2019 are distinct 就業者 and 雇用者; select by the original PDF's own total, not e-Stat value.",
            "R461 verified national totals for 2018-19; these 48 newly compared industry coordinates do not overlap them.",
            "R461 and R462 still cover only 2018-2022 and 2023 Jan-Jul issued LFS PDFs, not 2023 Aug-Dec or 2024.",
            "Original PDF is a household Labour Force Survey, NOT establishment Monthly Labour Survey.",
            "Region, establishment size, employment type and full industry scope remain unverified."],
        "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"R462":"SAVED_SOURCE_INDEPENDENT_INDUSTRY_CELL_QA",
        "originals_reused":len(source_receipts),"new_cells":len(compared),
        "equal":counts["same"],"different":counts["different"],
        "combined_unique_cells":result["combined_R461_R462_distinct_coordinate_count"],
        "errors":errors,"jst":result["recorded_at_jst"]},ensure_ascii=False))
    if len(compared)!=48 or errors:
        raise SystemExit("R462 original source disambiguation incomplete; HOLD")
if __name__=="__main__":run()
