import json,subprocess
from pathlib import Path
r=Path(__file__).resolve().parent;serial=json.load(open(r/'result-session.json'))['serial'];base=(r/'capture.py').read_text();out=r/'最终截图';out.mkdir(exist_ok=True)
for i,(name,view,focus,select)in enumerate([('01-宿舍更新构件-透视','perspective','all',True),('02-宿舍更新构件-顶视','top','all',True),('03-宿舍标准层-顶视','top','3F',False),('04-宿舍标准层-透视','perspective','3F',False),('05-西侧四跑楼梯','perspective','stairs-W',False),('06-东侧双跑楼梯','perspective','stairs-E',False),('07-完整南方某小学模型','perspective','full',False)]):
 p=r/('capture-'+str(i)+'.py');p.write_text('VIEW='+repr(view)+';FOCUS='+repr(focus)+';SELECT='+repr(select)+'\n'+base);subprocess.run(['python3',str(r/'run.py'),str(p),'dorm-capture-clean-'+str(i),str(serial)],check=True);j=json.load(open(str(p)+'.receipt.json'));assert j['status']=='completed';subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(out/(name+'.png'))],check=True)
