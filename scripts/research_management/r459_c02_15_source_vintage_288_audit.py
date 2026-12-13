#!/usr/bin/env python3
"""R459: full 288-coordinate C02-15 archived-source lineage and 2017 vintage gate.

Only the independent audit file is created. No existing statistics are changed.
The labour-force household series must not be misclassified as the
establishment-based Monthly Labour Survey series required for some analyses.
"""
from __future__ import annotations
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
RAW=ROOT/"data/raw/research/issue20-followup/jpsre-v20-additional-responses.json"
CANDIDATE=ROOT/"data/provisional/CODEX_ISSUE20_C02_15_LFS_MONTHLY_288_HOLD.jsonl"
XLSX=ROOT/"data/raw/research/issue20-denominators/LFS-table1c3-connected.xlsx"
BASELINE=ROOT/"data/audits/CODEX_ISSUE20_C02_15_2017_VINTAGE_COMPARE.json"
OUT=ROOT/"data/audits/R459_C02_15_FULL_288_ARCHIVED_LFS_AND_2017_XLSX_VINTAGE_GATE.json"
CODE_TO_COL={"00":"E","10":"I","67":"P"}
YEARS=set(range(2017,2025))

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def key_of(entry):
    c=entry["@cat01"]
    t=entry["@time"]
    assert isinstance(t,str) and len(t)==10 and t[:4].isdigit()
    year=int(t[:4])
    month=int(t[6:8])
    assert 2017<=year<=2024 and 1<=month<=12
    assert t==f"{year}00{month:02d}{month:02d}",(c,t)
    return year,month,c

