"""Reconstruct P01 national data; fail closed on source or output mismatch."""
import hashlib
import io
import csv
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/OxCGRT/covid-policy-dataset/main/data/OxCGRT_compact_national_v1.csv"
SOURCE_SHA = "fa5c95fa8f5e386517698cdc17581f7e3333348907c57ad8459c877580d0fe79"
EXPECTED = "ab51ad23d951dbbba4af03080973918abd4a89ec773f8835f38cd36ff2b5aab0"
def sha(b):
    return hashlib.sha256(b).hexdigest()
with urllib.request.urlopen(URL, timeout=120) as response:
    raw = response.read()
assert sha(raw) == SOURCE_SHA, "Source version mismatch"
reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
rows = [r for r in reader if r["CountryCode"] == "JPN" and r["Jurisdiction"] == "NAT_TOTAL"]
rows.sort(key=lambda r: r["Date"])
assert len(rows) == 1096 and len(reader.fieldnames) == 56
assert len({r["Date"] for r in rows}) == 1096
assert rows[0]["Date"] == "20200101" and rows[-1]["Date"] == "20221231"
for newline in ("\n", "\r\n"):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=reader.fieldnames, lineterminator=newline)
    writer.writeheader()
    writer.writerows(rows)
    data = out.getvalue().encode("utf-8")
    if sha(data) == EXPECTED:
        path = Path("data/policy/verified/oxcgrt_jpn_national_compact_v1.csv")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            assert path.read_bytes() == data, "Existing file differs"
        else:
            path.write_bytes(data)
        print(path, sha(data))
        break
else:
    raise SystemExit("Output differs from attached artifact; no file written.")
