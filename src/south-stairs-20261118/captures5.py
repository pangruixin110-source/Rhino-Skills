import json,subprocess
from pathlib import Path
r=Path(__file__).resolve().parent;s=(r/'capture5.py').read_text()
for i,(view,selected,name) in enumerate([('perspective',False,'5F楼梯-透视'),('top',True,'5F楼梯-顶视')]):
 p=r/('capture5-'+str(i)+'.py');p.write_text('VIEW='+repr(view)+';SELECT='+repr(selected)+'\n'+s);subprocess.run(['python3',str(r/'run.py'),str(p),'stairs-5f-capture-'+str(i),'268435462'],check=True);j=json.loads(Path(str(p)+'.receipt.json').read_text());assert j['status']=='completed';subprocess.run(['swift','/.codex/plugins/cache/created-by-me-remote/rhino-grasshopper-control/0.3.2/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(name+'.png'))],check=True)
