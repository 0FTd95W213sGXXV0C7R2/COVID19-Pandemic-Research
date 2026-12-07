"""Independently verify committed WHO GHE parts and inventory workbook structure."""
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path
from datetime import datetime, timezone, timedelta
from openpyxl import load_workbook

ROOT = Path("data/raw/H01-12/WHO_GHE_2023")
manifest = json.loads((ROOT / "manifest.json").read_text())
expected = {(m, str(y)) for m in ("daly", "yll", "yld") for y in range(2019, 2024)}
keys = [(r["measure"], str(r["year"])) for r in manifest]
if len(keys) != 15 or set(keys) != expected:
    raise ValueError("Manifest coverage mismatch")
results = []
for r in manifest:
    result = {"measure": r["measure"], "year": r["year"]}
    try:
        if r["status"] != "VERIFIED_XLSX":
            raise ValueError("Acquisition incomplete")
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "source.xlsx"
            h = hashlib.sha256()
            total = 0
            with target.open("wb") as out:
                for i, part in enumerate(r["parts"]):
                    path = Path(part["path"])
                    expected_path = ROOT / r["measure"] / str(r["year"]) / r["sha256"] / f"part-{i:04d}.bin"
                    if path != expected_path:
                        raise ValueError("Unexpected part path/order")
                    data = path.read_bytes()
                    if len(data) != part["bytes"] or hashlib.sha256(data).hexdigest() != part["sha256"]:
                        raise ValueError("Part mismatch")
                    h.update(data)
                    total += len(data)
                    out.write(data)
            if total != r["bytes"] or h.hexdigest() != r["sha256"]:
                raise ValueError("Original mismatch")
            with zipfile.ZipFile(target) as z:
                if z.testzip() is not None:
                    raise ValueError("ZIP CRC failure")
            wb = load_workbook(target, read_only=True, data_only=True)
            try:
                sheets = []
                for ws in wb.worksheets:
                    matches = []
                    for row in ws.iter_rows():
                        for cell in row:
                            if isinstance(cell.value, str) and cell.value.strip().casefold() in {"japan", "jpn", "392"}:
                                matches.append(cell.coordinate)
                    sheets.append({"sheet": ws.title, "rows": ws.max_row, "columns": ws.max_column, "japan_label_cells": matches})
                result.update(status="VERIFIED", sha256=h.hexdigest(), bytes=total, sheets=sheets)
            finally:
                wb.close()
    except Exception as exc:
        result.update(status="FAILED", error=repr(exc))
    result["recorded_jst"] = datetime.now(timezone(timedelta(hours=9))).isoformat()
    results.append(result)
output = Path("data/metadata/H01-12_WHO_GHE_INDEPENDENT_AUDIT.json")
output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
if any(r["status"] != "VERIFIED" for r in results):
    raise SystemExit(1)
