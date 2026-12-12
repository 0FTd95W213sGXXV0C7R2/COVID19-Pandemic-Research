#!/usr/bin/env python3
"""R335: Verify locally archived official XLSX OOXML against an independent openpyxl read.
No network, no downloads, no statistical adoption. Fail closed on unsupported cell types.
"""
import argparse
import hashlib
import json
import posixpath
import re
import zipfile
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

from openpyxl import load_workbook
from openpyxl.styles.numbers import is_date_format
from openpyxl.utils.datetime import from_excel

ROOT = Path(__file__).resolve().parents[1]
M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P = "http://schemas.openxmlformats.org/package/2006/relationships"
Q = lambda x: "{%s}%s" % (M, x)


def display_text(node):
    """OOXML rich-text display value; exclude ruby/phonetic <rPh> annotations."""
    if node is None:
        return ""
    parts=[]
    for child in node:
        if child.tag == Q("t"):
            parts.append(child.text or "")
        elif child.tag == Q("r"):
            t=child.find(Q("t"))
            parts.append("" if t is None else (t.text or ""))
    return "".join(parts)


def cell_text(c, shared):
    t = c.attrib.get("t", "n")
    raw = c.findtext(Q("v"))
    if t == "s":
        if raw is None:
            raise ValueError("shared-string index missing")
        idx = int(raw)
        if not 0 <= idx < len(shared):
            raise ValueError("invalid shared-string index")
        return t, raw, shared[idx]
    if t == "inlineStr":
        ins = c.find(Q("is"))
        val = display_text(ins)
        return t, raw, val
    if t in ("str", "e"):
        return t, raw, raw
    if t == "b":
        return t, raw, raw == "1" if raw is not None else None
    if t in ("n", "d"):
        return t, raw, raw
    raise ValueError("unsupported XLSX cell type %s" % t)


def exact_equal(t, raw, expected, actual, number_format, epoch):
    if t == "n" and raw is not None:
        if is_date_format(number_format):
            return from_excel(float(raw), epoch=epoch) == actual
        if isinstance(actual, bool) or not isinstance(actual, (int, float, Decimal)):
            return False
        return float(raw) == float(actual)
    if t == "d" and raw is not None:
        return actual is not None and str(actual).startswith(raw[:10])
    return expected == actual


