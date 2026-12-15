#!/usr/bin/env python3
"""Independent offline ZIP/XML extraction for stored MHLW 2024-11 prefectural XLSX.
Never calls the network; never executes formulas, custom XML or external links.
Source only; no C/I/A promotion.
"""
import datetime
import hashlib
import json
import pathlib
import re
import sys
import zipfile
import unicodedata
from collections import Counter
from decimal import Decimal
from xml.etree import ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/research/r475_c02_15_mhlw_local_202411/0611.xlsx"
OUT = ROOT / "data/audits/CHATGPT_C02_21_MHLW_202411_INDEPENDENT_FOUR_SHEET_SOURCE_AUDIT_20261215.json"
EXPECTED = "99036d18b2078a992dd3fd3170456b20aa1d312c302a85c72fe9bd6f595008cc"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"

def decode_value(cell, shared):
    typ = cell.attrib.get("t", "n")
    v = cell.find(S + "v")
    raw = v.text if v is not None else None
    if typ == "s":
        return shared[int(raw)], "shared_string", raw
    if typ == "inlineStr":
        return "".join((t.text or "") for t in cell.iter(S + "t")), "inline_string", raw
    if typ in ("str", "e"):
        return raw, typ, raw
    if typ == "b":
        return (raw == "1"), "boolean", raw
    if raw is None:
        return None, "blank", None
    try:
        return str(Decimal(raw)), "decimal_original_text", raw
    except Exception:
        return raw, "uninterpreted", raw

