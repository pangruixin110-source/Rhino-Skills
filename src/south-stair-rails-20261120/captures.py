import json,subprocess
from pathlib import Path
r=Path(__file__).resolve().parent;serial=json.load(open(r/'result-session.json'))['serial'];base=(r/'capture.py').read_text()
for i,(name,view,focus,select)in enumerate([('01-新增扶手栏杆-透视','perspective','all',True),('02-新增扶手栏杆-顶视','top','all',True),('03-标准楼梯扶手栏杆','perspective','sample',False),('04-局部降板楼梯栏杆','perspective','local2',False),('05-完整模型-透视','perspective','full',False)]):
 p=r/('capture-'+str(i)+'.py');p.write_text('VIEW='+repr(view)+';FOCUS='+repr(focus)+';SELECT='+repr(select)+'\n'+base);subprocess.run(['python3',str(r/'run.py'),str(p),'stairs-rails-capture-v4-'+str(i),str(serial)],check=True);j=json.load(open(str(p)+'.receipt.json'));assert j['status']=='completed';subprocess.run(['swift','/.codex/plugins/cache/created-by-me-remote/rhino-grasshopper-control/0.3.2/skills/rhino-operation/scripts/clipboard_png.swift',str(r/'最终截图2'/(name+'.png'))],check=True)
