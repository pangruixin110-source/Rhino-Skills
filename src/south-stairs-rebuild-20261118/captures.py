import json,subprocess
from pathlib import Path
r=Path(__file__).resolve().parent;serial=json.load(open(r/'result-session.json'))['serial'];base=(r/'capture.py').read_text()
for i,(name,view,focus,select)in enumerate([('01-全楼重建楼梯-透视','perspective','all',True),('02-全楼重建楼梯-顶视','top','all',True),('03-完整模型-透视','perspective','full',False),('04-单梯跑侧面细节','perspective','sample',False)]):
 p=r/('capture-'+str(i)+'.py');p.write_text('VIEW='+repr(view)+';FOCUS='+repr(focus)+';SELECT='+repr(select)+'\n'+base);subprocess.run(['python3',str(r/'run.py'),str(p),'stairs-profile-capture-'+str(i),str(serial)],check=True);j=json.load(open(str(p)+'.receipt.json'));assert j['status']=='completed';subprocess.run(['swift','/.codex/plugins/cache/created-by-me-remote/rhino-grasshopper-control/0.3.2/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(name+'.png'))],check=True)
