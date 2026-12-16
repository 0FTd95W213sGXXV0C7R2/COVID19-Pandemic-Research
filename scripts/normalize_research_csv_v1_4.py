"""Conservative canonical CSV migration. Unsupported records go to quarantine.
Run: python scripts/normalize_research_csv_v1.py INPUT OUTPUT
Original files are never modified. Output is not analysis-authorized.
Revision 1.1: pilot missingness and sex mapping; source_id hashes input CSV, not primary statistical original.
"""
import csv, json, hashlib, sys, re, calendar
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
COLS = "item_id series_id indicator variable_class period_start period_end time_grain calendar_basis region_level region_code age_group sex population_group category_code value unit numerator denominator missing_reason definition_version source_id source_url source_locator quality_status analysis_permission notes recorded_jst".split()
JP = dict(zip("項目ID 指標名 変数分類 観測期間 時間粒度 地域粒度 地域コード 属性 実測値 単位 分母 出典 原本内位置 品質判定 研究上の注意点 記録日時".split(), "item_id indicator variable_class period time_grain region_level region_code category_code value unit denominator source_url source_locator quality_status notes original_recorded_jst".split()))
def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()
def bounds(p, grain, basis):
    if grain == "day":
        d=date.fromisoformat(p); return str(d),str(d)
    if grain == "month":
        y,m=map(int,p.split("-")); return str(date(y,m,1)),str(date(y,m,calendar.monthrange(y,m)[1]))
    if grain == "year":
        y=int(p); return (str(date(y,4,1)),str(date(y+1,3,31))) if basis=="fiscal" else (str(date(y,1,1)),str(date(y,12,31)))
    if grain=="quarter":
        m=re.fullmatch(r"(\d{4})Q([1-4])",p)
        if not m: raise ValueError("invalid quarter")
        y,q=map(int,m.groups()); first=3*q-2; last=3*q
        return str(date(y,first,1)),str(date(y,last,calendar.monthrange(y,last)[1]))
    raise ValueError("unsupported grain")