def data():
    # Verify the EXACT 64-character archived wrapper hash supplied in the historical audit.
    # This is not an independent upstream HTTP response-byte verification.
    file_digest=sha(RAW)
    previous_reported_digest="d1dbf09bfac2f9a1d24130fdf4269fc9a5683004b866d71428caaa6c2450245e"
    assert len(previous_reported_digest)==64 and file_digest==previous_reported_digest, "Archived saved JSON was modified"
    j=json.loads(RAW.read_text(encoding="utf-8"))
    block=j["c0215data"]
    assert block["pageAudit"]["complete"] is True and block["pageAudit"]["rows"]==288
    prov=block["provenance"]
    assert prov["parameters"]["statsDataId"]=="0003005880"
    assert prov["pagination"]["TOTAL_NUMBER"]==288
    records=block["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    assert len(records)==288
    official={}
    for pos,e in enumerate(records,1):
        assert e["@tab"]=="01" and e["@cat02"]=="0" and e["@cat03"]=="00"
        assert e["@area"]=="00000" and e["@unit"]=="万人"
        assert e["@cat01"] in CODE_TO_COL
        key=key_of(e)
        assert key not in official,("source duplicate",key)
        val=e["$"]
        assert str(val).isdigit()
        official[key]={"raw_value":str(val),"source_row":pos}
    expected={(y,m,cat) for y in YEARS for m in range(1,13) for cat in CODE_TO_COL}
    assert set(official)==expected,("missing",len(expected-set(official)),"extra",len(set(official)-expected))
    return official,prov,file_digest,previous_reported_digest

def parse_candidate():
    with CANDIDATE.open(encoding="utf-8") as f:
        head=json.loads(f.readline())
        assert head["source_file"]==str(RAW.relative_to(ROOT))
        assert head["formal_adoption"]=="HOLD"
        cols=head["schema"]
        assert cols==["stats_data_id","research_item_ids","codes","labels","raw_value","numeric_decimal_string","original_marker","unit","vintage","acquired_at_jst","evidence_sha256","page_start","row_in_page"]
        seen={}
        for ln,line in enumerate(f,2):
            if not line.strip(): continue
            v=json.loads(line)
            assert len(v)==len(cols),("bad row width",ln)
            d=dict(zip(cols,v))
            assert d["stats_data_id"]=="0003005880" and d["research_item_ids"]==["C02-15"]
            assert d["unit"]=="万人" and d["codes"]["@unit"]=="万人"
            assert d["original_marker"] is None and str(d["raw_value"]).isdigit()
            assert str(d["numeric_decimal_string"])==str(d["raw_value"])
            key=key_of(d["codes"])
            assert key not in seen,("candidate duplicate",key)
            seen[key]=d
    assert len(seen)==288
    return seen

def official_connected():
    original=json.loads(BASELINE.read_text(encoding="utf-8"))
    assert sha(XLSX)==original["official_workbook"]["sha256"]
    assert original["comparisons"]==36 and len(original["rows"])==36
    wb=load_workbook(XLSX,read_only=True,data_only=True)
    found=[]
    sheets={}
    for sheet in wb.worksheets:
        sheets[sheet.title]={"rows":sheet.max_row,"cols":sheet.max_column}
        # Only mark workbook cells as valid where their values exactly match
        # an already-established source coordinate (R421's 2017 mapping).
        if sheet.max_row<201 or sheet.max_column<16:continue
        sample=[sheet[f"{c}190"].value for c in CODE_TO_COL.values()]
        if sample==[original["rows"][i]["connected_value"] for i in (0,1,2)]:
            found.append(sheet)
    assert len(found)==1,("workbook vintage sheet ambiguous",list(sheets))
    ws=found[0]
    results={}
    for row in original["rows"]:
        year,month,code=2017,row["month"],row["industry_code"]
        key=(year,month,code)
        assert code in CODE_TO_COL and row["workbook_cell"]==f"{CODE_TO_COL[code]}{189+month}"
        val=ws[row["workbook_cell"]].value
        assert isinstance(val,(int,float))
        assert int(val)==val
        val=int(val)
        assert val==row["connected_value"],("baseline XLSX changed",key,val,row["connected_value"])
        assert row["database_value"]==row["database_value"]
        results[key]={"database_value":row["database_value"],"connected_value":val,
                      "workbook_cell":row["workbook_cell"],
                      "delta_connected_minus_archived":val-row["database_value"]}
    wb.close()
    return results,original,sheets,ws.title

def run():
    stamp=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
    official,prov,file_digest,reported_digest=data()
    candidate=parse_candidate()
    mismatches=[]
    for key,source in official.items():
        d=candidate.get(key)
        if d is None: mismatches.append({"key":key,"reason":"candidate_missing"});continue
        if (d["raw_value"]!=source["raw_value"] or d["row_in_page"]!=source["source_row"]
            or d["codes"]["@cat01"]!=key[2] or d["codes"]["@time"]!=f"{key[0]}00{key[1]:02d}{key[1]:02d}"):
            mismatches.append({"key":key,"reason":"source-candidate mismatch",
                               "source":source,"candidate":d["raw_value"]})
    assert not mismatches,("strict API 288 mismatch",mismatches[:6])
    baseline_rows,baseline,sheets,sheet=official_connected()
    assert len(baseline_rows)==36
    by_industry=Counter()
    mismatch_by_industry=Counter()
    by_month=[]
    for key,rec in sorted(baseline_rows.items()):
        assert official[key]["raw_value"]==str(rec["database_value"])
        by_industry[key[2]]+=1
        if rec["delta_connected_minus_archived"]!=0: mismatch_by_industry[key[2]]+=1
        by_month.append({
            "year":key[0],"month":key[1],"industry_code":key[2],
            "official_saved_database":rec["database_value"],
            "official_connected_table1c3":rec["connected_value"],
            "connected_minus_saved":rec["delta_connected_minus_archived"],
            "workbook_cell":rec["workbook_cell"]
        })
    assert dict(by_industry)=={"00":12,"10":12,"67":12}
    assert dict(mismatch_by_industry)=={"00":12,"10":12}
    assert all(rec["connected_minus_saved"]==0 for rec in by_month if rec["industry_code"]=="67")
    raw_2017_2024_by_year={str(y):sum(1 for k in official if k[0]==y) for y in YEARS}
    assert all(n==36 for n in raw_2017_2024_by_year.values())
    result={
        "recorded_at_jst":stamp,
        "audit_id":"R459",
        "item_id":"C02-15",
        "official_saved_api":{"path":str(RAW.relative_to(ROOT)),"sha256":file_digest,
                              "historical_reported_checksum":reported_digest,
                              "whole_saved_wrapper_matches_reported_checksum":file_digest==reported_digest,
                              "digest_contract":"Saved GitHub JSON bytes rehashed independently and agree with historical complete 64-character SHA-256; upstream HTTP source bytes separately unverified",
                              "id":"0003005880","download_jst":prov["retrievedAtJST"],
                              "total":288,"source":"e-Stat getStatsData saved wrapper",
                              "upstream_original_http_bytes_independently_verified":False},
        "saved_provisional":{"path":str(CANDIDATE.relative_to(ROOT)),"sha256":sha(CANDIDATE)},
        "full_archived_api_against_candidate":{
            "scope":"2017–2024, 12 months/year, 3 category codes 00/10/67, national, all-age, total, ten-thousand persons",
            "source_cells":288,"candidate_cells":288,"unique_coordinates":288,
            "missing_coordinates":0,"extra_coordinates":0,"literal_value_mismatch":0,
            "years":raw_2017_2024_by_year,
        },
        "connected_workbook":{"path":str(XLSX.relative_to(ROOT)),
                              "sha256":sha(XLSX),
                              "official_source_url":baseline["official_workbook"]["url"],
                              "retrieved_at_jst":baseline["official_workbook"]["retrieved_at_jst"],
                              "sheets":sheets,"validated_sheet":sheet},
        "2017_original_to_connected_version":{
            "coordinates_compared":len(by_month),
            "same":len(by_month)-sum(mismatch_by_industry.values()),
            "different":sum(mismatch_by_industry.values()),
            "by_industry":{str(k):{"compared":by_industry[k],"different":mismatch_by_industry[k]} for k in CODE_TO_COL},
            "per_coordinate":by_month,
            "interpretation":"Archived database/source series and publication connected long series are distinct vintages; differences must NOT be overwritten or combined.",
        },
        "version_boundary":{
            "benchmark": "2020 census based series; retrospective adjusted to different intervals and table publication editions",
            "reference":"data/audits/CODEX_ISSUE20_SCOPE_CONTENT_RECONCILIATION.json",
            "2017_observation":"2017 differs in 24/36 validated coordinates (industry 00/10); industry 67 matches all 12.",
            "industry_classification":"The 14th Japan Standard Industrial Classification began affecting LFS basic results in Jan 2026; DO NOT claim this reclassification explains 2017 differences.",
        },
        "categorical_limitations":[
            "0003005880 is Labour Force Survey person-level household-derived national monthly series; not establishment-based Monthly Labour Survey end-month workers.",
            "2017 workbook was validated only on 36 known mapped cells, not all 2018–2024 coordinates or original as-released monthly files.",
            "Neither raw API payload independent upstream byte SHA nor historical issue-month originals have been verified in this round.",
            "Age/industry/sex/region/establishment-size/employment-type required research dimensions remain unresolved.",
            "A successful 288/288 saved-data check is not source vintage or full research-item validation."
        ],
        "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN",
        "status":"ARCHIVED_288_AND_2017_36_LITERALS_VERIFIED_VINTAGE_SEPARATION_REQUIRED"
    }
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"id":"R459","status":result["status"],"archived_cells":288,
                      "2017_vintage_different":sum(mismatch_by_industry.values()),
                      "2017_vintage_same":len(by_month)-sum(mismatch_by_industry.values()),
                      "jst":stamp,"audit_sha256":sha(OUT)},ensure_ascii=False))

if __name__=="__main__":
    run()
