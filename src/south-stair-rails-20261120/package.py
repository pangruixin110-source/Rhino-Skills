from pathlib import Path
import json,hashlib,shutil,zipfile,csv
w=Path(__file__).resolve().parent;j=json.loads((w/'build-report.json').read_text());q=json.loads((w/'qa-report.json').read_text());assert q['passed'];project=Path.home()/'Desktop/rhino建模文件/南方某小学';models=[]
for key in ['full','standalone','gh']:
 src=Path(j[key]);h=hashlib.sha256(src.read_bytes()).hexdigest();dest=project/src.name;assert not dest.exists()or hashlib.sha256(dest.read_bytes()).hexdigest()==h;shutil.copy2(src,dest);assert hashlib.sha256(dest.read_bytes()).hexdigest()==h;models.append({'path':str(dest),'sha256':h,'bytes':dest.stat().st_size,'role':key})
(w/'成果说明.txt').write_text('''南方某小学｜全楼楼梯扶手与栏杆\n2026-11-20\n\n基准：20261119-地上层高23500及楼梯修正-第1次修改.3dm，SHA256 4b155af2f5b328376ecaee9005908a2b856fcc0c23d10f40f232e055a2240835。参考UID168邮件Rhino示例和GH。只添加新件，原2715对象几何与属性及原21图层保持不变；本人建模274对象完整保留，楼面及楼梯不变。\n\n全楼57组楼梯覆盖，120条扶手轨道，120个有效封闭Sweep1+Cap扶手实体；80×40圆角顶扶手截面直接采用原文件。N01参考组直接沿用用户轨道，其余按实际梯跑两侧与平台边界布置。一般梯跑沿踏步鼻线900高，外围平台1100，内侧换向参考示例衔接；各特殊平面按实际边界分段，入口不封堵。\n\n栏杆由原GH的Group输出实际Bake，120组封闭网格共9279根竖杆。尺寸参数：栏杆间距110、栏杆长度1100、半径5、截面20边、封口True，均保持用户原设置。110为程序的名义间距参数，原程序按轨道三维长度决定分点数，再在平面投影上等分，斜段水平实际间距可能更小，未擅改算法。每根上端在对应轨道上、竖直长度1100已逐根检查；普通梯跑两侧208个位置抽查通过，中心线距梯侧最大约40.32mm。\n\n图层：AI建模::扶手、AI建模::扶手栏杆。原轨道辅助曲线放在扶手层内并逐对象隐藏；完整模型原有隐藏/锁定状态保持。独立栏杆模型含同一批新件，单独查看请打开独立模型；完整建筑模型已包含新栏杆，勿把独立栏杆再次导入完整模型造成重复。\n\nGH说明：本机缺失Chromodoris Mesh Pipe，已从原作者公开源码恢复同GUID组件，仅去除图标资源引用，计算代码保持，示例两组输出的顶点/面数和范围与邮件成品一致。原GH的17个组件与连接保留，输入轨道按分支内置；地下输入分支的XY投影基准下移到轨道以下，以适配原程序的向上投影，尺寸参数不变。保存后重开求解通过。继续编辑GH需要Chromodoris Mesh Pipe；烘焙后的3dm不依赖插件。作者源码及GPL许可随包供追溯，未将临时恢复件安装为全局插件。\n原作者来源：https://github.com/camnewnham/ChromodorisGH\n\n交付：完整建筑3dm、独立栏杆3dm、已拾取轨道的GH、5张截图、楼梯覆盖表及说明。3dm以Rhino8格式保存，可在8/9读取；本次实际建模与GH求解在Rhino9.1完成。原待复核的西侧10级宽台阶480mm步高继续保留，本次未调整任何楼梯。\n''')
plan=json.loads((w/'rail-plan.json').read_text());b=json.loads((w/'gh-bake-report.json').read_text());h=json.loads((w/'handrail-report.json').read_text());counts={}
for r in b['records']:
 d=counts.setdefault(r['key'],{'paths':0,'posts':0,'solids':0});d['paths']+=1;d['posts']+=r['bars']
for r in h['records']:counts[r['key']]['solids']+=len(r['ids'])
with(w/'楼梯栏杆覆盖表.csv').open('w',encoding='utf-8-sig',newline='')as f:
 wr=csv.writer(f);wr.writerow(['楼梯编号','起始楼层','到达楼层','扶手轨道数','封闭扶手实体','GH栏杆组数','竖杆数'])
 for key,c in counts.items():lo,hi,core=key.split('|');wr.writerow([core,lo,hi,c['paths'],c['solids'],c['paths'],c['posts']])
files=[Path(p['path'])for p in models]+sorted((w/'最终截图2').glob('0[1-5]-*.png'))+[w/'成果说明.txt',w/'楼梯栏杆覆盖表.csv'];archive=w/'20261120-南方某小学-全楼楼梯扶手栏杆-第2次修改.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for p in files:z.write(p,p.name)
 for name in ['MeshPipeComponent.cs','LICENSE.txt']:z.write(w/'chromodoris-source'/name,'Chromodoris原作者源码/'+name)
with zipfile.ZipFile(archive)as z:assert z.testzip()is None
p={'path':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'models':models,'contents':[x.name for x in files]};(w/'package.json').write_text(json.dumps(p,ensure_ascii=False,indent=2));print(json.dumps(p,ensure_ascii=False,indent=2))
