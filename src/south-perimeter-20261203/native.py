import json,importlib.util,sys
from pathlib import Path
ctl_path=Path.home()/'.codex/skills/rhino9-official-guide/scripts/control.py'
spec=importlib.util.spec_from_file_location('rhino_control',ctl_path)
ctl=importlib.util.module_from_spec(spec);spec.loader.exec_module(ctl)
instance=ctl.discover()[0]['pipeId']
payload={'action':'documents'} if len(sys.argv)==1 else {'action':'python','code':Path(sys.argv[1]).read_text(),'document_serial':int(sys.argv[2])}
x=ctl.invoke(instance,payload,sys.argv[3] if len(sys.argv)>3 else None,timeout=240,allow_python=True)
print(json.dumps(x,ensure_ascii=False,indent=2))
raise SystemExit(x['status']!='completed')
