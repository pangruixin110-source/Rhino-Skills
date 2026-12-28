from pathlib import Path
import subprocess,json
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');base=(r/'scripts/capture_clean.py').read_text();configs=[('07-立面完成-透视','perspective',False,'all',[-1,1,-.65]),('08-立面完成-顶视','top',False,'all',[-1,1,-.65]),('09-立面完成-反向透视','perspective',False,'all',[1,-1,-.65]),('10-宿舍立面','perspective',False,'dorm',[-1,1,-.5]),('05-立面选中-透视','perspective',True,'all',[-1,1,-.65]),('06-立面选中-顶视','top',True,'all',[-1,1,-.65])]
for i,(name,view,sel,focus,direction) in enumerate(configs[:4]):
 p=r/'scripts/current_capture.py';p.write_text('VIEW=%r;SELECT=%r;FOCUS=%r;DIRECTION=%r\n'%(view,sel,focus,direction)+base);subprocess.run(['python3',str(r/'call.py'),str(p),'edge-clean-capture-'+str(i)],check=True);subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(name+'.png'))],check=True)
