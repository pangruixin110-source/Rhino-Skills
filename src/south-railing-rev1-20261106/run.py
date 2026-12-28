import sys,json,importlib.util,pathlib
p='/.codex/plugins/cache/created-by-me-remote/rhino-grasshopper-control/0.3.1/skills/rhino-grasshopper-control/scripts/control.py'
s=importlib.util.spec_from_file_location('ctl',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
a={'action':'python','document_serial':268435457,'code':pathlib.Path(sys.argv[1]).read_text()}
r=m.invoke('rhinocode_remotepipe_22296',a,sys.argv[2],timeout=600,allow_python=True);pathlib.Path(sys.argv[1]+'.receipt.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='new_rhino_ids'},ensure_ascii=False,indent=2))
