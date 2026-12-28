import json,zipfile,hashlib,shutil
from pathlib import Path
w=Path(__file__).resolve().parent;s=json.loads((w/'saved-model.json').read_text());p=Path(s['path']);project=Path.home()/'Desktop/rhino建模文件/南方某小学';dest=project/p.name
h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
if dest.exists():assert h(dest)==h(p)
else:shutil.copy2(p,dest)
assert h(dest)==h(p);s.update(desktop_path=str(dest),sha256=h(p));(w/'saved-model.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
text='''南方某小学｜2026-11-17 门窗墙体楼板更新

基准：20261112-多层立面建模-第2次修改.3dm。
新图：邮件UID165，20261116-南方某小学-平面图_t3_t3(新楼板).dwg。
仅替换门、建-窗窗户、墙体和楼板，旧源参考及其余建筑构件保留；立面和柱等未改。

参数：楼板面层200+结构100向下；门高2200无门槛；窗台900，窗顶在650梁下；墙顶在楼板底。
教学楼原标高继续沿用：B1 -8300、GF -4500、1F 0、2F 4800、3F 8600、4F 12200、5F 15800、6F 19400、RF 23000mm。
宿舍独立标高：1F 0、2F 3600、3F 7200、4F 10800、5F 14400、6F 18000、RF 21600mm。
新图6F宿舍缺墙门窗，按用户确认的标准层重复关系，用新图5F宿舍墙门窗补齐6F；已明确绘图的1F–5F按各自图示更新。6F楼板使用其本层明确板线。
楼板保留内洞并按原栋分区，曲线平面区域采样弦差上限0.1mm。门窗按原表达继续使用命名面Block；推拉门叶片按新图闭合轮廓成实体。墙为封闭Brep，布尔未完整通过的部分保留不重叠封闭标高段。

本次985件：222墙体封闭体、40板体（20面层+20结构）、329普通门Block、358窗Block、36闭合推拉门叶片。
替换旧942件，111252件范围外物件几何与图层核对不变，原图层颜色/可见性/锁定/线型/材质等保持。场景112237物件。
1982采样点检查通过：1243墙内点、329门净空、358窗净空、36推拉门净空、16板洞。
已原生Rhino8保存并File3dm重读验证；未使用Grasshopper。
已有立面按用户限定范围保留，本轮没有按新门窗重设计立面；未做施工节点及全模型碰撞审定。

截图01、02选中本次更新构件；03为不选中整体，04为宿舍局部。
'''
(w/'更新说明.txt').write_text(text,encoding='utf-8');archive=w/'南方某小学-20261117-门窗墙体楼板更新.zip';assert not archive.exists()
files=[p,w/'更新说明.txt',w/'01-更新构件-透视.png',w/'02-更新构件-顶视.png',w/'03-最新模型-透视.png',w/'04-宿舍更新.png']
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in files:z.write(f,f.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None;assert hashlib.sha256(z.read(p.name)).hexdigest()==s['sha256']
result={'path':str(archive),'bytes':archive.stat().st_size,'sha256':h(archive),'files':[f.name for f in files],'model_sha256':s['sha256']};(w/'package.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
