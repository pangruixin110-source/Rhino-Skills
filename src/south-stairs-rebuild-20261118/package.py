from pathlib import Path
import json,hashlib,shutil,zipfile
w=Path(__file__).resolve().parent;j=json.loads((w/'rebuild-report.json').read_text());q=json.loads((w/'qa-report.json').read_text());assert q['passed'];src=Path(j['path']);dest=Path.home()/'Desktop/rhino建模文件/南方某小学'/src.name;h=hashlib.sha256(src.read_bytes()).hexdigest();assert not dest.exists()or hashlib.sha256(dest.read_bytes()).hexdigest()==h;shutil.copy2(src,dest);assert hashlib.sha256(dest.read_bytes()).hexdigest()==h
text='''南方某小学｜全楼楼梯剖面拉伸重建\n2026-11-18｜Rhino8原生封闭Brep，单位mm，公差0.01mm\n\n在上一版全楼成果基础上，仅删除并替换明确记录的194个楼梯及平台实体，不删除整个图层。全部替换件采用闭合平面轮廓直线拉伸、两端平面封口的方法重建；折角处生成独立平面，合并共面，并关闭楼梯对象等参线显示。不是Mesh网格。保留真实踏面、踢面折边。\n57组楼梯原有位置、方向、级数、步高、梯宽保持；各原构件外包范围及体积经核对。3组原来逐级分件的特殊台阶，在轮廓拉伸封口后合并相邻实体、清理共面接缝；保留折线形状和真实踏步折边。原194件替换为162件。\n此前楼板开洞、6处降板、入口平台关系和其他建筑组件保留；本人建模及子层274对象保持不变，原图层保持。\n3F南侧西组仅保留台阶不降板；两处上下层错位保持竖直梯跑、以上层完整图形为准。\n\n原待复核事项保留：1F至2F西侧10级宽台阶按原跨层规则为480mm步高。本次仅改实体构造方式，未得到新的级数/高差确认，因此不擅自修改这项数据。完整级数步高表沿用上一版。\n\n附件含完整模型、全楼Perspective/Top截图、完整建筑透视、单梯跑近景、步高表和本说明。\n'''
(w/'更新说明.txt').write_text(text);shutil.copy2(w.parent/'south-stairs-all-20261118/楼梯级数与步高表.csv',w/'楼梯级数与步高表.csv');files=[dest,w/'更新说明.txt',w/'楼梯级数与步高表.csv']+sorted(w.glob('0[1-4]-*.png'));assert len(files)==7
zpath=w/'20261118-南方某小学-楼梯剖面拉伸重建.zip';assert not zpath.exists()
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(zpath)as z:assert z.testzip()is None
p={'path':str(zpath),'sha256':hashlib.sha256(zpath.read_bytes()).hexdigest(),'bytes':zpath.stat().st_size,'model':str(dest),'model_sha256':h,'contents':[x.name for x in files]};(w/'package.json').write_text(json.dumps(p,ensure_ascii=False,indent=2));print(json.dumps(p,ensure_ascii=False,indent=2))
