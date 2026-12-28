"""Recompute the eight teaching-floor plans without editing Rhino or the archive."""
from pathlib import Path
import json, shutil, subprocess, sys, tempfile
root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    location = Path('src/south-latest-cad-20261209')
    here = work / location
    for item in [location, 'src/south-cad-20261208/wall-candidate',
                 'src/south-mcp-production-20261209', 'src/south-update-20261125',
                 'skills/rhino-planar-solids/scripts']:
        shutil.copytree(root / item, work / item)
    shutil.copy(root / 'final/vectors.json', here)
    for name in ['make_inputs.py', 'plan_raw.py', 'plan_solid.py']:
        subprocess.run([sys.executable, str(here / name)], cwd=here, check=True)
    for name in ['new-plan-summary.json', 'solid-plan-summary.json']:
        actual = json.loads((here / name).read_text())
        expected = json.loads((root / 'final' / name).read_text())
        if actual != expected:
            raise ValueError(f'{name} differs from archived results: {actual}')
    print('OK: 8 floors, both summaries match.')
    if len(sys.argv) > 1:
        output = Path(sys.argv[1])
        output.mkdir(parents=True, exist_ok=False)
        for name in ['new-plan.json', 'solid-plan.json', 'new-plan-summary.json',
                     'solid-plan-summary.json', 'head-audit.json', 'new-material-plans.png']:
            if (here / name).is_file():
                shutil.copy(here / name, output)
