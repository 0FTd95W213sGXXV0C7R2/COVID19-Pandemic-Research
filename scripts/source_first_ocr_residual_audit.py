import json,subprocess,tempfile
from pathlib import Path
from PIL import Image,ImageOps
import pymupdf
from source_first_pipeline import dump,now,sha
prior=Path('data/audits/R386_OCR_IMAGE_ONLY_TRIAL.json')
a=json.loads(prior.read_bytes());pdf=Path(a['source']);assert sha(pdf.read_bytes())==a['source_sha256']
wanted=[x for x in a['full_numeric_grid']['cells'] if x['result']!='MATCH']
with tempfile.TemporaryDirectory() as tmp:
 base=Path(tmp)
 subprocess.run(['pdftoppm','-f','3','-l','3','-r','600','-png','-singlefile',str(pdf),str(base/'poppler')],check=True)
 with pymupdf.open(pdf) as doc:doc[2].get_pixmap(dpi=600).save(base/'mupdf.png')
 out=[]
 for row in wanted:
  results=[]
  x0,y0,x1,y1=row['pixel_bounds']
  for renderer in ('poppler','mupdf'):
   image=Image.open(base/f'{renderer}.png').convert('L')
   w,h=image.size
   # Right-aligned number field, with small row insets to avoid rules.
   bounds=(round((x1-31)*w/1132),round((y0+.2)*h/1600),round(x1*w/1132),round((y1+.7)*h/1600))
   patch=image.crop(bounds)
   for psm in ('7','8'):
    tile=base/f'{renderer}-{psm}.png'
    ImageOps.expand(patch.convert('L'),border=12,fill=255).save(tile)
    s=subprocess.check_output(['tesseract',str(tile),'stdout','-l','eng','--psm',psm,'-c','tessedit_char_whitelist=0123456789'],stderr=subprocess.DEVNULL).decode().strip()
    results.append(dict(renderer=renderer,psm=psm,raw=s,pixel_bounds=bounds))
  matching={r['renderer'] for r in results if r['raw']==row['visual_reference']}
  out.append({**row,'retry':results,'verified_both_renderers':len(matching)==2})
 print([(x['visual_reference'],[r['raw'] for r in x['retry']]) for x in out])
 dump(Path('data/audits/R388_OCR_RESIDUAL_RECHECK.json'),dict(recorded_at_jst=now(),source=str(pdf),source_sha256=sha(pdf.read_bytes()),page=3,dpi=600,rows=out,analysis='NOT_RUN'))
