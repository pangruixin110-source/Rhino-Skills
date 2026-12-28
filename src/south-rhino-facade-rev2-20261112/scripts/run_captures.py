from pathlib import Path
import subprocess,json
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');base=(r/'scripts/capture_final.py').read_text();configs=[('01-立面完成-透视','perspective',False,'all',[-1,1,-.65]),('02-立面完成-顶视','top',False,'all',[-1,1,-.65]),('03-立面完成-反向透视','perspective',False,'all',[1,-1,-.65]),('04-宿舍立面','perspective',False,'dorm',[-1,1,-.5]),('05-立面选中-透视','perspective',True,'all',[-1,1,-.65]),('06-立面选中-顶视','top',True,'all',[-1,1,-.65])]
for i,(name,view,sel,focus,direction) in enumerate(configs):
 p=r/'scripts/current_capture.py';p.write_text('VIEW=%r;SELECT=%r;FOCUS=%r;DIRECTION=%r\n'%(view,sel,focus,direction)+base);subprocess.run(['python3',str(r/'call.py'),str(p),'edge-review-capture-'+str(i)],check=True);subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(name+'.png'))],check=True)
