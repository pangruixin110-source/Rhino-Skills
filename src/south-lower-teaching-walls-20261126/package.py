from pathlib import Path
import json,hashlib,shutil,zipfile
W=Path(__file__).resolve().parent;J=json.loads((W/'final-report.json').read_text());assert J['passed']and J['saved_reopened'];D=Path.home()/'Desktop/rhino建模文件/南方某小学';review=D/'20261126-宿舍下部教学楼墙体补全-审阅资料';review.mkdir(exist_ok=True)
text='''南方某小学｜宿舍下部1F、2F教学楼墙体补全

最终完整模型：20261126-宿舍下部一二层教学楼墙体补全-第3次修改.3dm。此版包含刚完成的景观台阶，应以此继续；第1/2次仅内部检查点。
基准：20261126-景观台阶及扶手修正-第2次修改.3dm。
源图：11月25日邮箱UID174的教学楼墙门窗CAD，沿用其1F/2F真实对位及原始线条，不使用3F以上宿舍标准层平面替代下部教学楼。

纠正：此前用宿舍XY范围剔除教学楼构件，错误波及1F和2F。用户现已明确：宿舍不做只指3F以上，下部两层属于教学楼必须建模。因此仅恢复该范围两层墙体及遗漏的对应门窗，3F以上宿舍保持。

新增与连接：补1F/2F各一组墙体。1F补墙与右侧已有教学楼相连墙体BooleanUnion、合并共面，保留原相连墙GUID；对区域外材料体积核对保持。2F新增一个闭合墙体。同步补14段窗，按600mm及余量共62窗Block实例；10门Block实例，复用同尺寸现有定义。没有重做其他楼层。

标高：1F底0，墙顶4680，对应2F板底；2F底4800，本区域上部共用3F楼板原厚300、底8300顶8600，保持楼板不动，新2F墙顶按实际板底8300收口，避免穿板。1F落地窗0→3970，2F窗5700→7770；门从本层0/4800起高2200，门窗实际墙洞均保留。未套用宿舍专用窗1200/1200。

质检：两组补墙有效封闭、裸边0；显式封面内环、净面积、表面积及体积通过。CAD中两个自交封闭轮廓已按实际材料域整理；外墙轮廓与内侧房间/楼梯空区按嵌套区分，避免将闭合房间整块填为墙。19处空气柱及48个门窗洞口/门窗顶上材料点通过。合并后的全部相关墙组再次检查。实际保护4931原有文件对象（除1F必要接墙外）几何/属性核对一致，包括本人建模274、3F以上宿舍359和574个楼梯/扶手等相关对象，刚完成的景观台阶保持。

图层继续按墙、门、窗分类，墙体浅灰，无新增黄色。模型Rhino8文件格式，实际Rhino9.1执行并回读。本轮未修改GH，之前已保存的栏杆GH仍适用。附件另含选中Perspective/Top截图、取消选中细部和验收报告。
''';note=W/'宿舍下部教学楼墙体补全说明.txt';note.write_text(text)
files=[Path(J['path']),note,W/'final-report.json',W/'native-qa.json',W/'wall-build-report.json']+[W/f for f in ['01-final-Perspective-selected.png','02-final-Top-selected.png','03-final-restored-wall-detail.png']]
def copy(p,q):
 if q.exists():assert q.read_bytes()==p.read_bytes()
 else:shutil.copy2(p,q)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(q.read_bytes()).digest()
for p in files:
 copy(p,review/p.name)
 if p.suffix=='.3dm':copy(p,D/p.name)
a=W/'20261126-南方某小学-宿舍下部一二层教学楼墙体补全.zip';assert not a.exists()
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=6,strict_timestamps=False)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(a)as z:assert z.testzip()is None
copy(a,D/a.name);P={'path':str(a),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'model':J['path'],'model_sha256':hashlib.sha256(Path(J['path']).read_bytes()).hexdigest(),'desktop_model':str(D/Path(J['path']).name),'review':str(review),'contents':[p.name for p in files]};(W/'package.json').write_text(json.dumps(P,ensure_ascii=False,indent=2));print(json.dumps(P,ensure_ascii=False))
