from pathlib import Path
import csv,hashlib,re
r=Path(__file__).resolve().parent
for p in r.rglob('*.md'):
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
  if not link.startswith(('http:','https:','#')):assert (p.parent/link.split('#')[0]).exists(),(p,link)
files=[p for p in sorted(r.rglob('*')) if p.is_file() and p.name not in ['MANIFEST.csv','SHA256SUMS.txt'] and '__pycache__' not in p.parts]
for p in files:
 assert p.relative_to(r).as_posix().isascii(),p
 assert p.suffix.lower() not in ['.pt','.npz','.log','.pyc'],p
 assert p.stat().st_size<5*1024*1024,p
rows=[{'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
with (r/'MANIFEST.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(rows)
(r/'SHA256SUMS.txt').write_text(''.join(x['sha256']+'  '+x['path']+'\n' for x in rows),encoding='utf-8')
print('BUNDLE_VERIFIED',len(rows),'files',sum(x['bytes'] for x in rows),'bytes; 0 broken markdown links')
