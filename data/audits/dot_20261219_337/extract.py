# First fetch the archive's final 65536 bytes with curl -r -65536 into range.bin.
import struct,pathlib,subprocess,re,zipfile
u='https://www.gstatic.com/covid19/mobility/Region_Mobility_Report_CSVs.zip'
N=98167694
def fetch(a,b):
 n=b-a+1
 subprocess.run(['curl','-fsS','--max-time','20','--max-filesize',str(n),'-r',f'{a}-{b}','-D','tmp.h',u,'-o','tmp.bin'],check=True)
 x=pathlib.Path('tmp.bin').read_bytes()
 assert len(x)==n and re.search(rf'content-range: bytes {a}-{b}/{N}\b',pathlib.Path('tmp.h').read_text(),re.I)
 return x
tail=pathlib.Path('range.bin').read_bytes()
off=tail.rindex(b'PK\x05\x06')
sig,d1,d2,n1,n2,size,cd,comment=struct.unpack_from('<4s4H2IH',tail,off)
assert d1==d2==0 and n1==n2 and cd+size==N-len(tail)+off
with open('sparse.zip','wb+') as f:
 f.truncate(N); f.seek(N-len(tail)); f.write(tail)
 if cd<N-len(tail):
  f.seek(cd);f.write(fetch(cd,N-len(tail)-1))
with zipfile.ZipFile('sparse.zip') as z:
 matches=[i for i in z.infolist() if re.search(r'20(20|21|22)_JP_Region_Mobility_Report\.csv$',i.filename)]
 assert len(matches)==3
 offsets=sorted(i.header_offset for i in z.infolist())+[cd]
with open('sparse.zip','r+b') as f:
 for i in matches:
  a=i.header_offset;b=offsets[offsets.index(a)+1]-1
  print(i.filename,a,b,i.file_size,i.CRC,flush=True)
  f.seek(a);f.write(fetch(a,b))
with zipfile.ZipFile('sparse.zip') as z:
 for i in matches:
  out=z.read(i);pathlib.Path('official_'+pathlib.Path(i.filename).name[:4]+'.csv').write_bytes(out)
