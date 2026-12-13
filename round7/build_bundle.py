"""Build MANIFEST.csv + SHA256SUMS.txt for round7 and check internal links (idempotent)."""
import csv, hashlib, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANAGED = sorted(p for p in ROOT.rglob('*') if p.is_file()
                 and p.name not in ('MANIFEST.csv', 'SHA256SUMS.txt') and '__pycache__' not in p.parts)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


rows = []
for p in MANAGED:
    rows.append({'path': p.relative_to(ROOT).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)})
with (ROOT / 'MANIFEST.csv').open('w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['path', 'bytes', 'sha256'])
    w.writeheader(); w.writerows(rows)
(ROOT / 'SHA256SUMS.txt').write_text(
    ''.join(f"{r['sha256']}  {r['path']}\n" for r in rows), encoding='utf-8')

# internal link check: markdown links to relative files must exist
broken = []
for md in ROOT.glob('*.md'):
    text = md.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]*\]\(([^)#][^)]*)\)', text):
        target = m.group(1).split('#')[0].strip()
        if target.startswith(('http://', 'https://', 'mailto:')):
            continue
        if not (ROOT / target).exists():
            broken.append(f'{md.name} -> {target}')
print(f'files={len(rows)} total_bytes={sum(r["bytes"] for r in rows)} broken_links={len(broken)}')
for b in broken:
    print('  BROKEN', b)
sys.exit(1 if broken else 0)
