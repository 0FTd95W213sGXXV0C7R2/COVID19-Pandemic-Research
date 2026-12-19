import sys,csv,subprocess,re,hashlib,math
from pathlib import Path
rows=list(csv.DictReader(Path(sys.argv[1]).open(encoding="utf-8")))
directory=Path(sys.argv[2])
meta={
"000931584":(25,"2022-03-01","2022-03-31","","21acbc53b5b48671b3b9a9dfdea2005654ba7d2227ad4cc0ff20ded1d20f27a0"),
"000940739":(30,"2022-04-01","2022-04-30","2022-05-08","db02dcee8016e97e021d04bf29f4c8792d666bc6c77c2a1d9d3067077967f366"),
"000964398":(22,"2022-06-01","2022-06-30","2022-07-03","355e8d43e8a2d8dd527be66a61dcf562faf586b2db1dc0c9b656235a8ef8969b"),
"000990105":(17,"2022-06-25","2022-08-21","2022-08-21","c3c802489a9fa5294cf751f1bcb4f83cb2de28b862c6493ccd383921926f0098")}
labels=dict(zip(["未就学児","就学児","10代","20・30代","40・50代","60代以上","調査中","総計"],["preschool","schoolchild","10s","20-39","40-59","60+","under_investigation","all"]))
ref={}
diff=[]
rate_count=rate_blank=match_count=0
for doc,(page,start,end,asof,sha) in meta.items():
    path=directory/(doc+".pdf")
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    pdf=subprocess.check_output(["pdftotext","-layout","-f",str(page),"-l",str(page),str(path),"-"],text=True)
    dose=["dose3","vaccinated_at_most2","unvaccinated_or_unknown"]
    late=doc=="000990105"
    if late:
        dose=["dose4","dose3","vaccinated_at_most2","unvaccinated","unknown"]
    remaining=[l.strip() for l in pdf.splitlines()]
    for label,age in labels.items():
        source=[i for i,l in enumerate(remaining) if l.startswith(label) and (len(l)>len(label)) and (l[len(label)].isspace() or l[len(label)].isdigit())]
        if late and age=="20-39":
            i=next(i for i,l in enumerate(remaining) if l=="20・30代")
            source.append(i-1)
        assert len(source)==(2 if late else 1),(doc,label,source)
        def ints(i,haslabel):
            return [int(w.replace(",","")) for w in remaining[i][len(label) if haslabel else 0:].split() if re.fullmatch(r"[\d,]+",w)]
        values=ints(source[0],True)
        if late:
            tail=ints(source[1],age!="20-39")
            assert len(tail)==6 or (age=="under_investigation" and tail[6:]==[0])
            values+=tail[:6]  # exclude the adjacent chart zero-axis label
        assert len(values)==1+len(dose)*3,(doc,age,values)
        assert sum(values[1::3])==values[0],(doc,age)
        for j,name in enumerate(dose):
            ref[doc,age,name]=[values[0]]+values[1+j*3:4+j*3]
    subtotals=[sum(ref[doc,"all",d][k] for d in dose) for k in (1,2,3)]
    assert all(sum(ref[doc,age,d][k] for age in labels.values() if age!="all")==ref[doc,"all",d][k] for d in dose for k in range(4))
    print(doc,subtotals)
assert len(rows)==len(ref)==112
seen=set()
for row in rows:
    doc=re.search(r"/(\d+)\.pdf",row["source_url"])[1]
    key=(doc,row["age_group"],row["vaccination_status"]); assert key not in seen; seen.add(key)
    page,start,end,asof,_=meta[doc]
    expected=ref[key]
    values=[int(row[k]) for k in ("all_age_group_cases","cases","severe","deaths")]
    if values!=expected: diff.append([key,expected,values])
    else: match_count+=1
    assert (row["start_date"],row["end_date"],row["outcome_as_of"],row["region"],row["analysis_status"])==(start,end,asof,"Osaka","NOT_AUTHORIZED")
    for col,val in zip(("derived_severe_percent","derived_death_percent"),expected[2:]):
        if expected[1]:
            rate_count+=1
            assert math.isclose(float(row[col]),100*val/expected[1],abs_tol=1e-12),(key,col)
        else:
            rate_blank+=1; assert row[col]=="",(key,col)
assert seen==ref.keys()
print("matches",match_count,"diff",diff,"rates",rate_count,"blank",rate_blank)
print("CSV SHA256",hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
assert not diff
