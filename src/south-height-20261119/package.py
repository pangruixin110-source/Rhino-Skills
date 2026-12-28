from pathlib import Path
import json,hashlib,shutil,zipfile,csv
w=Path(__file__).resolve().parent;j=json.loads((w/'build-report.json').read_text());q=json.loads((w/'qa-report.json').read_text());assert q['passed'];src=Path(j['path']);dest=Path.home()/'Desktop/rhino建模文件/南方某小学'/src.name;h=hashlib.sha256(src.read_bytes()).hexdigest();assert not dest.exists()or hashlib.sha256(dest.read_bytes()).hexdigest()==h;shutil.copy2(src,dest);assert hashlib.sha256(dest.read_bytes()).hexdigest()==h
with(w/'层高与标高对照.csv').open('w',encoding='utf-8-sig',newline='')as f:
 wr=csv.writer(f);wr.writerow(['楼层','旧楼面标高mm','新楼面标高mm','新层高mm','平移量mm'])
 for fl,z in j['new_z'].items():wr.writerow([fl,j['old_z'][fl],z,j['heights'].get(fl,''),z-j['old_z'][fl]])
oldtable=w.parent/'south-stairs-rebuild-20261118/楼梯级数与步高表.csv'
with oldtable.open(encoding='utf-8-sig')as f:rows=list(csv.reader(f))
for row in rows[1:]:
 lo,hi=row[1],row[2]
 if lo in j['new_z']and hi in j['new_z']and lo!=hi:
  height=j['new_z'][hi]-j['new_z'][lo];row[4]=str(round(height/int(row[3]),6));row[5]=str(height)
with(w/'楼梯级数与步高表.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(rows)
(w/'更新说明.txt').write_text('''南方某小学｜地上层高23500及楼梯修正\n2026-11-19，Rhino9原生运算，保存Rhino8格式3dm可在Rhino8/9打开，单位mm、公差0.01mm。\n\n以11月18日全楼楼梯剖面拉伸重建第2次修改版为基准，未使用旧SU模型。只修正有误的AI构件及楼梯；本人建模及全部子层274对象不变，原21图层属性不变。\n\n新标准：1F层高4800、2F3800、3F至5F各3800、6F3500，总高23500。楼面标高B1 -8300、GF -4500、1F 0、2F4800、3F8600、4F12400、5F16200、6F20000、RF23500。本次同时适用于AI教学楼和宿舍地上构件；此前宿舍3600标准由本次用户新要求取代。\n\n受影响的墙体按原CAD分段轮廓重建，门净高2200、窗台0/900、窗顶650梁及300楼板规则保持。上层门与板平移，柱按本层层高校正。检查发现早期AI栏杆/部分柱残留旧宿舍标高，也按其所属楼层校正，栏杆保持1200高。楼板厚200+100及全部既有洞口、降板保留。\n跨层楼梯保持原级数和XY定位，依新层高重算步高；保留300梯板/平台厚度，平面侧封口与无等参线表达。本层台阶150步高和此前3F只建台阶不降板的决定保持。\n\n核验：970个已有构件调整、123旧墙替换123新墙；其余1622对象不变。检查378柱、437栏杆、324门、216窗、64板对象及47组跨层楼梯端点，1231墙体/洞口采样通过。本人建模274对象未改。楼面RF23500已由实际板几何验证。\n原待复核1F到2F西侧10级宽台阶的480mm步高保持，本次未改变该层4800高差。\n\nRhino9首次读取桌面文件触发系统桌面访问阻塞，改用经SHA256核对的工作区副本解决；源文件没有改动。本版与桌面归档字节一致。\n''')
files=[dest,w/'更新说明.txt',w/'层高与标高对照.csv',w/'楼梯级数与步高表.csv']+sorted(w.glob('0[1-3]-*.png'));zpath=w/'20261119-南方某小学-层高23500及楼梯修正.zip';assert not zpath.exists()
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(zpath)as z:assert z.testzip()is None
p={'path':str(zpath),'sha256':hashlib.sha256(zpath.read_bytes()).hexdigest(),'bytes':zpath.stat().st_size,'model':str(dest),'model_sha256':h,'contents':[x.name for x in files]};(w/'package.json').write_text(json.dumps(p,ensure_ascii=False,indent=2));print(json.dumps(p,ensure_ascii=False,indent=2))
