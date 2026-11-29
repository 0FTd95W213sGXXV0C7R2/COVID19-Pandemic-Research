"""Rebuild and verify Japan OxCGRT v1 national daily indices; Python stdlib."""
import csv, io, urllib.request, hashlib, datetime, pathlib
SOURCES = {
  "StringencyIndex": "e6cc36bd314717b3982cd712410b24266b197009",
  "GovernmentResponseIndex": "8f2e4d8ccc34256639c16133389c9d5edd0ce78c",
  "ContainmentHealthIndex": "633c43bde63749a4876b9baedbd5eca7c4afa7a1",
  "EconomicSupportIndex": "f6ce753166a6f9a8be2ef96c36b770db5ce9f3e4"
}
series = []
for name, expected in SOURCES.items():
    url = f"https://raw.githubusercontent.com/OxCGRT/covid-policy-dataset/main/data/timeseries_indices/OxCGRT_timeseries_{name}_v1.csv"
    with urllib.request.urlopen(url, timeout=90) as response:
        raw = response.read()
    actual = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert actual == expected, (name, actual, expected)
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    dates = reader.fieldnames[7:]
    matches = [r for r in reader if r["CountryCode"] == "JPN" and r["Jurisdiction"] == "NAT_TOTAL"]
    assert len(matches) == 1
    values = [matches[0][d] for d in dates]
    assert len(dates) == 1155
    assert sum(v == "" for v in values) == 59
    assert all(v == "" or 0 <= float(v) <= 100 for v in values)
    assert all(values[:1096]) and not any(values[1096:])
    if series:
        assert dates == series[0][0]
    series.append((dates, values))
out = io.StringIO(newline="")
writer = csv.writer(out, lineterminator="\n")
writer.writerow(["date","country_code","jurisdiction",*SOURCES])
for i, d in enumerate(series[0][0]):
    writer.writerow([datetime.datetime.strptime(d,"%d%b%Y").date().isoformat(),"JPN","NAT_TOTAL",*[s[1][i] for s in series]])
path = pathlib.Path("data/policy/verified/oxcgrt_jpn_daily_indices_v1.csv")
assert path.read_bytes() == out.getvalue().encode("utf-8"), "Registered CSV differs"
print("Verified 1155 rows, 4384 observations")
