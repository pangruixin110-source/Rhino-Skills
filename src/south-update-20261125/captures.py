from pathlib import Path
import subprocess,json
W=Path(__file__).resolve().parent;names=['01-新增构件-Perspective-选中.png','02-新增构件-Top-选中.png','03-大台阶-Perspective.png','04-大台阶-Top.png','05-三层墙门窗-Perspective.png','06-完整模型-Perspective.png','07-大台阶接入位置-Perspective.png']
for i,name in list(enumerate(names)):
 p=W/('capture-'+str(i)+'.py');subprocess.run(['python3',str(W/'run.py'),str(p),'capture-explicit-cap-final-v3-'+str(i),'268435462'],check=True,stdout=subprocess.DEVNULL);r=json.load(open(str(p)+'.receipt.json'));assert r['status']=='completed',r
 subprocess.run(['swift','/.codex/skills/rhino-operation/scripts/clipboard_png.swift',str(W/'最终截图'/name)],check=True,stdout=subprocess.DEVNULL);print(name,flush=True)
