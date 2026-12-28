from pathlib import Path
import json,hashlib,shutil,zipfile,csv,collections
w=Path(__file__).resolve().parent;J=json.loads((w/'build-report.json').read_text());Q=json.loads((w/'qa-report.json').read_text());P=json.loads((w/'wall-plan.json').read_text());assert Q['passed'];project=Path.home()/'Desktop/rhino建模文件/南方某小学';models=[]
for key in ['full','gh']:
 src=Path(J[key]);dest=project/src.name;h=hashlib.sha256(src.read_bytes()).hexdigest();assert not dest.exists()or hashlib.sha256(dest.read_bytes()).hexdigest()==h;shutil.copy2(src,dest);models.append({'role':key,'path':str(dest),'sha256':h,'bytes':dest.stat().st_size})
(w/'宿舍重建说明.txt').write_text('''南方某小学｜宿舍标准层与独立层高重建\n2026-11-23\n\n依据邮件UID173《宿舍》，宿舍.dwg SHA256 56671d61167dc5518c38d2c35cced3583b5ea4bc598f9cc13e6ab09f095958b3。最新基准为20261120-楼板线更新保留楼梯洞口-第4次修改.3dm，SHA256 c1963f628e61d73bca20f24177ce85c6b285a1a472b6ce4cf860a744dff8e371。\n\n范围：用户再次确认“仅修改宿舍，教学楼和本人建模不动”。宿舍3F起为首层，标高8600/12200/15800/19400，RF23000，各层高3600。教学楼继续保留最新模型的标高（RF23500），不按此次文字中的旧教学楼23000表回改。本人建模及子层274对象几何、属性不动；其他原图层属性保持。\n\nCAD无总图框，通过东西两处楼梯和北侧墙线对位，不缩放图纸。递归读取嵌套图块，门符号中的开启弧、门扇和实际洞口基线分别识别。部分主入口弧线经变换后圆心不对应铰点，采用明确门线和墙体实际端点确定洞口；西南一处符号有多条重叠旧线，以墙体真实开口为准。墙线少量小于1mm微错位按1mm局部平面网格协调，保留实际100/200等墙厚，未统一墙厚。\n\n每标准层识别24组单扇平开、2组双扇平开、9组推拉，以及1处仅有明确门基线的电梯/井道开口，共36组；4层共144组门洞，净高2200。每层仅东西楼梯间2窗，共8窗洞，窗台1200、洞高1200。全部表现为墙上的真实贯通洞口，不添加堵洞门扇或玻璃面；房间外侧的长条符号为推拉门，不误作窗。4层各一个连通封闭墙体，墙顶为楼面+3300，与上层300厚楼板相接。\n\n楼梯：每层东西各一组，从3F到4F、4F到5F、5F到6F、6F到RF，共8组40个封闭实体。西梯四跑，4+7+4+7=22级；东梯双跑11+11=22级，步高3600/22约163.636mm。按闭合剖面直线拉伸并封平面端口，梯板与平台厚300、真实折边保留、等参线关闭。2F以下及2F到3F的原连接楼梯保持，不重建教学楼楼梯。\n\n3F连续楼板保持原对象及原标高。4F到RF仅将宿舍区域从已有楼板中分离，教学楼剩余几何和标高保持。宿舍板外边界沿用最新4F标准板精确轮廓，面层200+结构100保持，按新CAD楼梯井重开洞并保留西梯入口平台。新标准板净面积268.160984㎡；屋面按同标准外轮廓与楼梯井补全。清除了原宿舍屋面边缘约0.03mm级的旧标高微小残条。\n\n相关扶手栏杆：移除已被新宿舍楼梯替代的旧件，按上次80×40截面Sweep1+Cap重建24条扶手，使用原GH的17组件Group实际Bake出24组网格1424根竖杆。间距110、长度1100、半径5、20边、封口True保持；GH保存后重开求解核验。复用本机已有原作者源码恢复组件，不作全局安装；继续编辑GH需要Chromodoris Mesh Pipe，3dm成品独立。105个原宿舍4F至6F阳台栏杆按新楼面分别下移200/400/600mm，3F及教学楼栏杆不动。\n\n核验：新实体有效封闭无裸边；门窗洞口752次位置/高度检查、墙体与房间1696次检查、教学楼板区653次检查通过（详见最终报告，微小清理后数值可能因取样跳过边界略变）。教学楼楼板保留部分体积守恒；未改的132个楼梯实体和本人建模逐对象比对。宿舍楼面、300板厚、墙高3300、22级和层间终点核验。原西侧教学楼10级480mm步高待复核事项保持，本次不改。\n\n交付：完整合并3dm（Rhino8文件格式，实际Rhino9.1）、宿舍楼梯栏杆GH、7张截图、门洞分类与尺寸表及说明。最终模型第2次修改，第1次为未发送检查点。完整模型已包含新宿舍与栏杆，无需重复导入。已按日期保存桌面项目目录，并另存会话恢复后正常关闭Rhino。\n''')
name={'swing':'单扇平开','double-swing':'双扇平开','sliding':'推拉','baseline-opening':'明确基线井道门'}
with(w/'宿舍门窗洞口表.csv').open('w',encoding='utf-8-sig',newline='')as out:
 wr=csv.writer(out);wr.writerow(['楼层','楼面标高mm','编号','类型','洞口宽mm','窗台mm','洞口高mm','模型中心X','模型中心Y'])
 for fl,z in J['dorm_floor_z'].items():
  if fl=='RF':continue
  for i,d in enumerate(P['doors']):
   # The classified wall-jamb segments determine actual opening width.
   seg=d['segments'][0];width=sum(((s[-1][0]-s[0][0])**2+(s[-1][1]-s[0][1])**2)**.5 for s in d['segments']);cx=sum(p[0]for p in seg)/len(seg)+P['model_origin'][0];cy=sum(p[1]for p in seg)/len(seg)+P['model_origin'][1];wr.writerow([fl,z,'D'+str(i+1),name[d['type']],round(width,2),0,2200,round(cx,3),round(cy,3)])
  for i,p in enumerate(P['windows']):
   ps=p['outer'];xs=[v[0]for v in ps];ys=[v[1]for v in ps];wr.writerow([fl,z,'W'+str(i+1),'楼梯间窗',round(max(xs)-min(xs),2),1200,1200,round((min(xs)+max(xs))/2+P['model_origin'][0],3),round((min(ys)+max(ys))/2+P['model_origin'][1],3)])
shots=sorted((w/'最终截图').glob('*.png'));assert len(shots)==7;files=[Path(r['path'])for r in models]+shots+[w/'宿舍重建说明.txt',w/'宿舍门窗洞口表.csv'];archive=w/'20261123-南方某小学-宿舍标准层重建-最终.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for path in files:z.write(path,path.name)
with zipfile.ZipFile(archive)as z:assert z.testzip()is None
report={'path':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'model':models[0]['path'],'model_sha256':models[0]['sha256'],'models':models,'files':[p.name for p in files]};(w/'package.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