def run():
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
    original = SOURCE.read_bytes()
    digest = hashlib.sha256(original).hexdigest()
    errors = []
    if digest != EXPECTED:
        errors.append("original SHA-256 mismatch")
    if len(original) != 41728:
        errors.append("original byte length mismatch")

    canonical_prefectures = "北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄".split()
    assert len(canonical_prefectures) == 47
    sheet_evidence = []
    zip_names = []
    with zipfile.ZipFile(SOURCE, "r") as z:
        zip_names = z.namelist()
        crc_bad = z.testzip()
        if crc_bad:
            errors.append("ZIP CRC mismatch in " + crc_bad)
        if len(zip_names) != 31:
            errors.append("unexpected ZIP part count")
        if sum(m.file_size for m in z.infolist()) > 4_000_000:
            errors.append("ZIP expanded limit exceeded")
        if any(p.startswith("/") or ".." in p.split("/") for p in zip_names):
            errors.append("ZIP entry traversal detected")
        xml_names = [n for n in zip_names if n.endswith((".xml", ".rels"))]
        unsafe_xml_parts = []
        for name in xml_names:
            raw = z.read(name)
            if any(token in raw.lower() for token in (b"<!doctype", b"<!entity", b"xi:include", b"xml:base")):
                unsafe_xml_parts.append(name)
        if unsafe_xml_parts:
            errors.append("unexpected prohibited XML construct: " + ",".join(unsafe_xml_parts))
        item1 = z.read("customXml/item1.xml")
        empty_office_pi = item1.count(b"<?mso-contentType?>")
        if empty_office_pi != 1:
            errors.append("expected exactly one empty Office processing instruction")
        # PI is inert and in the unused customXml item. No DTD, external evaluation, or
        # mutation of the original file occurs in this audit.
        workbook = ET.fromstring(z.read("xl/workbook.xml"))
        rel = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        targets = {x.get("Id"):x.get("Target") for x in rel.findall(PR+"Relationship")}
        sst=[]
        if "xl/sharedStrings.xml" in zip_names:
            share = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in share.findall(S+"si"):
                sst.append("".join(t.text or "" for t in si.iter(S+"t")))
        names=[]
        for sheet in workbook.findall(S+"sheets/"+S+"sheet"):
            name=sheet.get("name")
            ident=sheet.get(R+"id")
            target=targets.get(ident)
            if not target:
                errors.append("missing relationship for "+name)
                continue
            if target.startswith("/"):
                target=target.lstrip("/")
            else:
                target="xl/"+target.lstrip("./")
            names.append(name)
            root=ET.fromstring(z.read(target))
            cells=[]
            forms=[]
            for c in root.iter(S+"c"):
                ref=c.get("r")
                value,ctype,raw=decode_value(c,sst)
                f=c.find(S+"f")
                if f is not None:
                    forms.append(ref)
                cells.append({"ref":ref,"value":value,"class":ctype,"original_numeric_text":raw if ctype=="decimal_original_text" else None,"formula_present":f is not None})
            coord={x["ref"]:x["value"] for x in cells}
            classification=Counter(x["class"] for x in cells)
            flags=[x for x in cells if x["class"] in ("shared_string","inline_string","str") and str(x["value"]).strip() in ("X","x","ｘ","×","－","-","***")]
            prefecture_labels=[x for x in cells if re.fullmatch(r"A(?:[8-9]|[1-5][0-9]|6[0-3])", x["ref"] or "") and x["class"] in ("shared_string","inline_string","str")]
            prefecture_records=[]
            for k, label in enumerate(prefecture_labels):
                ref=label["ref"]
                row=int(ref[1:])
                raw_name=unicodedata.normalize("NFKC",str(label["value"])).replace(" ","").replace("　","")
                canonical=canonical_prefectures[k] if k<47 else None
                if canonical is None or not raw_name.startswith(canonical):
                    errors.append("prefecture classification mismatch "+name+" "+ref)
                source_cell=next((c for c in cells if c["ref"]=="B"+str(row)),None)
                if not source_cell or source_cell["class"]!="decimal_original_text" or source_cell["formula_present"]:
                    errors.append("non-numeric or formula prefecture worker count "+name+" B"+str(row))
                prefecture_records.append({"prefecture":canonical,"source_row":row,"original_industry_size_table":name,"source_label":label["value"],"source_cell":"B"+str(row),"workers_thousand_original_text":source_cell["value"] if source_cell else None,"unit":"千人"})
            if len(prefecture_records)!=47:
                errors.append("expected 47 prefecture source workers in "+name)
            notes=[x["value"] for x in cells if x["class"] in ("shared_string","inline_string","str") and isinstance(x["value"],str) and ("東京都の数値を訂正" in x["value"] or "全国の数値は" in x["value"])]
            sheet_evidence.append({
                "sheet":name,"xml_part":target,"cell_count":len(cells),"classes":dict(classification),
                "national_label_raw":coord.get("A6"),"national_B6_raw":coord.get("B6"),
                "header_B4_raw":coord.get("B4"),"header_B5_raw":coord.get("B5"),
                "prefecture_labels_observed":len(prefecture_labels),
                "prefecture_worker_records":prefecture_records,
                "prefecture_label_samples":prefecture_labels[:7],
                "formula_coords":forms,"source_markers":flags,
                "notes":notes,
                "all_cells":cells
            })
    if [x["sheet"] for x in sheet_evidence] != ["0611T1","0611T2","0611T3","0611T4"]:
        errors.append("unexpected source sheet names or order")
    if len(sheet_evidence) != 4:
        errors.append("expected exactly four statistical sheets")
    if sum(x["cell_count"] for x in sheet_evidence) != 2556:
        errors.append("expected 4x639 stored cell coordinates including XML empty stubs")
    if not all(str(x["national_label_raw"]).startswith("全国") for x in sheet_evidence):
        errors.append("national label in A6 not found in all sheets")
    result={
        "audit_id":"C02-15-21","recorded_at_jst":now,"item_id":"C02-15",
        "scope":"MHLW local survey 2024-11 4-sheet original; version includes Tokyo 2025-09-30 revision notice",
        "original_url":"https://www.mhlw.go.jp/toukei/itiran/roudou/monthly/r06/0611/xlsx/0611.xlsx",
        "original_first_acquired_at_jst":"2026-12-14T16:23:24.178+09:00",
        "source_archive":"JPSRE owner original, transferred via authenticated chunks to research GitHub; official site downloads during this audit: zero",
        "original_sha256_expected":EXPECTED,"independent_original_sha256":digest,"bytes":len(original),
        "zip_members":len(zip_names),"zip_crc_failed_part":crc_bad,
        "empty_customxml_office_pi_count":empty_office_pi,
        "sheet_names":[s["sheet"] for s in sheet_evidence],
        "all_sheet_cell_counts":[s["cell_count"] for s in sheet_evidence],
        "total_cell_coordinates":sum(s["cell_count"] for s in sheet_evidence),
        "prefectural_worker_rows_verified":sum(len(s["prefecture_worker_records"]) for s in sheet_evidence),
        "errors":errors,
        "qa_source":"BOUNDED_PARSE_PASS_IF_NO_ERRORS",
        "qa_coverage":"PARTIAL_ACQUISITION",
        "qa_integration":"NOT_ASSESSED","qa_analysis":"NOT_AUTHORIZED",
        "limitations":["No worker-code security gate bypass in JPSRE deployed runtime","Prefecture worker count B-column raw cells and 47 row-label prefixes verified, but detailed definitions and other indicators remain for coverage/meaning QA","2024-11 revised values must not be mixed with earlier official vintages","Not detailed industry by employment type/sex/age"],
        "sheets":sheet_evidence
    }
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("recorded_at_jst","bytes","zip_members","empty_customxml_office_pi_count","sheet_names","all_sheet_cell_counts","total_cell_coordinates","errors")},ensure_ascii=False))
    return 0 if not errors else 1

if __name__=="__main__":
    sys.exit(run())
