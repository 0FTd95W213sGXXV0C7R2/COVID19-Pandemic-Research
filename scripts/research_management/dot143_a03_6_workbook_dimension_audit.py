"""Read-only dimension audit on fixed, locally saved public XLSX files."""
import hashlib
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as E
import sys
from zipfile import ZipFile
import openpyxl

root = Path(sys.argv[1])
def cells(sheet):
    return {c.coordinate for row in sheet.iter_rows() for c in row
            if c.value is not None and c.value != ""}

def check(path, expected_blob, expected_size):
    b=path.read_bytes()
    git=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
    assert git == expected_blob and len(b)==expected_size
    ash=hashlib.sha256(b).hexdigest()
    with ZipFile(path) as z:
        workbook=E.fromstring(z.read("xl/workbook.xml"))
        rels=E.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rel={v.attrib["Id"]:v.attrib["Target"] for v in rels}
        names=list(workbook.find("{*}sheets"))
        out=[]
        w=openpyxl.load_workbook(path,read_only=True,data_only=True,keep_links=False)
        for sn in names:
            rp=next(v for k,v in sn.attrib.items() if k.endswith("}id"))
            target=rel[rp]
            member=target.lstrip("/") if target.startswith("/") else str(PurePosixPath("xl")/target)
            xml=E.fromstring(z.read(member))
            dim=xml.find("{*}dimension")
            raw={}
            for row in xml.findall("{*}sheetData/{*}row"):
                for c in row.findall("{*}c"):
                    v=c.find("{*}v")
                    inline=c.find("{*}is")
                    nonempty=(v is not None and v.text is not None) or (inline is not None and any(t.text for t in inline.findall(".//{*}t")))
                    if nonempty:
                        assert c.attrib["r"] not in raw
                        raw[c.attrib["r"]]=c
            raw=set(raw)
            s=w[sn.attrib["name"]]
            default=cells(s)
            s.reset_dimensions()
            fixed=cells(s)
            loss=raw-default
            out.append({"sheet":s.title,"dimension":dim.attrib.get("ref") if dim is not None else None,"xml_cells":len(raw),
                "default_cells":len(default),"reset_cells":len(fixed),"lost_by_default":len(loss),"reset_missing":sorted(raw-fixed),"reset_extra":sorted(fixed-raw),"first_lost_coords":sorted(loss)[:8]})
        w.close()
    return {"sha256":ash,"git_blob":git,"bytes":len(b),"sheets":out}

records=[]
for line in (root/"plan_input.tsv").read_text().splitlines():
    path,sha,size=line.split("\t")
    src=root/Path(path).name
    try:
        info=check(src,sha,int(size))
        records.append({"path":path,**info})
    except Exception as e:
        records.append({"path":path,"error":type(e).__name__,"detail":str(e)})
print(json.dumps({"openpyxl":openpyxl.__version__,"records":records},ensure_ascii=False))
