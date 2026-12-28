from pathlib import Path
import subprocess,json
w=Path(__file__).resolve().parent;out=w/'最终截图';out.mkdir(exist_ok=True);base=(w/'capture.py').read_text()
for i,(view,focus,select,name)in enumerate([('perspective','all',True,'01-Perspective-宿舍选中'),('top','all',True,'02-Top-宿舍选中'),('perspective','3F',False,'03-宿舍标准层-推拉门'),('perspective','wall',False,'04-整体墙体-无分段接缝'),('top','3F',False,'05-宿舍标准层Top'),('perspective','full',False,'06-完整南方某小学')]):
 p=w/('capture-'+str(i)+'.py');p.write_text('VIEW='+repr(view)+';FOCUS='+repr(focus)+';SELECT='+repr(select)+'\n'+base);r=subprocess.run(['python3',str(w/'run.py'),str(p),'dorm-fix-capture-'+str(i)],capture_output=True,text=True);print(r.stdout,flush=True);assert r.returncode==0 and json.loads(Path(str(p)+'.receipt.json').read_text())['status']=='completed';subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(out/(name+'.png'))],check=True)
