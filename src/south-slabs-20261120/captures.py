import json,subprocess
from pathlib import Path
r=Path(__file__).resolve().parent;serial=json.load(open(r/'result-session.json'))['serial'];base=(r/'capture.py').read_text();out=r/'截图';out.mkdir(exist_ok=True)
for i,(name,view,focus,select)in enumerate([('01-更新楼板-透视','perspective','all',True),('02-更新楼板-顶视','top','all',True),('03-三层连续板与洞口','top','3F',False),('04-四层楼板与洞口','top','4F',False),('05-屋面楼板与原井洞','top','RF',False),('06-完整模型-透视','perspective','full',False)]):
 p=r/('capture-'+str(i)+'.py');p.write_text('VIEW='+repr(view)+';FOCUS='+repr(focus)+';SELECT='+repr(select)+'\n'+base);subprocess.run(['python3',str(r/'run.py'),str(p),'slabs-capture-final-'+str(i),str(serial)],check=True);j=json.load(open(str(p)+'.receipt.json'));assert j['status']=='completed';subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(out/(name+'.png'))],check=True)
