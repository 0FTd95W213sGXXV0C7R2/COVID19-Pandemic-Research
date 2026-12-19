import csv,json,datetime,glob,hashlib
from pathlib import Path
official={}
hashes={}
for name in sorted(glob.glob("*_JP_Region_Mobility_Report.csv")):
    hashes[name]=hashlib.sha256(Path(name).read_bytes()).hexdigest()
    for r in csv.DictReader(open(name,newline="")):
        if r["country_region_code"]!="JP" or r["sub_region_2"] or r["metro_area"] or not r["iso_3166_2_code"].startswith("JP-"): continue
        k=(r["date"],r["iso_3166_2_code"][3:])
        assert k not in official,k
        official[k]=r["residential_percent_change_from_baseline"]
mirror={}
for f in sorted(glob.glob("SUP_P02_GOOGLE_MOBILITY_JP_*.csv")):
    for row in csv.DictReader(open(f,newline="")):
        if row["geo_level"]!="prefecture": continue
        k=(row["date"],row["region_code"])
        assert k not in mirror,k
        mirror[k]=row["residential_pct_change"]
mismatch=[(k,v,official.get(k)) for k,v in mirror.items() if official.get(k)!=v]
extra=sorted(official.keys()-mirror.keys())
scope=lambda k: "2020-05-11"<=k[0]<="2022-09-25"
print(json.dumps(dict(official=len(official),mirror=len(mirror),missing=sum(k not in official for k in mirror),differing=len(mismatch),first_differences=mismatch[:12],extra=len(extra),scope_rows=sum(scope(k) for k in mirror),scope_differences=sum(scope(k) for k,_,_ in mismatch),scope_extra=sum(scope(k) for k in extra),official_csv_sha256=hashes,official_zip_sha256=hashlib.sha256(Path("official.zip").read_bytes()).hexdigest())))
