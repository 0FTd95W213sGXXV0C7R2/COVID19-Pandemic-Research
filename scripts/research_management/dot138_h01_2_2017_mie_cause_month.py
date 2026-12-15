import csv,datetime,hashlib,io,json,pathlib,re,unicodedata
p=json.load(open("plan.json"))
norm=lambda s:re.sub(r"\s+","",unicodedata.normalize("NFKC",s))
codes=set(p["scope"]["codes"]); allkeys={(c,m,s) for c in codes for m in range(1,13) for s in ("男","女")}
cvals={}; qvals={}; shas=[]; bad=[]
for e in p["inputs"]:
 fname=e["path"].split("/")[-1]; raw=pathlib.Path(fname).read_bytes()
 assert len(raw)==e["size"] and hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==e["sha"]
 sha=hashlib.sha256(raw).hexdigest()
 shas.append({**e,"sha256":sha})
 if fname.endswith(".csv"):
  assert sha.startswith(fname.split("-")[-1].split(".")[0])
  for i,line in enumerate(raw.splitlines(),1):
   try:line.decode("cp932")
   except UnicodeDecodeError as ex:bad.append([i,ex.start])
  rr=list(csv.reader(io.StringIO(raw.decode("cp932",errors="replace"))))
  assert "平成29年" in rr[0][0] and "三重県" in rr[1][0] and "死亡月" in rr[1][0]
  revision_footnote = any("再集計後" in row[0] for row in rr[:6] if row)
  assert any("2013年版" in row[0] for row in rr[:6] if row)
  cols=[(j,i) for i,row in enumerate(rr[:12]) for j,v in enumerate(row) if i<6 and j==2 and norm(v)=="総数"]
  assert len(cols)==1,cols
  col,_=cols[0]; m=None; k=None; labels={}
  for i,row in enumerate(rr[5:],6):
   if not row:continue
   if len(row)==1:
    b=re.fullmatch(r"24三重県\*(0?[1-9]|1[012])月",norm(row[0]))
    m=int(b[1]) if b else None; k=None
   elif m is not None:
    if len(row)<col+1:continue
    a=re.match(r"^([0-9]{5})(.*)$",row[0])
    if norm(row[1])=="総数":
     k=a[1] if a else None
     if k in codes:
      label=norm(a[2]); assert k not in labels or labels[k]==label
      labels[k]=label
    elif k in codes and norm(row[1]) in ("男","女"):
     a=(k,m,norm(row[1])); assert a not in cvals
     cvals[a]={"raw":row[col],"record":i,"column":col+1}
  assert set(labels)==codes
 else:
  d=json.loads(raw)
  assert d["audit"]["year"]==2017 and d["audit"]["cause"] in codes
  for pg,x in enumerate(d["responses"],1):
   s=x["data"]["GET_STATS_DATA"]; tab=s["STATISTICAL_DATA"]; status=tab["RESULT_INF"]
   assert s["RESULT"]["STATUS"]==0 and s["PARAMETER"]["STATS_DATA_ID"]==tab["TABLE_INF"]["@id"]=="0003412077" and tab["TABLE_INF"]["UPDATED_DATE"]=="2026-11-30"
   assert status["FROM_NUMBER"]==1 and status["TO_NUMBER"]==status["TOTAL_NUMBER"]==len(tab["DATA_INF"]["VALUE"])
   for i,v in enumerate(tab["DATA_INF"]["VALUE"],1):
    if v["@area"]!="24000" or v["@cat04"]=="00100":continue
    assert [v[k] for k in ("@tab","@cat01","@cat03","@time","@unit")]==["10100","00100",d["audit"]["cause"],"2017000000","人"]
    m=(int(v["@cat04"])-100)//10
    assert int(v["@cat04"])==100+10*m and 1<=m<=12
    k=(v["@cat03"],m,{"00110":"男","00120":"女"}[v["@cat02"]]); assert k not in qvals
    qvals[k]={"raw":v["$"],"response":pg,"value_1_based_index":i,"file":fname}
assert set(cvals)==set(qvals)==allkeys,(len(cvals),len(qvals),sorted(allkeys-set(cvals))[:15])
rows=[]
for k in sorted(allkeys):
 a,b=cvals[k],qvals[k]
 assert re.fullmatch(r"[0-9]+|-|[.]|…|・|\*\*\*|",a["raw"]) and re.fullmatch(r"[0-9]+|-|[.]|…|・|\*\*\*|",b["raw"])
 rows.append({"cause":k[0],"month":k[1],"sex":k[2],"csv":a,"api":b,"exact":a["raw"]==b["raw"]})
out={"id":p["id"],"start_jst":p["jst"],"finished_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"plan_commit":"ba2b250dc93d6b9328dd970a3f0338be025e275d","input_commit":p["source_commit"],"scope":p["scope"],"sources":p["sources"],"raw_input_readback":shas,"n":120,"k":120,"rate":1,"sampling":"fixed high-risk full enumeration; not random","matching":sum(x["exact"] for x in rows),"different":sum(not x["exact"] for x in rows),"indeterminate":0,"matched_original_symbols":sum(x["exact"] and not x["csv"]["raw"].isdigit() for x in rows),"csv_revision_footnote_present":revision_footnote,"csv_title_encoding_defects":bad,"cause_labels":labels,"records":rows,"limitations":["Only the five parent cause codes, Mie, 2017 death month vs age total; no annual or geography data derived. Source-file checks do not validate upstream API HTTP bytes.","No causal analysis, research adoption or QA change."]}
pathlib.Path("result.json").write_text(json.dumps(out,ensure_ascii=False,separators=(",",":"))+"\n")
print({k:out[k] for k in ("matching","different","indeterminate","matched_original_symbols","csv_title_encoding_defects")})
print([x for x in rows if not x["exact"]][:20])
