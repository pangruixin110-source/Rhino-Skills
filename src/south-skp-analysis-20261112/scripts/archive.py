from pathlib import Path
import hashlib,json,shutil,subprocess
r=Path('.//artifacts/south-skp-analysis-20261112');project=Path('.//南方某小学');dest=project/'20261112-SKP立面关联分析';dest.mkdir(exist_ok=True)
sources=Path('/Desktop/inputs/20261112/163-20261110 小学修改-新修改-p');expected={'20261110 小学修改-新修改-p.skp':'b6981dcdf9380fbee35953b0201e494b31a00f1a74ca89e12fb96239451e418c','20261110 小学修改（立面）.skp':'51c7e0c14c1943e2ea05c0a409d33474d7b909b854ea63cf5f0aaa8eab576689'}
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,want in expected.items():assert hashfile(sources/name)==want
saved=json.load(open(r/'saved-model.json'));saved['sha256']=hashfile(Path(saved['path']));saved['source_sha256_unchanged']=expected;saved['rhino_process_closed']=subprocess.run(['ps','-p','52141'],capture_output=True).returncode!=0;assert saved['rhino_process_closed'];(r/'saved-model.json').write_text(json.dumps(saved,ensure_ascii=False,indent=2),encoding='utf-8')
for pattern in ['*.csv','*.png','分析报告.*','coordinate-check.json','section-cases.json','saved-model.json','analysis-summary.json']:
 for p in r.glob(pattern):
  if p.name in ['整体关联-配色.png','立面单独-配色.png']:continue
  target=dest/p.name
  if target.exists():assert hashfile(target)==hashfile(p)
  else:shutil.copy2(p,target)
check=project/'南方某小学-建模清单.md';old=check.read_text();addition='''

## 2026-11-12 SKP立面与主体关联分析（独立分支）

- 邮件UID163：20261110主体与立面两份SKP。原件完整保留，SHA256复核未变；未替换20261105建筑第四版及20261109栏杆分支。
- 官方SketchUp C API直接读取；内部英寸×25.4转mm。保留实例完整路径及祖先变换；主体site分支整体排除，尊重隐藏状态。以立面边界3000mm筛选附近主体直接几何。
- 217个≤0.01mm同位顶点支持共用坐标系，保留原坐标，未移动、缩放或配准修正。1640个立面直接几何实例、30021个附近主体实例，组件定义复用。
- 61627个真实表面采样，点到三角面最近距离分组1093/142/79/326（≤1、1–50、50–200、>200mm）。有限采样不能认定全网格净距或连接件缺失。ID1793稀疏端点900mm经补采样发现中部接触；ID756约760mm退距待节点意图核对。
- 桌面成果：20261112-SKP立面关联分析-第1次修改.3dm（Mesh实例分析模型，非重建Brep），另存重读31661实例+2846定义（File3dm.Objects含定义网格共34507条），单位mm。报告、CSV和4张图存20261112-SKP立面关联分析子目录；保存信息与SHA见saved-model.json。
- 原SKP不修改，不推定连接件，不自动发邮件。Rhino保存后正常退出，PID52141已结束。
'''
if '## 2026-11-12 SKP立面与主体关联分析' not in old:check.write_text(old+addition,encoding='utf-8')
print(json.dumps({'model':saved['path'],'report':str(dest/'分析报告.html'),'sha256':saved['sha256'],'closed':saved['rhino_process_closed']},ensure_ascii=True))
