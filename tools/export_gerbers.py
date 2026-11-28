#!/usr/bin/env python3
"""Export Gerber and Excellon using native KiCad 10; never modify the PCB."""
from pathlib import Path
import hashlib, shutil, subprocess, sys, tempfile, zipfile
ROOT = Path(__file__).resolve().parents[1]
PCB = ROOT / 'cad/kicad/gazo_e3_implementation.kicad_pcb'
TARGET = ROOT / 'manufacturing/gerber.zip'
LAYERS = 'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,Edge.Cuts'
cli = shutil.which('kicad-cli')
if not cli:
    sys.exit('Install KiCad 10 and add kicad-cli to PATH.')
version = subprocess.check_output([cli, 'version'], text=True).strip()
if not version.startswith('10.'):
    sys.exit(f'Expected KiCad 10, got {version}. Use the matching version.')
before = hashlib.sha256(PCB.read_bytes()).hexdigest()
print('KiCad:', version, '\nPCB SHA256:', before)
with tempfile.TemporaryDirectory(prefix='gazo-gerber-') as td:
    out = Path(td)
    subprocess.run([cli, 'pcb', 'export', 'gerbers', '--output', str(out)+'/', '--layers', LAYERS, '--precision', '6', str(PCB)], check=True)
    subprocess.run([cli, 'pcb', 'export', 'drill', '--output', str(out)+'/', '--format', 'excellon', '--drill-origin', 'absolute', '--excellon-units', 'mm', '--excellon-zeros-format', 'decimal', '--excellon-separate-th', str(PCB)], check=True)
    files = sorted(p for p in out.iterdir() if p.is_file())
    gerbers = [p for p in files if p.suffix.lower() in ('.gbr','.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gtp','.gbp','.gm1')]
    drills = [p for p in files if p.suffix.lower()=='.drl']
    if len(gerbers) < 9 or len(drills) < 2 or any(p.stat().st_size == 0 for p in gerbers+drills):
        sys.exit('Incomplete export. Existing archive left unchanged.')
    if hashlib.sha256(PCB.read_bytes()).hexdigest() != before:
        sys.exit('PCB unexpectedly changed. Existing archive left unchanged.')
    TARGET.parent.mkdir(parents=True,exist_ok=True)
    temp = TARGET.with_suffix('.tmp.zip')
    with zipfile.ZipFile(temp, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in files: z.write(p,p.name)
        z.writestr('source.txt',f'KiCad {version}\nPCB SHA256: {before}\nLayers: {LAYERS}\nDrill origin: absolute\n')
    with zipfile.ZipFile(temp) as z:
        if z.testzip(): sys.exit('Corrupted export archive.')
    temp.replace(TARGET)
print(TARGET)
print('Inspect copper, mask, outline and PTH/NPTH in GerbView before manufacturing.')
