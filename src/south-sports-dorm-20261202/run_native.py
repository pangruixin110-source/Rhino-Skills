import json,pathlib,sys,importlib.util
script,req,*args=sys.argv[1:]
p=pathlib.Path.home()/'.codex/skills/rhino9-official-guide/scripts/control.py'
spec=importlib.util.spec_from_file_location('control',p); ctl=importlib.util.module_from_spec(spec);spec.loader.exec_module(ctl)
s=pathlib.Path(script)
r=ctl.invoke('rhinocode_remotepipe_69799',dict(action='python',document_serial=int(args[0]) if args else 268435457,code=s.read_text()),req,timeout=420,allow_python=True)
print(json.dumps(r,ensure_ascii=False,indent=2))
raise SystemExit(r['status']!='completed')
