import subprocess,sys,json
from pathlib import Path
out=Path(__file__).resolve().parent
for v in ['perspective','top','detail','corner']:
 p=out/('capture_'+v+'.py');subprocess.run([sys.executable,str(out/'run.py'),str(p),'railrev-capture-'+v+'-01'],check=True,capture_output=True)
 r=json.loads(Path(str(p)+'.receipt.json').read_text())
 if r['status']!='completed' or not r['data']['result']['capture']:raise RuntimeError(str(r))
 subprocess.run(['swift','/.codex/plugins/cache/created-by-me-remote/rhino-grasshopper-control/0.3.1/skills/rhino-operation/scripts/clipboard_png.swift',str(out/(v+'.png'))],check=True)
 print(v+' saved',flush=True)
