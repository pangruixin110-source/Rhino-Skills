import pathlib,subprocess
r=pathlib.Path('.//artifacts/south-newcad-20261105');s=pathlib.Path('/tmp/south_newcad_view.py').read_text()
jobs=[(None,'perspective',True,False,'perspective-selected'),(None,'perspective',False,False,'perspective'),(None,'top',True,False,'top-selected'),('1F','top',False,False,'1F-top'),('2F','top',False,False,'2F-top'),('3F','perspective',False,False,'3F-perspective'),('4F','perspective',False,False,'4F-perspective'),('5F','top',False,False,'5F-top'),('6F','perspective',False,False,'6F-perspective'),(None,'perspective',False,True,'dorm-focus')]
for floor,view,selected,focus,name in jobs:
 p=pathlib.Path('/tmp/south_newcad_view_run.py');p.write_text('FLOOR='+repr(floor)+'\nVIEW='+repr(view)+'\nSELECT='+repr(selected)+'\nFOCUS='+repr(focus)+'\n'+s)
 a=subprocess.run(['python3','/tmp/south_newcad_model_call.py',str(p),'newcad1105-view-'+name],capture_output=True,text=True);print(name,a.stdout,flush=True)
 if '"status": "completed"' not in a.stdout:break
 b=subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(name+'.png'))],capture_output=True,text=True);print(b.stdout,flush=True)
 if b.returncode:raise Exception(b.stderr)
