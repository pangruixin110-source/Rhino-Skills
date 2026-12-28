import subprocess,json
from pathlib import Path
w=Path(__file__).resolve().parent;base=(w/'capture.py').read_text()
for j,(name,view,select,focus) in enumerate([('01-更新构件-透视','perspective',True,'all'),('02-更新构件-顶视','top',True,'all'),('03-最新模型-透视','perspective',False,'all'),('04-宿舍更新','perspective',False,'dorm')]):
 p=w/(f'capture-{j}.py');p.write_text(f'VIEW={view!r};SELECT={select!r};FOCUS={focus!r}\n'+base);subprocess.run(['python3',str(w/'run.py'),str(p),'south4-correct-capture-'+str(j),'268435458'],check=True)
 receipt=json.loads(Path(str(p)+'.receipt.json').read_text());assert receipt['status']=='completed' and receipt['data']['result']['capture']
 subprocess.run(['swift','/.codex/plugins/cache/created-by-me-remote/rhino-grasshopper-control/0.3.2/skills/rhino-operation/scripts/clipboard_png.swift',str(w/(name+'.png'))],check=True)
