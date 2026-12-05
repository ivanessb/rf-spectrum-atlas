"""Regenerate the site in an isolated copy and compare committed outputs."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,sys,shutil
from release import ROOT,pages

def outputs(root):
    paths=[*pages(root),*(root/'assets').iterdir(),root/'sw.js']
    return {p.relative_to(root).as_posix():p.read_bytes() for p in paths if p.is_file()}

with TemporaryDirectory() as tmp:
    dest=Path(tmp)/'site'
    shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('.git','__pycache__','.venv','node_modules','test-results','playwright-report'))
    for name in ('build','national','amateur_hub','services_hub','lora_hub','rf_tools_hub','sdr_hub','release','validate'):
        subprocess.run([sys.executable,str(dest/'tools'/f'{name}.py')],cwd=dest,check=True)
    expected,actual=outputs(ROOT),outputs(dest)
    diff=sorted(p for p in expected.keys()|actual.keys() if expected.get(p)!=actual.get(p))
    if diff:raise SystemExit('Rebuild differs:\n'+'\n'.join(diff))
    print(f'Reproducible build PASS: {len(expected)} generated artifacts match byte for byte.')
