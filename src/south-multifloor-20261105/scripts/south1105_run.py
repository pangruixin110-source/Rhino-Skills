from pathlib import Path
import subprocess,json,sys
s=Path('/tmp/south1105_build.py').read_text()
for n in ['GF','1F','2F','3F','4F','5F','6F','RF']:
 p=Path('/tmp/south1105_floor.py');p.write_text('FLOOR='+repr(n)+'\n'+s)
 r=subprocess.run(['python3','/tmp/south1105_call.py',str(p),'south1105-build-'+n],capture_output=True,text=True);print(r.stdout,flush=True)
 if r.returncode or '"status": "failed"' in r.stdout or '"status": "unknown"' in r.stdout:print(r.stderr);break
