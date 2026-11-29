import subprocess,csv,io,gzip,re
def git(*args):return subprocess.check_output(['git',*args])
objects={}
for line in git('rev-list','--objects','--all').decode().splitlines():
 h,_,p=line.partition(' ')
 if re.search(r'\.csv(?:\.gz)?$',p,re.I):objects[h]=p
matches=[]
for h,p in objects.items():
 b=git('cat-file','blob',h)
 try:
  if p.endswith('.gz'):b=gzip.decompress(b)
  try:t=b.decode('utf-8-sig')
  except UnicodeError:t=b.decode('cp932')
  rows=list(csv.reader(io.StringIO(t)))
 except (UnicodeError,ValueError,OSError,csv.Error):continue
 if rows and (len(rows)-1 in (324,934,935) or any(re.search(r'toyo|effective.repro|実効再生産',c,re.I) for c in rows[0])):
  matches.append((h,p,len(rows)-1,rows[0][:14]))
print(len(objects));print(*matches,sep='\n')
