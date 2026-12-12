"""Build round5 manifest/checksums and verify relative links (idempotent)."""
import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDE = {'MANIFEST.csv', 'SHA256SUMS.txt', 'build_bundle.py'}
files = sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name not in EXCLUDE)

rows = []
for p in files:
    rel = p.relative_to(ROOT).as_posix()
    data = p.read_bytes()
    rows.append((rel, len(data), hashlib.sha256(data).hexdigest()))
with (ROOT / 'MANIFEST.csv').open('w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['path', 'bytes', 'sha256'])
    w.writerows(rows)
(ROOT / 'SHA256SUMS.txt').write_text(''.join(f'{h}  {p}\n' for p, _, h in rows), encoding='utf-8')

# Relative link check in markdown files (ignore http, anchors, code).
link = re.compile(r'\[[^\]]*\]\(([^)]+)\)')
broken = []
for md in ROOT.glob('*.md'):
    for target in link.findall(md.read_text(encoding='utf-8')):
        if target.startswith(('http://', 'https://', '#')):
            continue
        path = (md.parent / target.split('#')[0]).resolve()
        if not path.exists():
            broken.append((md.name, target))
print('files', len(rows), 'bytes', sum(r[1] for r in rows))
print('broken_links', broken)
assert not broken, broken
