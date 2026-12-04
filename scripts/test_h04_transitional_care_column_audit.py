#!/usr/bin/env python3
"""Negative/regression tests for H04 original-source state classification.

Requires the pinned original ZIP passed as argv[1]. No data are persisted to
the repo or research staging. Every intentional mutation occurs in a temporary
ZIP. Source SHA checking remains active in production; only synthetic negative
tests replace the known expected ZIP digest with the modified ZIP's digest.
"""
import copy
import hashlib
import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import h04_transitional_care_column_audit as target


def repack(data, directory, name):
    p = directory / name
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("all_sheets.json", json.dumps(data, ensure_ascii=False))
    return p


def find_sheet(data, year, name):
    matches = [
        sheet
        for wb in data["workbooks"]
        if wb["source"]["table"] == "05-1T"
        and int(wb["source"]["year"]) == year
        for sheet in wb["sheets"] if sheet["name"] == name
    ]
    if len(matches) != 1:
        raise AssertionError(("unexpected sheet matrix", year, name))
    return matches[0]


def first_region(sheet):
    raw = sheet["rawRows"]
    return next(row for row in raw if row and row[0] == "北海道")


def assert_rejected(original, directory, name, mutate):
    altered = copy.deepcopy(original)
    mutate(altered)
    archive = repack(altered, directory, name + ".zip")
    target.EXPECTED_ZIP_SHA256 = hashlib.sha256(archive.read_bytes()).hexdigest()
    try:
        target.audit(archive)
    except ValueError as ex:
        print("EXPECTED_REJECTION", name, str(ex)[:250])
        return
    raise AssertionError(("mutation was silently accepted", name))


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: test_h04_transitional_care_column_audit.py ORIGINAL_ZIP")
    original_zip = Path(sys.argv[1])
    if hashlib.sha256(original_zip.read_bytes()).hexdigest() != target.EXPECTED_ZIP_SHA256:
        raise ValueError("Source original ZIP hash mismatch")
    with zipfile.ZipFile(original_zip) as z:
        original = json.loads(z.read("all_sheets.json"))
    result = target.audit(original_zip)
    assert len(result["rows"]) == 1152
    with tempfile.TemporaryDirectory(prefix="h04-negative-") as temp:
        p = Path(temp)
        def edit(year, sheet_name, fn):
            def m(data):
                sheet = find_sheet(data, year, sheet_name)
                fn(sheet)
            return m

        negative = [
            ("2022-null-replaced-with-zero",
             edit(2022, "05-1T①", lambda s: first_region(s).__setitem__(3, 0))),
            ("2023-zero-replaced-with-null",
             edit(2023, "05-1T②", lambda s: first_region(s).__setitem__(3, None))),
            ("2017-zero-replaced-with-positive",
             edit(2017, "05-1T③", lambda s: first_region(s).__setitem__(3, 1))),
            ("2024-removed-column-reintroduced",
             edit(2024, "05-1T①", lambda s: s["rawRows"][4].__setitem__(3, "経過的要介護"))),
            ("2022-header-mislabelled",
             edit(2022, "05-1T②", lambda s: s["rawRows"][4].__setitem__(3, "不明"))),
            ("2022-total-corrupted",
             edit(2022, "05-1T③", lambda s: first_region(s).__setitem__(
                 9, first_region(s)[9] + 1))),
        ]
        for name, mutator in negative:
            assert_rejected(original, p, name, mutator)
        target.EXPECTED_ZIP_SHA256 = "0" * 64
        try:
            target.audit(original_zip)
        except ValueError as ex:
            assert "Unrecognized source ZIP hash" in str(ex)
            print("EXPECTED_REJECTION", "archive-sha256-mismatch")
        else:
            raise AssertionError("source ZIP mismatch was silently accepted")
    print("PASS: 1 intact baseline and 7 adversarial mutations rejected; HOLD maintained")


if __name__ == "__main__":
    main()
