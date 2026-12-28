from pathlib import Path
import json,hashlib,shutil,zipfile,csv
W=Path(__file__).resolve().parent;J=json.load(open(W/'final-report.json'));Q=json.load(open(W/'qa-report.json'));assert Q['passed']and Q['final_saved_reopen_equals_validated_checkpoint'];model=Path(J['path']);gh=Path(json.load(open(W/'gh-bake-report.json'))['gh_path']);dest=Path.home()/'Desktop/rhino建模文件/南方某小学';dest.mkdir(parents=True,exist_ok=True)
text='''南方某小学｜教学楼墙门窗、楼板厚度及操场大台阶更新
2026-11-25

输入：QQ最新邮件UID174，附件20261116-南方某小学-平面图_t3_t31111111111.dwg；SHA256 62388e521a09d4ef2805e19e7e8334945ae4ef807de736350e796d4e07086c6a。
本CAD八个图框未提供可识别的楼层文字；按168200×118800真实图框与既有各层墙线进行唯一几何匹配，确认从上到下为B1/GF/1F/2F/3F/4F/5F/6F，不照搬旧图排版顺序。
基准：20261125-窗台及窗顶相对楼层标高校正-第2次修改.3dm，SHA256 4a4c2f9819c835306bfba81bf86d1d4db9ca53964133a9f441dbe6aab4cebe93。

范围与保护：本次只更新教学楼墙、窗、门、普通楼板厚度，并新增2F操场至3F平台的大台阶、舞台和扶手栏杆。宿舍359对象和“本人建模”274对象逐件核对几何与属性保持。原172个楼梯实体、原扶手栏杆、柱、场地等未列为修改的2201个文件对象保持。三层共用板中的宿舍200+100厚度和洞口保持。

教学楼标高（mm）：B1-8300、GF-4500、1F0、2F4800、3F8600、4F12400、5F16200、6F20000、RF23500。普通层楼板总厚度由200面层+100结构改为120，屋面保持300；保留所有原板边、原楼梯洞口和局部降板标高。执行DupFaceBorder核对21块普通面层板的22个顶面，临时边界已清除。3F连续板仅教学楼部分改为120，宿舍下部仍保留300总厚；大台阶接入处额外开洞约6.187㎡（约0.742468m³），其余既有孔洞不变。

墙：按最新建-墙-砖的真实100/200/300等墙厚建立，排除绘在同一图层的大台阶90条线。普通层墙顶到上层楼面减120，6F墙顶到RF23500减300；门头连续补墙至墙顶。71个教学楼墙体封闭、有效、无裸边；保留源图真实圆弧，用真实弧线挤出侧壁。共面面合并，不能用关闭显示掩盖开放或错误几何。CAD少量小于2mm的实际端点间隙有记录后接合，不统一替换墙厚。

窗：1F落地窗底0；其余窗底为本层+900；窗顶=上层-830，不额外扣板厚。291个连续窗轴段，按600mm整模数及精确末端余量分为2340个平面实例，75种门窗定义按类别、实际W和H命名。门洞净高2200、从本层楼板顶起算、无门槛；217个门平面实例。门线画在墙侧面时，洞口深度按实际两端门垛截面确定，保留门平面位置，避免只补半墙厚。

前后变化：逐层参数、旧门窗计数及新分段计数见CSV；红删绿增图反映对齐后的墙顶材料投影变化。新旧图块分组和连续窗合并方法不同，旧窗312符号实例与新291轴段/2340窗块不能直接当作减少21樘窗。墙体127旧件合并成71个新实体，也不代表少建56段墙。新CAD中局部教室分隔及门窗布置按附件更新，不能沿用旧平面替代新图。

新增大台阶：三层平台向二层操场下降，25个152mm小台阶高差3800。舞台按从操场向上第6级，标高5712；后部每个大阶456（3小级）。转折小阶沿CAD真实边线布置，六个大阶与舞台衔接，后端增加一个300深、标高8448的接入踏面以衔接三层8600平台。一个完整封闭实体，193个平面，无裸边。三条原80×40截面Sweep1+Cap扶手；原GH17组件实际Group Bake，间距110、长度1100、半径5、20边、Cap True，共740根竖杆；GH另存并重开求解输出一致。

本次发现并修正：CreatePlanarBreps自动排列内外环时，个别大房间内环被返回为独立填充面，叠加相反面使IsSolid和体积检验仍可能通过。改为单外环建面，再显式AddPlanarFaceLoop(Inner)加入每个内环；逐封面核面积，并核整体表面积和体积。177处房间内空与367次水平面探测通过，避免将有效闭合误当作没有内部膜片。8591次门窗/门头/窗台材料检查及120次台阶顶面检查通过。

文件：完整合并Rhino模型，保存为Rhino8文件格式（实际运行Rhino9.1）；无需再导入零件。随附大台阶栏杆GH、8张截图、逐层CSV和验收JSON。GH继续编辑需要兼容的Chromodoris Mesh Pipe；本机使用已验证原作者组件恢复件，3dm烘焙成品可独立打开。截图01/02黄色仅为Rhino选中高亮，图层颜色均无黄色。其余为取消选择后的着色图。

第1至第5次文件均为内部建模/验收检查点，第6次是唯一最终交付版。只用最终第6次继续建模。文件在桌面项目目录按日期归档，Rhino和GH均已保存，发送前正常关闭Rhino。
'''
(W/'教学楼更新与前后变化说明.txt').write_text(text)
for p in[model,gh]:
 target=dest/p.name;assert not target.exists(),target;shutil.copy2(p,target);assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(target.read_bytes()).digest()
backup=dest/'完整参考备份/20261125-墙门窗及操场大台阶-UID174';backup.mkdir(parents=True,exist_ok=True)
for p in[W/'20261116-南方某小学-平面图_t3_t31111111111.dwg',W/'mail-manifest.json']:
 target=backup/p.name
 if not target.exists():shutil.copy2(p,target)
review=dest/'20261125-教学楼更新-审阅资料';review.mkdir(exist_ok=True)
files=[model,gh,W/'教学楼更新与前后变化说明.txt',W/'教学楼逐层参数与前后变化.csv',W/'qa-report.json']+sorted((W/'最终截图').glob('*.png'))
assert len(list((W/'最终截图').glob('*.png')))==8
for p in files[2:]:shutil.copy2(p,review/p.name)
archive=W/'20261125-南方某小学-教学楼墙门窗楼板及操场大台阶.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(archive)as z:
 assert z.testzip()is None;assert hashlib.sha256(z.read(model.name)).digest()==hashlib.sha256(model.read_bytes()).digest()
shutil.copy2(archive,dest/archive.name);report={'path':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'model':str(model),'model_sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'model_bytes':model.stat().st_size,'desktop_model':str(dest/model.name),'desktop_gh':str(dest/gh.name),'desktop_archive':str(dest/archive.name),'desktop_review':str(review),'file_count':len(files)};(W/'package.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
