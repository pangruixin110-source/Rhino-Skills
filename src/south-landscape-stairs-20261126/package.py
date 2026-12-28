from pathlib import Path
import json,hashlib,shutil,zipfile
W=Path(__file__).resolve().parent;J=json.loads((W/'final-report.json').read_text());assert J['passed']and J['saved_reopened'];GH=json.loads((W/'gh-final-bake-report.json').read_text());assert GH['reopen_solve_passed']and not GH['errors'];dest=Path.home()/'Desktop/rhino建模文件/南方某小学';assert dest.exists();review=dest/'20261126-景观台阶修正-审阅资料';review.mkdir(exist_ok=True)
text='''南方某小学｜20261126 景观台阶及扶手修正

完整模型：20261126-景观台阶及扶手修正-第2次修改.3dm。请从此版继续；独立审阅件只是同批台阶和栏杆，不要重复合并。
源图：邮箱UID175，20261126-楼梯.dwg，SHA256 6050dcae35c49f39bdd97333fc4ce5c0d1ebe899ad2b7e4a513178afaec0f6f1。

本次修正：
1. 用户已取消矩形限制，按CAD真实外形成面。重新提取三层大台阶两侧踏步内端点，去掉旧版误取端点形成的额外切角、凹凸和约50mm的外缘残片；5组每3级小台阶的最低踏面与旁边大台阶完全平齐。
2. 三层至操场大台阶保持4800→8600，基本步高152，大阶456，舞台5712。5组平齐标高分别7992/7536/7080/6624/6168。
3. 1F、2F新台阶为景观台阶，不按建筑层高分配步高；根据既有本层台阶150mm规则，1F10级、高差1500，2F34级、高差5100。两处下端本版以现状地面0起算，上端分别1500、5100；这组绝对标高是本轮依据地面与级数的定位，CAD没有竖向尺寸。1F保留300mm上端承接踏面，图中的大花园轮廓仅作参照，没有新建整块花园。
4. 1F下部为整体填实封闭实体。2F和3F仅踏面、踢面及必要的内部高差面，不生成外侧封板、底板或封闭梯板实体；均为有效开放Brep。
5. 删除原1209、1202、1203及grand-playground相关旧台阶、扶手、轨道和栏杆31件；新增3组台阶、8条封闭扶手、8条隐藏轨道和8个栏杆网格，共27件。
6. 扶手以建-三维-栏杆中的5条线为参考；1F无给定扶手线，按真实梯侧各内退50mm生成两条，三层内侧及舞台开放边沿用并修正原有保护范围。扶手沿用原80×40截面Sweep1+Cap；栏杆沿用原GH17组件，间距110、长度1100、半径5、20边、封口True，1092根竖杆。GH重开求解及端点检查通过。

StairsGen试用结果：
本机Rhino9.1加载StairsGen1.4.0发行版成功，实际调用插件原生StairGeometry.Build生成踏步布局和封闭母体，无警告。插件默认输出封闭梯板，不能直接满足本次开放底部要求，也不能自动读CAD还原所有特殊平台。最终用其原生踏步标高与母体结果，按CAD外形二次构建踏面/踢面；1F填实；扶手继续采用项目原截面和GH。不是声称插件一键完成全部工作。

保护与兼容：
其余4905对象几何/属性核对保持，包括本人建模274、宿舍359、原169楼梯实体；墙、门窗和楼板未修改。新件统一在AI建模::景观台阶下分实体、踏面踢面、扶手、扶手栏杆四子层，均浅灰，无黄色图层。
实际运行Rhino9.1，模型保存为Rhino8文件格式，已在Rhino9回读；未声称Rhino8宿主实测。GH编辑仍需要兼容的Chromodoris Mesh Pipe组件，烘焙3dm可独立打开。
01/02截图选中黄色为Rhino高亮；03为三层细部，04为1F实体，05为2F开放台阶，06为三层底部开放检查。
''';note=W/'景观台阶修改说明.txt';note.write_text(text);files=[Path(J['path']),Path(J['parts']),Path(GH['gh_path']),note,W/'final-report.json',W/'grand-build-report.json',W/'other-build-report.json',W/'gh-final-bake-report.json']+[W/n for n in ['01-final-Perspective-selected.png','02-final-Top-selected.png','03-grand-detail.png','04-1F-solid-detail.png','05-2F-open-detail.png','06-grand-underside.png']]
def copy(p,q):
 if q.exists():assert q.read_bytes()==p.read_bytes(),str(q)
 else:shutil.copy2(p,q)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(q.read_bytes()).digest()
for p in files:
 copy(p,review/p.name)
 if p.suffix in ['.3dm','.gh']:copy(p,dest/p.name)
archive=W/'20261126-南方某小学-景观台阶及扶手修正.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6,strict_timestamps=False)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(archive)as z:assert z.testzip()is None
copy(archive,dest/archive.name);P={'path':str(archive),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'model':J['path'],'model_sha256':hashlib.sha256(Path(J['path']).read_bytes()).hexdigest(),'desktop_model':str(dest/Path(J['path']).name),'review':str(review),'contents':[p.name for p in files]};(W/'package.json').write_text(json.dumps(P,ensure_ascii=False,indent=2));print(json.dumps(P,ensure_ascii=False))
