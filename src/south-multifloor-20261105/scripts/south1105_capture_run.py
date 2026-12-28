import pathlib,subprocess
r=pathlib.Path('.//artifacts/south-multifloor-20261105');s=pathlib.Path('/tmp/south1105_view.py').read_text();jobs=[(None,'perspective',True,'perspective-selected'),(None,'perspective',False,'perspective'),(None,'top',True,'top-selected')]+[(n,'perspective',False,'floor-'+n)for n in ['B1','GF','1F','2F','3F','4F','5F','6F','RF']]
for floor,view,selected,name in jobs:
 p=pathlib.Path('/tmp/south1105_view_run.py');p.write_text('FLOOR='+repr(floor)+'\nVIEW='+repr(view)+'\nSELECT='+repr(selected)+'\n'+s)
 a=subprocess.run(['python3','/tmp/south1105_call.py',str(p),'south1105-view-'+name],capture_output=True,text=True);print(name,a.stdout,flush=True)
 if '"status": "completed"' not in a.stdout:break
 b=subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(name+'.png'))],capture_output=True,text=True);print(b.stdout,flush=True)
