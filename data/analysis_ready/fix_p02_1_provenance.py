"""Apply audited P02-1 metadata correction; no statistical analysis."""
import csv, io, hashlib, json, subprocess
from pathlib import Path
from datetime import datetime, timezone, timedelta
p=Path(__file__).parent/"schema16/P02-1.csv"
raw=p.read_bytes()
blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
assert blob=="133911d536086aa8ab5266028674486846558df2", "Unexpected source revision"
rows=list(csv.reader(io.StringIO(raw.decode("utf-8"))))
header=rows[0]
assert len(header)==16 and len(rows)==8226
assert len({(r[3],r[6]) for r in rows[1:]})==8225
stamp=datetime.now(timezone(timedelta(hours=9))).isoformat()
before=[r.copy() for r in rows]
for r in rows[1:]:
    assert len(r)==16 and r[0]=="P02-1" and r[13]=="HOLD"
    assert r[9]=="原著stayhome尺度" and r[10]=="不明" and ".v1;" in r[11]
    r[9]="2020年1月基準の外出減少率（%）"
    r[10]="2020年1月基準の外出指標、詳細算式未確認"
    r[11]=r[11].replace(".v1;",".v2;")
    r[14]="原著stayhome指標。正値は外出減少。一般人流・移動人数・遵守率と区別。Figshare v2。S-PASS限定、C部分取得。分析未承認。CC BY 4.0"
    r[15]=stamp
for a,b in zip(before,rows):
    assert all(a[i]==b[i] for i in range(16) if i not in (9,10,11,14,15))
buf=io.StringIO(newline="")
csv.writer(buf,quoting=csv.QUOTE_ALL,lineterminator="\n").writerows(rows)
out=buf.getvalue().encode("utf-8")
assert list(csv.reader(io.StringIO(out.decode())))==rows
tmp=p.with_suffix(".tmp")
tmp.write_bytes(out)
tmp.replace(p)
assert p.read_bytes()==out
audit={"recorded_jst":stamp,"rows":8225,"unique_keys":8225,"old_blob":blob,"new_sha256":hashlib.sha256(out).hexdigest(),"local_readback":True,"formal_qa_unchanged":True,"remote_readback":"pending"}
(p.parent.parent/"P02_1_PROVENANCE_EXECUTION_AUDIT.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(audit,ensure_ascii=False))