def inspect(path, meta, provisional):
    original = (ROOT / path)
    binary = original.read_bytes()
    sha = hashlib.sha256(binary).hexdigest()
    if sha != meta["sha256"] or len(binary) != meta["bytes"]:
        raise ValueError("original SHA-256/length mismatch: " + path)
    with zipfile.ZipFile(original) as z:
        if z.testzip() is not None:
            raise ValueError("ZIP CRC mismatch: " + path)
        files = set(z.namelist())
        if "[Content_Types].xml" not in files or "xl/workbook.xml" not in files:
            raise ValueError("Not an XLSX package: " + path)
        sst = []
        if "xl/sharedStrings.xml" in files:
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall(Q("si")):
                sst.append(display_text(si))
        w = ET.fromstring(z.read("xl/workbook.xml"))
        rel = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        relationships = {x.attrib["Id"]:x.attrib.get("Target","") for x in rel.findall("{%s}Relationship" % P)}
        sheets = w.find(Q("sheets"))
        if sheets is None:
            raise ValueError("sheets missing")
        book = load_workbook(original, read_only=True, data_only=True)
        if len(sheets) != len(meta["sheets"]) or len(book.worksheets) != len(meta["sheets"]):
            raise ValueError("sheet count mismatch")
        total = 0
        cached_missing = 0
        formulas = 0
        results = []
        for ix, (entry, expected) in enumerate(zip(sheets, meta["sheets"])):
            title = entry.attrib["name"]
            if title != expected["name"] or title != book.worksheets[ix].title:
                raise ValueError("sheet name/order mismatch")
            target = relationships.get(entry.attrib.get("{%s}id" % R))
            if not target:
                raise ValueError("worksheet relationship missing")
            sheet_path = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl",target))
            if sheet_path not in files:
                raise ValueError("worksheet XML missing: " + sheet_path)
            ws = book.worksheets[ix]
            if ws.max_row != expected["rows"] or ws.max_column != expected["columns"]:
                raise ValueError("worksheet dimensions mismatch: " + title)
            parsed = ET.fromstring(z.read(sheet_path))
            actual = {cell.coordinate:cell for row in ws.iter_rows() for cell in row if cell.value is not None}
            coords = set()
            cells = 0
            local_formulas = 0
            for c in parsed.iter(Q("c")):
                address = c.attrib.get("r")
                if not address or not re.fullmatch(r"[A-Z]+[1-9][0-9]*",address) or address in coords:
                    raise ValueError("invalid/duplicate cell coordinates")
                coords.add(address)
                typ, raw, want = cell_text(c, sst)
                formula = c.find(Q("f")) is not None
                local_formulas += int(formula)
                x = actual.get(address)
                val = None if x is None else x.value
                number_format = "General" if x is None else x.number_format
                if not exact_equal(typ,raw,want,val,number_format,book.epoch):
                    raise ValueError("cell mismatch %s:%s:%s original=%r openpyxl=%r" % (path,title,address,want,val))
                if formula and raw is None:
                    cached_missing += 1
                provisional.write(json.dumps({"source_sha256":sha,"source_path":path,"sheet":title,"coordinate":address,
                          "xml_type":typ,"raw_xml_value":raw,"decoded_original":want if typ != "n" else raw,
                          "readback_value":None if val is None else str(val),"formula":formula,
                          "research_status":"NOT_ADOPTED"},ensure_ascii=False,separators=(",",":"))+"\n")
                cells += 1
            unexplained=set(actual)-coords
            if unexplained:
                raise ValueError("cell(s) created without source XML: "+str(sorted(unexplained)[:5]))
            # independently verify the previously archived first-8-row source preview
            for row_index, row in enumerate(expected["preview"], 1):
                for col_index, preview_value in enumerate(row,1):
                    value=ws.cell(row_index,col_index).value
                    normalized=str(value)[:110] if value is not None else None
                    if normalized!=preview_value:
                        raise ValueError("old provenance preview mismatch %s %s [%s,%s]" % (path,title,row_index,col_index))
            total+=cells; formulas+=local_formulas
            results.append({"sheet":title,"rows":ws.max_row,"columns":ws.max_column,
                            "xml_cells":cells,"formulas":local_formulas,"mismatches":0,
                            "legacy_preview":"MATCH"})
        book.close()
    return {"id":meta["id"],"original_path":path,"sha256":sha,"bytes":len(binary),
            "sheets":results,"cells":total,"formulas":formulas,"uncached_formulas":cached_missing,"mismatches":0,
            "source_url":meta["url"]}


def main(config):
    c=json.loads((ROOT/config).read_text(encoding="utf-8"))
    provenance=json.loads((ROOT/c["provenance"]).read_text(encoding="utf-8"))
    output=ROOT/c["output"]
    audit=ROOT/c["audit"]
    for p in (output,audit):
        p.parent.mkdir(parents=True,exist_ok=True)
    results=[]
    # Archive full source-value inventory in a staging file; never publish incomplete data.
    staging=output.with_suffix(output.suffix+".tmp")
    try:
        with staging.open("w",encoding="utf-8") as f:
            for meta in provenance["originals"]:
                results.append(inspect(meta["raw_path"],meta,f))
        staging.replace(output)
    finally:
        if staging.exists():
            staging.unlink()
    obj={"schema":"source_first_xlsx_acceptance_v1",
         "recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
         "provenance":c["provenance"],"files":len(results),
         "source_cells":sum(x["cells"] for x in results),
         "formula_cells":sum(x["formulas"] for x in results),
         "uncached_formulas":sum(x["uncached_formulas"] for x in results),
         "mismatches":0,"network_requests":0,"results":results,
         "provisional_path":c["output"],"provisional_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
         "technical":"PASS","research_item_qa":"HOLD",
         "scope_note":"Physical OOXML cells and cached values only. No semantic normalization, revised-version reconciliation, or formal study adoption."}
    audit.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in obj.items() if k!="results"},ensure_ascii=False))
if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("config",type=Path)
    main(a.parse_args().config)