def normalize(raw, source_hash, line):
    if not set(JP).issubset(raw):
        raise ValueError("unregistered schema")
    a={JP[k]:raw[k] for k in JP}
    original_grain=a["time_grain"]
    if a["item_id"]=="NEW-SUPPLY-01":
        if original_grain=="月内4週間": raise ValueError("exact four-week bounds unknown")
        if original_grain=="複数月の配布期間":
            m=re.fullmatch(r"(\d{4})-(\d{2})/(\d{2})",a["period"])
            if not m: raise ValueError("invalid multi-month period")
            y,m1,m2=map(int,m.groups())
            a["period"]=str(date(y,m1,1))+"/"+str(date(y,m2,calendar.monthrange(y,m2)[1]))
            a["time_grain"]="指定期間"
        elif original_grain=="期間累計": a["time_grain"]="指定期間"
        elif original_grain=="時点累計": a["time_grain"]="日次"
        elif original_grain=="年度次": a["time_grain"]="年度"
        elif original_grain=="年内月平均":
            a["period"]=a["period"].removesuffix("月平均")
            a["time_grain"]="年次"
        if a["region_level"]=="都道府県" and re.fullmatch(r"(0[1-9]|[1-3][0-9]|4[0-7])",a["region_code"]): a["region_code"]+="000"
    if a["item_id"] not in {"E00-1","E00-7","E00-8","H02-11","C01-1","C01-12","C01-16","P01-2","P01-20","P01-8","P01-12","P02-1","NEW-SUPPLY-01"}:
        raise ValueError("item mapping not approved")
    if a["region_level"] in {"全国","全国（中学校）","全国集計（対象群限定）"} and a["region_code"] in {"","JPN","00000","NAT_TOTAL"}:
        region,code="national","00000"
    elif a["region_level"]=="都道府県" and re.fullmatch(r"(0[1-9]|[1-3][0-9]|4[0-7])000",a["region_code"]):
        region,code="prefecture",a["region_code"]
    else: raise ValueError("unmapped region")
    grain={"日次":"day","月次":"month","年次":"year","年度":"year","指定期間":"interval","四半期":"quarter"}.get(a["time_grain"])
    basis="fiscal" if a["time_grain"]=="年度" else "calendar"
    p=a["period"].replace("～","/")
    if "/" in p:
        start,end=p.split("/")
        start,end=str(date.fromisoformat(start)),str(date.fromisoformat(end))
        if grain=="year" and (start[5:]!="01-01" or end!=start[:4]+"-12-31"):
            raise ValueError("unverified annual basis")
        if grain=="month" and bounds(start[:7],grain,"calendar")!=(start,end):
            raise ValueError("unverified monthly interval")
        if grain not in {"year","month","interval"}: raise ValueError("unverified interval")
    else:
        start,end=bounds(p,grain,basis)
    if start>end: raise ValueError("reversed dates")
    value=a["value"].strip()
    if value:
        if not Decimal(value).is_finite(): raise ValueError("nonfinite")
    else:
        if not (a["item_id"]=="E00-8" and p=="2020-05-09" and a["category_code"]=="日次報告増分（差分）"):
            raise ValueError("missing reason requires mapping")
        a["missing_reason"]="first_difference_unavailable"
    if a["denominator"]:
        try:
            if not Decimal(a["denominator"]).is_finite(): raise ValueError("invalid denominator")
        except InvalidOperation:
            a["notes"] += "; original denominator: "+a["denominator"]
            a["denominator"]=""
    # Preserve original category and source definition; do not merge distinct sources.
    version="UNVERIFIED:"+digest(a["source_url"]+"|"+a["category_code"])[:20]
    if a["item_id"]=="E00-1":
        if start<"2022-09-26"<=end: raise ValueError("reporting transition crossed")
        if start=="2022-09-26":
            if end!=start: raise ValueError("reporting transition crossed")
            version += ":transition20220926"
        else:
            version += ":pre20220926" if end<"2022-09-26" else ":post20220926"
    a.update(period_start=start,period_end=end,time_grain=grain,calendar_basis=basis,region_level=region,region_code=code,age_group="unknown",sex="unknown",population_group="unknown",definition_version=version,source_id=source_hash,source_locator=a["source_locator"]+"; input CSV record "+str(line),analysis_permission="NOT_AUTHORIZED",recorded_jst=datetime.now(timezone(timedelta(hours=9))).isoformat(),notes=a["notes"]+"; original recorded: "+a["original_recorded_jst"])
    if a["item_id"]=="H02-11" and a["category_code"] in {"total","male","female"}:
        a["sex"]=a["category_code"]
    if a["item_id"] in {"C01-1","C01-12","C01-16","P01-2","P01-20","P01-8","P01-12"}:
        attrs=json.loads(a["category_code"])
        keys={"C01-1":["学校段階","教科","指標","設置区分"],"C01-12":["学校段階","設置区分","指標"],"C01-16":["学校段階","教科","指標","SES階層"],"P01-2":["metric","flag"],"P01-20":["record_type","metric","series"],"P01-8":["metric","flag"],"P01-12":["metric","flag"],"NEW-SUPPLY-01":["metric","scope","approximate"]}[a["item_id"]]
        if any(k not in attrs for k in keys): raise ValueError("missing registered dimension")
        a["notes"] += "; original attributes: "+a["category_code"]
        a["category_code"]=json.dumps({k:attrs[k] for k in keys},ensure_ascii=False,sort_keys=True)
        a["definition_version"]="UNVERIFIED:v1.2:"+a["item_id"]
    if a["item_id"]=="P02-1":
        parts=a["category_code"].split(";")
        if len(parts)!=3 or parts[1]!="stayhome" or not parts[2].startswith("author_id="): raise ValueError("unmapped mobility attribute")
        a["notes"] += "; original attributes: "+a["category_code"]
        a["category_code"]="stayhome"
        a["definition_version"]="UNVERIFIED:figshare-v2-stayhome"
    if a["item_id"]=="NEW-SUPPLY-01":
        attrs=json.loads(a["category_code"])
        if not isinstance(attrs,dict): raise ValueError("invalid supply attributes")
        a["population_group"]=attrs.get("scope","unknown")
        a["notes"]+="; original period: "+raw["観測期間"]+"; original grain: "+original_grain+"; original region: "+raw["地域コード"]
        if original_grain=="時点累計": a["time_grain"]="snapshot"
        a["definition_version"]+=":"+original_grain
        a["series_id"]=""
    a["series_id"]=digest(json.dumps([a[k] for k in ("item_id","indicator","category_code","unit","definition_version","time_grain")],ensure_ascii=False))
    return {k:a.get(k,"") for k in COLS}
def main():
    src,dst=map(Path,sys.argv[1:3])
    q=dst.with_suffix(".quarantine.jsonl")
    if len({src.resolve(),dst.resolve(),q.resolve()})!=3 or dst.exists() or q.exists():
        raise ValueError("refuse overwrite")
    sha=hashlib.sha256(src.read_bytes()).hexdigest()
    seen=set(); n=bad=0
    with src.open(encoding="utf-8-sig",newline="") as f,dst.open("x",encoding="utf-8",newline="") as o,q.open("x",encoding="utf-8") as e:
        reader=csv.DictReader(f); writer=csv.DictWriter(o,fieldnames=COLS); writer.writeheader()
        for i,raw in enumerate(reader,1):
            try:
                if None in raw or any(v is None for v in raw.values()): raise ValueError("row width")
                a=normalize(raw,sha,i)
                key=tuple(a[k] for k in ("series_id","period_start","period_end","region_code","age_group","sex","population_group","category_code","definition_version"))
                if key in seen: raise ValueError("duplicate key")
                seen.add(key); writer.writerow(a); n+=1
            except (ValueError,InvalidOperation,TypeError,KeyError) as ex:
                e.write(json.dumps({"record":i,"reason":str(ex),"raw":raw},ensure_ascii=False)+"\n"); bad+=1
    print(json.dumps({"output_sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),"source_sha256":sha,"converted":n,"quarantined":bad,"total":n+bad,"permission":"NOT_AUTHORIZED"}))
if __name__=="__main__": main()
