import collections,csv,hashlib,io,json,pathlib,re,unicodedata,datetime
p=json.load(open("plan.json"))
def norm(s):
 return re.sub(r"\s+","",unicodedata.normalize("NFKC",s)).replace("~","～")
def age(s):
 s=norm(s)
 if s=="不詳":return ("unknown",)
 nums=tuple(map(int,re.findall(r"[0-9]+",s)))
 return ("upper",)+nums if len(nums)==2 else (("100+",100) if nums==(100,) and ("以上" in s or "～" in s) else ("single",)+nums)
ages={age(x["@name"]):x["@code"] for x in p["axes"]["age"]}
sex={norm(x["@name"]):x["@code"] for x in p["axes"]["sex"]}
month={norm(x["@name"]).lstrip("0"):x["@code"] for x in p["axes"]["death_month"]}
a={}; q={}; byte_meta=[]; bad=[]
for e in p["inputs"]:
 name=e["path"].split("/")[-1]; b=pathlib.Path(name).read_bytes()
 assert len(b)==e["size"] and hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==e["sha"],name
 digest=hashlib.sha256(b).hexdigest()
 byte_meta.append(dict(path=e["path"],size=len(b),sha256=digest,git_blob=e["sha"]))
 if name.endswith(".csv"):
  assert name.startswith("H01-2-000031884352-") and digest.startswith(name.split("-")[-1].split(".")[0])
  for i,l in enumerate(b.splitlines(),1):
   try:l.decode("cp932")
   except UnicodeDecodeError as ex: bad.append([i,ex.start,l[ex.start:ex.end].hex()])
  assert all(i==2 for i,*_ in bad)
  rr=list(csv.reader(io.StringIO(b.decode("cp932",errors="replace"))))
  assert "平成30年" in rr[0][0] and "北海道" in rr[1][0] and "死亡月" in rr[1][0] and "第２表" in rr[1][0] and "死亡数" in rr[1][0]
  cols={j:ages[age(h)] for j,h in enumerate(rr[2]) if age(h) in ages}
  assert len(cols)==len(set(cols.values()))==22
  blocks=[]
  for i,row in enumerate(rr):
   if len(row)!=1 or not norm(row[0]).startswith("01北海道*"):continue
   mi=month[norm(row[0]).split("*")[1].lstrip("0")]; assert mi not in blocks; blocks.append(mi)
   group=rr[i+1:i+4]; assert [norm(r[1]) for r in group]==["総数","男","女"] and norm(group[0][0])=="総数" and not norm(group[1][0]) and not norm(group[2][0])
   for ds,r in enumerate(group,1):
    for j,ai in cols.items():
     k=(ai,sex[norm(r[1])],mi); assert k not in a
     a[k]=(r[j],i+ds+1,j+1)
  assert len(blocks)==13
 else:
  x=json.loads(b)["data"]["GET_STATS_DATA"]; d=x["STATISTICAL_DATA"]
  assert x["RESULT"]["STATUS"]==0 and x["PARAMETER"]["STATS_DATA_ID"]==d["TABLE_INF"]["@id"]=="0003412077" and d["TABLE_INF"]["UPDATED_DATE"]=="2026-11-30"
  assert any(v["@char"]=="-" and v["$"]=="計数のない場合" for v in d["DATA_INF"]["NOTE"])
  for r in d["DATA_INF"]["VALUE"]:
   assert [r[x] for x in ["@time","@area","@tab","@cat03","@unit"]]==["2018000000","01000","10100","00000","人"]
   k=tuple(r[x] for x in ["@cat01","@cat02","@cat04"]); assert k not in q
   q[k]=r["$"]
exp={(i,j,k) for i in ages.values() for j in sex.values() for k in month.values()}
assert len(exp)==858 and set(a)==set(q)==exp
rows=[]
for k in sorted(exp):
 cv,r,c=a[k]; av=q[k]
 assert re.fullmatch(r"[0-9]+|-|[.]|…|・|\*\*\*|",cv) and re.fullmatch(r"[0-9]+|-|[.]|…|・|\*\*\*|",av),(k,cv,av)
 rows.append([*k,r,c,cv,av])
diff=[x for x in rows if x[-2]!=x[-1]]
out={"id":p["id"],"preflight_jst":p["jst"],"finish_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"plan_commit":"2ffb18bdd138fe5e5cc6206319be16b9d73fd873","scope":p["study_scope"],"official_csv":p["official_csv"],"official_api":p["official_api"],"base_commit":p["source_commit"],"source_readback":byte_meta,"source_csv_heading_decode_defects":bad,"candidate_release":"2026-11-30","distribution_publication":"2019-11-28","unit":"人","n":len(rows),"k":len(rows),"sampling":"full census, not random","rate":1,"matching":len(rows)-len(diff),"different":len(diff),"indeterminate":0,"same_dash":sum(x[-2:]==["-","-"] for x in rows),"same_numeric":sum(x[-2]==x[-1] and x[-1].isdigit() for x in rows),"fields":["age_code","sex_code","death_month","csv_record_1_based","csv_column_1_based","official_csv_raw","api_raw"],"rows":rows,"differences":diff,"limits":["One prefecture and year, all causes. Not proof that each publication vintage or cause code is interchangeable.","No 0-as-dash, no age group overlap, and no research QA/adoption change. SHA of archived files, not e-Stat API upstream bytes."]}
pathlib.Path("result.json").write_text(json.dumps(out,ensure_ascii=False,separators=(",",":"))+"\n")
print({k:out[k] for k in ["n","k","matching","different","indeterminate","same_dash","same_numeric"]})
print(diff[:30])
