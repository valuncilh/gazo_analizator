#!/usr/bin/env python3
"""Structural checks. Does not replace KiCad/FreeCAD or normal control."""
from pathlib import Path
import argparse, hashlib, json, re, sys, zipfile
root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(); p.add_argument('--baseline', action='store_true'); args=p.parse_args()
errors=[]
def check(ok, msg):
    if not ok: errors.append(msg)
base=root/'cad/kicad'; stem='gazo_e3_implementation'
for ext in ('kicad_pro','kicad_pcb','kicad_sch'):
    check((base/f'{stem}.{ext}').is_file(),f'Missing {ext}')
pro=json.loads((base/f'{stem}.kicad_pro').read_text())
for k in ('schematic','pcbnew'):
    path=pro[k]['page_layout_descr_file']; check((base/path).is_file(),f'Missing {k} worksheet: {path}')
for name in ('sym-lib-table','fp-lib-table'):
    for uri in re.findall(r'\(uri "([^"]+)"\)',(base/name).read_text()):
        check(uri.startswith('${KIPRJMOD}/'),f'Nonportable {uri}')
        if uri.startswith('${KIPRJMOD}/'): check((base/uri[len('${KIPRJMOD}/'):]).exists(),f'Missing {uri}')
for md in root.glob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)',md.read_text()):
        if not link.startswith(('https://','http://','#')): check((md.parent/link).exists(),f'Broken link {link} in {md.name}')
for f in root.rglob('*'):
    if f.is_file() and f.suffix.lower() in ('.docx','.fcstd','.zip'):
        with zipfile.ZipFile(f) as z: check(z.testzip() is None,f'Corrupted: {f.relative_to(root)}')
if args.baseline:
    for line in (root/'SHA256SUMS').read_text().splitlines():
        digest,rel=line.split('  ',1); f=root/rel
        check(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==digest,f'SHA mismatch: {rel}')
if errors:
    print('\n'.join(errors)); sys.exit(1)
print('Structural checks passed; native CAD and fabrication checks remain necessary.')
