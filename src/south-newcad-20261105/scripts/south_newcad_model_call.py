import sys,json,importlib.util,pathlib
p='/.codex/plugins/cache/created-by-me-remote/rhino-grasshopper-control/0.2.3/skills/rhino-grasshopper-control/scripts/control.py';s=importlib.util.spec_from_file_location('ctrl',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
code=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8');r=m.invoke('rhinocode_remotepipe_28556',{'action':'python','document_serial':268435458,'code':'exec('+ascii(code)+')'},sys.argv[2],timeout=55,allow_python=True)
pathlib.Path('/tmp/south-newcad-model-last.json').write_text(json.dumps(r,ensure_ascii=True),encoding='utf-8');print(json.dumps(r,ensure_ascii=True)[:16000])
