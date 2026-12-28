from pathlib import Path
import json,csv,hashlib,zipfile,shutil
w=Path(__file__).resolve().parent;j=json.loads((w/'final-report.json').read_text());p=Path(j['path']);gh=Path('.//artifacts/south-stairs-source-rebuild-20261126/20261126-侧板鼻口及完整栏杆-第1次修改.gh');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with(w/'分组清单.csv').open('w',encoding='utf-8-sig',newline='')as f:
 c=csv.writer(f);c.writerow(['组名称','构件数','选择命令']);c.writerows([[g['name'],g['count'],'_SelGroup "'+g['name']+'"']for g in j['groups']])
(w/'交付说明.txt').write_text('''本次仅整理分组与图层，不改几何。
最终完整模型：20261127-楼梯扶手独立分组及图层整理-第3次修改.3dm（第1/2次为内部检查点）
在上一版20261126源码侧板鼻口完整栏杆第2次基础上，对所有现有AI楼梯按每座楼梯独立建立组：61个楼梯组、61个扶手组、15个栏杆组，共428对象。
楼梯组包含该梯的梯体、平台、侧板、踏面饰面；扶手实体独立成组，竖杆栏杆也独立成组。点击任一组员可整组选择，或用_SelGroup按CSV所列名称选择。没有将全楼所有楼梯合成一个大组。
旧跨类别的组成员关系已从目标对象移除，未改变其他对象的分组。
所有既有构件仍放于原对应教学/宿舍/景观图层。AI建模::楼梯重建新增“楼梯”父层，原梯段/侧板/踏面饰面移为它的子层；扶手与扶手栏杆保持独立层。12条隐藏轨道移至独立隐藏的“扶手轨道参考”层，不再混在扶手实体层。
5982个对象几何CRC逐件与上一版一致；其他对象公开属性和UserString保持。137个组已在Rhino实际逐组执行SelGroup核验，无跨组误选。
本人建模及所有墙门窗楼板不改。宿舍仅楼梯相关分组改变，不改几何。
附上一版原GH，字节未变，无需重新烘焙；模型已含成品，重复Bake会生成重叠对象。
Rhino8文件格式，实际Rhino9保存及回读，未声称Rhino8宿主实测。本次用户“基本认可”记录为上一版形体认可，本次分组版待审阅。
''')
z=w/'20261127-南方某小学-楼梯扶手分组-最终成果.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as a:
 for f in[p,gh,w/'分组清单.csv',w/'交付说明.txt',w/'final-report.json',w/'selection-qa.json',*w.glob('0*.png')]:a.write(f,f.name)
d=Path('.//南方某小学')
for f in[p,z]:shutil.copy2(f,d/f.name);assert sha(f)==sha(d/f.name)
P={'path':str(z),'sha256':sha(z),'bytes':z.stat().st_size,'desktop_model':str(d/p.name),'model_sha256':sha(p)};(w/'package.json').write_text(json.dumps(P,ensure_ascii=False,indent=2));print(P)
