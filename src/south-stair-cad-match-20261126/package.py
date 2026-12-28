from pathlib import Path
import json,hashlib,shutil,zipfile
W=Path(__file__).resolve().parent;J=json.loads((W/'final-report.json').read_text());assert J['passed']and J['saved_reopened'];D=Path.home()/'Desktop/rhino建模文件/南方某小学';review=D/'20261126-景观台阶CAD投影及平台修正-审阅资料';review.mkdir(exist_ok=True);gh=Path(json.loads((W/'gh-final-bake-report.json').read_text())['gh_path'])
note=W/'景观台阶CAD及平台修正说明.txt';note.write_text('''南方某小学｜景观台阶CAD投影及平台修正
最终接续：20261126-景观台阶CAD及平台修正-第3次修改.3dm（完整建筑）；第1/2次为过程检查点。
基准：最新宿舍下部一二层教学楼墙体补全第3次，保留该版修复，不回退旧主体。
源图：UID175 20261126-楼梯.dwg，SHA6050dcae35c49f39bdd97333fc4ce5c0d1ebe899ad2b7e4a513178afaec0f6f1。

用户最新确认：CAD外形优先，允许重新核定级数和标高。
1F：补全约4502×9900mm的完整CAD闭合花园平台，标高1500，底0，填实实体；原10个150mm高差由9踏面与完整第10级平台构成。去掉原额外300mm上端过渡。平台两侧扶手和GH栏杆延长，保留端部出入口。
3F：按CAD42个实际闭合区域重建，保留真实L形转折；删除原图外300mm上端过渡和推算延长边，减少约6.187㎡错误投影。仅开放踏面、踢面和内部高差面，不做外侧板或底板。
3F高度重新核定为8600→4800，共20个高差×190mm；5组三小级对应大级570mm，舞台5750，随后5个高差连接操场4800。舞台边缘CAD的8个闭合小分格暂按同标高平台分缝保留，不将其伪称为八个竖向台阶；这样保留完整CAD投影，避免原连续下降方案中的先降后升。以上为本版模型设计取值，源CAD未标竖向尺寸，不是规范或图纸原标注。

扶手沿CAD参照线、真实阶侧与舞台边更新，原80×40截面Sweep1+Cap；GH仍为原17组件，间距110、长度1100、半径5、20边、封口True。保存完整8分支定义并独立重开求解，1254根竖杆端点检查通过；完整模型仅替换1F/3F五条关联栏杆，2F及对应原几何保持。

实测：导出Rhino原生实际水平面环再与CAD比较。3F漏线/多余边长度均0（0.01mm线缓冲），投影增减面积合计约0.000074mm²；1F投影对称差约0.000073mm²、最大边界距离约3.26e-8mm、踏步漏线0。不是只检查生成脚本输入，也不是只凭有效Brep判通过。3F42水平面、合计128面，Join前后面积守恒；1F有效封闭零裸边，3F有效开放。
仅替换17对象；其余4993原文件对象几何/属性保持，包括本人建模274、宿舍359，以及2F景观楼梯和其他墙门窗板。原图层保持，无新增黄色。黄色截图是选中高亮，不是图层颜色。
完整模型为Rhino8文件格式，实际Rhino9.1执行；保存GUI会话恢复，仅复制已审阅视图至稳定File3dm后回读核验，不用GUI重写旧构件。独立审阅件只含改动部件，不能重复合并到完整模型。
''')
files=[Path(J['path']),gh,W/'20261126-景观台阶CAD及平台-独立审阅件-第2次.3dm',note,W/'final-report.json',W/'1F-cad-comparison.json',W/'3F-cad-comparison.json',W/'gh-final-bake-report.json']+[W/x for x in ['01-final-Perspective-selected.png','02-final-Top-selected.png','04-1F-platform.png','05-3F-final-detail.png','1F-after-top-overlay.png','3F-after-top-overlay.png','before-top-overlay.png']]
def copy(p,q):
 if q.exists():assert p.read_bytes()==q.read_bytes()
 else:shutil.copy2(p,q)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(q.read_bytes()).digest()
for p in files:
 copy(p,review/p.name)
 if p.suffix in ['.3dm','.gh']:copy(p,D/p.name)
a=W/'20261126-南方某小学-景观台阶CAD及平台修正.zip';assert not a.exists()
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=6,strict_timestamps=False)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(a)as z:assert z.testzip()is None
copy(a,D/a.name);P={'path':str(a),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'model':J['path'],'model_sha256':hashlib.sha256(Path(J['path']).read_bytes()).hexdigest(),'desktop_model':str(D/Path(J['path']).name),'review':str(review),'gh':str(gh),'contents':[p.name for p in files]};(W/'package.json').write_text(json.dumps(P,ensure_ascii=False,indent=2));print({k:v for k,v in P.items()if k!='contents'})
