from pathlib import Path
import json,zipfile,shutil
out=Path(__file__).resolve().parent;st=json.loads((out/'build-state.json').read_text());qa=json.loads((out/'geometry-qa.json').read_text());saved=json.loads((out/'saved-model.json').read_text())
assert saved['generated']==2307 and len(st['paths'])==2 and qa['old_generated_remaining']==0 and saved['all_valid_solid']
notes='''南方某小学栏杆｜第一轮修改（第2次修改文件）

在上一交付版基础上仅修改栏杆专项；原307个对象保留，源几何按上一交付3dm在当前Rhino中重读逐个CRC对照一致。没有改动主体建筑。

1. 序列修正
每个2000mm Loft长段之间均设300mm Sweep2短段，周期为2000+300+2000+300=4600mm。
左右长段Loft形状及原内部Sweep2保留；新增右长段末端至下一左长段开头的Sweep2，使用两面实际短边作双轨、直线作上下截面。扩展标准4面Join成功，两个相邻周期Join检查通过。
每条路径所有沿高差布置的开放过程面已Join为一个连续Brep，保存在默认隐藏ref::栏杆第一轮-过程面。真实曲面拓扑检查通过，非仅遮住旧缝。

2. 两条路径
A原长高差路径：3D长48875.007164mm，水平路径长48807.141533mm，1627根细管，1条连续顶部扶手。
B新增转角路径：3D长20328.340035mm，水平路径长20323.524209mm，678根细管，1条连续顶部扶手。
B平面转角安排在300mm短连接段内；通过转角处新增中间短轨，将该300mm连接分为两半Sweep2，在原高差折点衔接，保持两侧长Loft形状。
原路径坐标和高差不改，竖向截面保持直立；B的300mm转角连接以两侧短边及转角中轨过渡，XY横向起伏随转向变化。转角处Contour截面法向随方向渐转，站距仍按原路径连续30mm推进，区别于固定世界轴投影间距。

3. 保留的参数与核验
细管R5（直径10），顶部扶手R10（直径20），全程Contour站距30mm，平封口。
细管底部Z逐根通过圆形封口中心核对原路径分段标高，误差小于0.001mm；R5管径实测误差小于0.001mm。
共2307个有效封闭体（2305细管+2连续扶手）。两端裁齐，极值残差小于模型0.001mm公差。
顶部各长短段先连为一条连续曲线再Pipe，消除内部短段遗漏；管件未做整体布尔融合。
旧版1663个成管对象及15个旧过程件已按已记录GUID替换，无旧run残留；正式保存2616个对象=307源对象+2307新实体+2条隐藏过程面。

4. 文件与使用
正式模型：20261106-栏杆建模-第2次修改.3dm，Rhino8。
AI建模::栏杆-第一轮修改下按A/B路径及R5/R10分层。源样本与原路径保留，截图临时隐藏的源对象已恢复。
Perspective/Top图选中新版全部2307个管件，分别执行Zoom Selected和ViewCaptureToClipboard；detail、corner为取消选中的局部补图。
本次通过Rhino原生Loft/Sweep2/Contour/Pipe对应RhinoCommon接口执行，未使用Grasshopper，故无GH定义。
'''
(out/'使用说明.txt').write_text(notes,encoding='utf-8');report=out/'核验报告.json';report.write_text(json.dumps({'standard':json.loads((out/'standard.json').read_text()),'geometry':qa,'saved':saved,'paths':[{k:v for k,v in p.items() if k!='ids'} for p in st['paths']]},ensure_ascii=False,indent=2))
files=[Path(saved['path'])]+[out/n for n in ['perspective.png','top.png','detail.png','corner.png','使用说明.txt','核验报告.json']]
archive=out/'南方某小学-栏杆第一轮修改-完整成果.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in files:z.write(f,f.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None and len(z.namelist())==7
for n in ['使用说明.txt','核验报告.json','corner.png']:shutil.copy2(out/n,Path(saved['desktop_path']).parent/('20261106-栏杆第一轮修改-'+n))
print(json.dumps({'archive':str(archive),'bytes':archive.stat().st_size,'files':7},ensure_ascii=False))
