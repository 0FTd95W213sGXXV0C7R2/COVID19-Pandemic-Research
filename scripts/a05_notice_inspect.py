import pathlib,zipfile,xml.etree.ElementTree as ET,json,hashlib,re
from datetime import datetime,timezone,timedelta
p=pathlib.Path('data/raw/a05/workforce/revision/000040510343.xlsx')
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
out=[]
with zipfile.ZipFile(p) as z:
    strings=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        strings=[''.join(s.itertext()) for s in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)]
    sheets=ET.fromstring(z.read('xl/workbook.xml')).findall('m:sheets/m:sheet',ns)
    rel=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    targets={x.attrib['Id']:x.attrib['Target'] for x in rel}
    for s in sheets:
        t=targets[s.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
        path=t.lstrip('/') if t.startswith('/') else 'xl/'+t
        root=ET.fromstring(z.read(path)); hits=[]; count=0
        for row in root.findall('.//m:row',ns):
            vals=[]
            for c in row.findall('m:c',ns):
                v=c.findtext('m:v',default='',namespaces=ns)
                if c.get('t')=='s' and v: v=strings[int(v)]
                elif c.get('t')=='inlineStr': v=''.join(c.find('m:is',ns).itertext())
                if v: vals.append([c.get('r'),v])
            if vals: count+=1
            if any(re.search('保健師|助産師|看護師|人口.*万対|訂正|正誤',v) for _,v in vals): hits.append(vals)
        out.append({'sheet':s.get('name'),'nonempty_rows':count,'matching_rows':hits})
result={'recorded_jst':datetime.now(timezone(timedelta(hours=9))).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sheets':out,'acceptance':'hold'}
pathlib.Path('data/metadata/a05/nursing_revision_workbook_inspection.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print([(s['sheet'],s['nonempty_rows'],len(s['matching_rows'])) for s in out])
