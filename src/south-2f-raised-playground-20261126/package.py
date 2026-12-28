from pathlib import Path
import json,hashlib,shutil,zipfile
W=Path(__file__).resolve().parent;J=json.loads((W/'final-report.json').read_text());assert J['passed']and J['saved_reopened'];D=Path.home()/'Desktop/rhino建模文件/南方某小学';review=D/'20261126-二层升板楼梯坡道-审阅资料';review.mkdir(exist_ok=True)
note=W/'二层升板楼梯坡道及三层大台阶说明.txt';note.write_text('''南方某小学｜二层升板、楼梯坡道及三层大台阶
最终接续：20261126-二层升板楼梯坡道及三层大台阶-第2次修改.3dm（完整建筑）。第1次是保存前检查点。
唯一基准：用户邮件UID177《南方某小学楼板修改》超大附件20261125-建模立面（加窗加楼梯）.3dm，137213509字节，SHA256 5e5bf9281080138781e35e6938e683833597607ce224ddd957c3283b04e4dac5。本版没有用助手上版模型代替邮件基准；用户本次新增立面、地形等原件保留。
源CAD：222.dwg，40000字节，SHA256 dc1b5e98c4d8d79c80271ce6e0fab57e4e615ab2c82cf9c3f0afd0bb0c5754eb。三蓝框文字2F板线、2F梯坡、3F大台阶。按图框定位，以三个未改中庭原角点复核统一X微调+0.04299509665mm，Y不调，无旋转缩放。

2F楼板：左侧楼面4800、底4680；操场楼面5400、底5280。沿用邮件原板真实120mm厚度。原板顶面实际执行DupFaceBorder，保留7个原内环中所有楼梯洞口；复合中庭加楼梯孔保留完整，其他新CAD板线及孔域按图。新左板净面积约3946.717175㎡，操场约3911.869342㎡。原右侧CAD曲线有0.091195mm端口，补精确短闭合线，保留原圆弧而非用折线替代。
共同板边：5组120mm厚封口墙，底4800、顶5280，与上部操场120mm板边共同封住600mm高差。按CAD共边折线成整体分组，不跨楼梯/坡道口封堵。墙厚采用相邻原板120mm，未改既有墙体。
三处短连接梯：用户明确选择严格保留CAD，踏面270mm，3个踏面+4个150mm高差，从4800到5400；未把810进深改成900。仅踏面踢面开放曲面，不封外侧板、底板。
南侧长景观梯：按本次CAD35条内部踏步/平台分界和两端界线，36个面带，36个150mm高差从0至5400。保留图纸真实外边、270与300的混合间距及中间长平台，末端300mm面带为5400上端平台，不再额外添第37个高差。上端实际接操场板，不接左4800板。
坡道：按无踏步线的矩形轮廓，从左4800至右5400，水平长6000，宽2651.2515，坡度10%；120mm厚斜板有效封闭，端点接对应板面。没有把坡道误做楼梯。
3F大台阶：按新CAD34个真实区域重建，源图已取消上一版舞台的8个小分格。8600至5400共3200，依CAD分区重新核20个高差，每小级160、大级480，舞台6200；保留L形转折，仅踏面踢面开放曲面，无外侧实心板、底板。此160用于3F新图高差关系，2F短梯及长梯为150。

用户另行明确允许跑道、草坪、跑道线随操场板抬高600。本版仅对这三层的7个对象整体Z平移600，保留原形状、XY及原相对板面10/15mm偏移，未重建这些图形。
修改范围：删除并替换原2F普通板1件；新增2板、4梯、1坡道、5封口墙及1件3F大台阶，共13件；7个操场表面对象Z平移。另5848原文件对象逐件几何/属性核对保持（含定义成员），其中本人建模1050、宿舍309。邮件模型原2F/3F景观台阶已被删除，本轮按新CAD补建，没有从助手旧版回填其他构件。原墙、窗门、柱、其他楼板和楼梯、扶手栏杆等保持。新部件位于AI建模原楼板/景观台阶层及新增升板连接的楼梯、坡道、封口墙子层。原图层属性不变，无新增黄色；截图黄色是选中高亮。

质检：新板/坡板/封口墙有效封闭、零裸边、面积×厚度与体积一致；台阶有效开放，Join面积守恒。实际保存模型导出踏面/坡面环与源CAD叠图，2F投影面积差0、3F约0.000302mm²，完整线网误差分别约4.83e-6和7.16e-8mm；0.05mm阈值下漏线/多余边均0。踏面联合覆盖无实质重叠；三个独立原楼梯孔原生空气柱检查无填充。三短梯6端、坡道2端、南长梯上端、3F两出口共11个相邻板面探针通过。

Rhino8文件格式；实际Rhino9.1建模、另存并回读5868文件对象。保存GUI会话恢复，仅复制已审阅视窗到稳定File3dm，避免GUI重写保护构件。本轮未使用/修改GH，不另造GH。截图为20件本次新件及获准平移对象，Perspective/Top实际Zoom Selected、ViewCaptureToClipboard；附未选中细部和2F/3F实际CAD叠图。桌面同名归档，SHA一致；按项目约定正常退出Rhino后发送邮件。
''')
files=[Path(J['path']),note,W/'final-report.json',W/'cad-qa.json',W/'native-connection-qa.json',W/'slab-build-report.json',W/'source-model.json']+[W/x for x in ['01-Perspective-selected.png','02-Top-selected.png','03-overview-shaded.png','04-3F-detail.png','05-2F-connections.png','2F-actual-CAD-overlay.png','3F-actual-CAD-overlay.png']]
def copy(p,q):
 if q.exists():assert p.read_bytes()==q.read_bytes()
 else:shutil.copy2(p,q)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(q.read_bytes()).digest()
for p in files:
 copy(p,review/p.name)
 if p.suffix=='.3dm':copy(p,D/p.name)
a=W/'20261126-南方某小学-二层升板楼梯坡道及三层大台阶.zip';assert not a.exists()
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=6,strict_timestamps=False)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(a)as z:assert z.testzip()is None
copy(a,D/a.name);P={'path':str(a),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'model':J['path'],'model_sha256':hashlib.sha256(Path(J['path']).read_bytes()).hexdigest(),'desktop_model':str(D/Path(J['path']).name),'review':str(review),'contents':[p.name for p in files]};(W/'package.json').write_text(json.dumps(P,ensure_ascii=False,indent=2));print({k:v for k,v in P.items()if k!='contents'})
