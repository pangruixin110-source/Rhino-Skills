import pathlib,subprocess
r=pathlib.Path('.//artifacts/south-skp-analysis-20261112');base=(r/'scripts/capture.py').read_text();base=base.replace("Rhino.Display.DisplayModeDescription.FindByName('Shaded')","Rhino.Display.DisplayModeDescription.GetDisplayMode(System.Guid(json.load(open(r+'display-mode.json'))['modeid']))")
for mode,view,label in [('both','perspective','01-整体对应-透视'),('both','top','02-整体对应-顶视'),('facade','perspective','03-立面单独')]:
 code="MODE=%r;VIEW=%r;SELECT=False\n"%(mode,view)+base
 p=r/'scripts/current_capture.py';p.write_text(code);subprocess.run(['python3',str(r/'call.py'),str(p),'capture-final-'+mode+'-'+view],check=True);subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(r/(label+'.png'))],check=True)
