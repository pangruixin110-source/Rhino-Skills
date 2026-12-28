from pathlib import Path
import json,csv,hashlib,zipfile,shutil
W=Path(__file__).resolve().parent;J=json.loads((W/'final-report.json').read_text());model=Path(J['path']);gh=W/'20261127-GF升板弧形楼梯及3F大台阶栏杆-第1次修改.gh';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert J['saved_reopened'];assert json.loads((W/'native-qa.json').read_text())['passed'];assert json.loads((W/'cad-qa.json').read_text())['passed'];assert json.loads((W/'connection-qa.json').read_text())['passed'];assert json.loads((W/'selection-qa.json').read_text())['passed']
text='''南方某小学｜GF升板、1F/2F楼板、弧形景观梯及3F大台阶更新
唯一完整接续：20261127-GF升板弧形楼梯及楼板梯坡更新-第6次修改.3dm
第1至5次为本机内部检查点，不作交付。截图为本轮更改对象隔离视图，保存模型时已恢复原显示状态，其他建筑没有删除。

源图：邮箱UID180《新楼板楼梯》的222.dwg（46466字节），SHA256 90a1cb82fd894a139894750a078db22084b0aa0473042336d48d37876dc314bb。
基准：上一版楼梯扶手独立分组及图层整理第3次，SHA256 4b727afec64f36247ebc1284d39edf4972b0b645cc6dbc054d269b524845e268。
CAD的7个图框通过文字、蓝框及既有对应边界定位；部分板线在块内，应用实际实例变换后才按图框对齐。

楼板：GF低板顶−4500、升板顶−3100；1F顶0；2F左板顶4800、操场顶5400，均沿用120mm厚。5块板按新CAD替换，原楼梯洞口和1F局部降板及其空洞保留。按您确认，GF升板中另保留B1→GF楼梯BG01出口上方开洞，取实际原楼梯水平投影，约9.476m²，不改BG01楼梯。
共边封口墙GF底−4500/顶−3220，2F底4800/顶5280，配合120mm上板侧面封闭1400/600高差；共7组连续墙，梯坡口留空。

GF：两段长条区为中间大台阶、两侧小台阶，按您最后更正的大台阶步高450/进深900、小台阶150/300。GF1400总高差，下降末级大台阶补500、小台阶补200。两段共用中部小阶且宽踏面连通，作为一个连续GF景观梯组件成组。北侧原GF-EXTERIOR-GRAND转角台阶按新CAD改为−3100→−4500，小级150、末级200。
1F：按CAD9个300mm踏面+完整花园平台；从0上行每级150，平台1500。保留1F填实构造。
2F：按您确认保留CAD270mm踏面；南/北两处短梯和原南侧长梯的全部控制线与新图完全一致，连同既有扶手栏杆保持。原中部短梯改为新直坡道，6000mm长、600mm升高、坡度10%、厚120；原另一坡道保持。
新增弧形景观梯保留真实圆弧，CAD为两段各16个270mm踏面及1800mm平台，按32个150高差连接4800→0；顶、底同高面带分别接楼层，未另增高差。
3F：按当前CAD34区重建，3F8600向操场5400下降，小级150、大级450、900进深，舞台6350。末端转角接5400的踢面补350，并沿实际L形最低踏步外前缘成面，未将内部共边重复封口。

沿用上版构造：GF/2F/3F梯段底部开放且有连续侧板遮挡120mm梯梁；1F填实。3F和新2F弧形梯共67块饰面向上10mm、前缘沿下行外挑10mm。原南长梯36块饰面保持。完成面比控制踏面高10mm，相邻原楼板不因饰面平移。
关联扶手仍为原80×40截面Sweep1+Cap。本轮15条连续封闭扶手、1279根竖杆；GH17组件、间距110、半径5、20边及封口保留，实际杆长按完成面重算约1100–1297.86mm。新GH仅对应本轮15条轨道，完整模型已含全部新旧成品，勿重复Bake；以后改踏面/轨道需重算持久化杆长。
StairsGen原核心CadPrism用于直边饰面和1F实体适配，保留已认可的源码普通梯；新弧形梯采用Rhino原生圆弧/曲面适配，不称原插件自动读CAD一键生成。

分组/图层：23个新部件组，楼梯、扶手、栏杆分别独立，辅助轨道独立隐藏参考层；保存回读并在Rhino逐组SelGroup核对。上一版梯段/侧板/饰面父层未正确保存的问题已修复，图层ID和部件归属保持，完整层级为AI建模→楼梯重建→楼梯→梯段/侧板/踏面饰面。

检查：最终6058对象，删除71原目标、加入147；5911原对象几何、属性语义及组逐项保持，包含本人建模1050、宿舍309，既有跑道草坪线、墙门窗柱、其他楼板楼梯不动。实际模型控制线与当前CAD在0.05mm阈值下漏线/多余边0，板边最大分析误差约0.005mm，24个真实板面接口探针、885扶手路径样点和1279杆落脚通过。开放组合无非流形边。GF原CAD一条闭合边多出约0.669mm无界线头，按与相邻CAD轮廓的真实交点裁掉该分析线头，不为其生成零宽踏面。饰面鼻口的10mm偏移单独核验，不用它冒充与未偏移CAD零差。

文件为Rhino8格式，实际Rhino9.1保存并回读；GH同机重开求解通过。3dm已烘焙，打开不依赖GH插件。GH编辑需兼容MeshPipe组件，附原作者源码/许可及本机恢复件；该恢复件不声称Rhino8宿主通用二进制。截图01/02为实际选中132对象Zoom Selected后ViewCaptureToClipboard，其他为分区细部和CAD叠图。
'''
(W/'交付说明.txt').write_text(text)
with(W/'本轮分组清单.csv').open('w',encoding='utf-8-sig',newline='')as f:
 c=csv.writer(f);c.writerow(['组名','数量','选择命令']);c.writerows([[r['name'],r['count'],'_SelGroup "'+r['name']+'"']for r in J['groups']])
files=[model,gh,W/'222.dwg',W/'交付说明.txt',W/'本轮分组清单.csv']+[W/n for n in ['final-report.json','native-qa.json','cad-qa.json','connection-qa.json','selection-qa.json','BG01-opening-plan.json','grand-terminal-qa.json','gh-final-bake-report.json']]+list(W.glob('0[1-8]-*.png'))+list(W.glob('*-CAD-overlay.png'))
z=W/'20261127-南方某小学-GF升板及景观梯坡-最终成果.zip';P=W.parent/'south-stairs-source-rebuild-20261126'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as a:
 for f in files:a.write(f,f.name)
 for folder in ['source','upstream-core','gh-dependency']:
  for f in(P/folder).rglob('*'):
   if f.is_file():a.write(f,str(Path('源码及依赖')/folder/f.relative_to(P/folder)))
d=Path('.//南方某小学')
for f in[model,gh,z]:
 p=d/f.name
 if p.exists():assert sha(p)==sha(f),'Refuse overwrite unlike Desktop file'
 else:shutil.copy2(f,p)
 assert sha(p)==sha(f)
r={'path':str(z),'sha256':sha(z),'bytes':z.stat().st_size,'desktop_model':str(d/model.name),'desktop_gh':str(d/gh.name),'model_sha256':sha(model),'gh_sha256':sha(gh)};(W/'package.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(r)
