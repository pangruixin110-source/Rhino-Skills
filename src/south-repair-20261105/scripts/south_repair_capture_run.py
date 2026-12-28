import pathlib,subprocess
r=pathlib.Path('.//artifacts/south-repair-20261105');s=pathlib.Path('/tmp/south_repair_view.py').read_text()
jobs=[(None,'perspective',True,'perspective-selected'),(None,'perspective',False,'perspective'),(None,'top',True,'top-selected'),('2F','top',False,'2F-top'),('2F','perspective',False,'2F-perspective'),('5F','top',False,'5F-top'),('5F','perspective',False,'5F-perspective')]
for floor,view,selected,name in jobs:
 p=pathlib.Path('/tmp/south_repair_view_run.py');p.write_text('FLOOR='+repr(floor)+'\nVIEW='+repr(view)+'\nSELECT='+repr(selected)+'\n'+s)
 a=subprocess.run(['python3','/tmp/south_repair_call.py',str(p),'repair1105-view-'+name],capture_output=True,text=True);print(name,a.stdout,flush=True)
 if '"status": "completed"' not in a.stdout:break
 b=subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(name+'.png'))],capture_output=True,text=True);print(b.stdout,flush=True)
 if b.returncode:raise Exception(b.stderr)
