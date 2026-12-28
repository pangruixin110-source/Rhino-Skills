from pathlib import Path
import json,hashlib,zipfile,shutil
w=Path(__file__).resolve().parent;J=json.loads((w/'build-report.json').read_text());Q=json.loads((w/'qa-report.json').read_text());assert Q['passed'];project=Path.home()/'Desktop/rhino建模文件/南方某小学';src=Path(J.get('final',J['full']));dest=project/src.name;h=hashlib.sha256(src.read_bytes()).hexdigest();assert not dest.exists()or hashlib.sha256(dest.read_bytes()).hexdigest()==h;shutil.copy2(src,dest)
(w/'宿舍修正说明.txt').write_text('''南方某小学｜宿舍图层、墙体与阳台推拉门修正
2026-11-23

基于20261123宿舍标准层及独立层高重建第2次修改完整模型。
1. 在AI建模下新建“宿舍”，按墙体、门、窗、楼梯、扶手、楼梯栏杆、扶手轨道、阳台栏杆、楼板、柱分别归档宿舍构件。共用3F连续楼板留在原图层，不切开，不复制。门窗洞口属于墙体实体，窗图层保留供后续构件使用，未增加玻璃封口。2F连接宿舍的2302/2305楼梯仅改图层，不改几何。
2. 四层宿舍墙体重新以每条直线边独立平面侧壁、真实洞口水平差分封面构成闭合外壳；合并共面，消除分阶段高度边界与折角跨面的渲染问题。不是仅隐藏等参线。门窗净口、墙厚和标高均不变。
3. 补回阳台推拉门：按原CAD九组双轨双扇矩形轮廓，每组两扇，保留原厚度、错位和搭接；3F至6F四标准层共36组72扇，门高2200mm。墙中门洞继续保留。

教学楼及本人建模不动；已有楼梯和扶手栏杆几何完全保持。宿舍标高仍8600/12200/15800/19400/RF23000。Rhino8文件格式保存（实际Rhino9.1执行）。本次未改Grasshopper定义，成品包含现有全部栏杆。

随附完整合并模型、Perspective与Top选中定位图、标准层和墙体检查截图及验收报告。''')
shots=sorted((w/'最终截图').glob('*.png'));assert len(shots)>=4;files=[dest,w/'宿舍修正说明.txt',w/'qa-report.json']+shots;archive=w/'20261123-南方某小学-宿舍墙体推拉门修正.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(archive)as z:assert z.testzip()is None
report={'path':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'model':str(dest),'model_sha256':h,'files':[p.name for p in files]};(w/'package.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
