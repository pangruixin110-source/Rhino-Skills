from pathlib import Path
import json,hashlib,shutil,zipfile,csv
w=Path(__file__).resolve().parent;J=json.loads((w/'build-report.json').read_text());Q=json.loads((w/'qa-report.json').read_text());P=json.loads((w/'plan.json').read_text());assert Q['passed'];project=Path.home()/'Desktop/rhino建模文件/南方某小学';src=Path(J['full']);dest=project/src.name;h=hashlib.sha256(src.read_bytes()).hexdigest();assert not dest.exists()or hashlib.sha256(dest.read_bytes()).hexdigest()==h;shutil.copy2(src,dest)
with(w/'逐层窗台窗顶标高表.csv').open('w',encoding='utf-8-sig',newline='')as out:
 wr=csv.writer(out);wr.writerow(['栋别','楼层','本层楼面mm','上层楼面mm','窗底mm','窗顶mm','窗高mm','规则'])
 for fl,hh in P['heights'].items():
  z=P['floor_z'][fl];bottom=z+(0 if fl=='1F'else 900);top=z+hh-830;wr.writerow(['教学楼',fl,z,z+hh,bottom,top,top-bottom,'首层落地，其余本层+900；窗顶上层-830'])
 for fl,z in [('3F',8600),('4F',12200),('5F',15800),('6F',19400)]:wr.writerow(['宿舍',fl,z,z+3600,z+1200,z+2400,1200,'用户确认保留专用窗台1200，窗高1200'])
(w/'窗户及窗洞修改说明.txt').write_text('''南方某小学｜窗户与窗洞按楼层相对标高校正
2026-11-25

基于20261123-宿舍图层墙体及推拉门修正-第3次修改完整模型。
用户确认：保留首层落地窗，以及宿舍窗台1200/窗高1200的专用尺寸，其余采用统一新规则。

教学楼窗底=本层楼板标高+900mm；1F落地窗底=本层标高。
教学楼窗顶=上一层楼板标高-830mm，不额外重复扣除300楼板厚。
旧窗顶为上一层-950，本次所有312教学楼窗顶上调120mm，对应墙洞同步上调；XY位置、首层落地、其他900窗台均保持。教学楼沿用已确认的RF23500及现有分层标高；宿舍保持独立标高与专用窗尺寸。

只替换涉及窗头的墙域与变换窗实例，不修改共享窗图块定义。门、楼板、楼梯、扶手栏杆、阳台推拉门、本人建模、宿舍全部几何及原图层属性保持。无窗头变化的墙段保留。

使用相同已验证CAD材料区域生成平面外壳、差分封盖并合并共面。两处含密集圆弧近似折线的GF墙段，按诊断使用更细工作公差避免共面合并改变轮廓；最终仍核对原材料及空洞和体积。真实分离的窗台和窗上墙按材料连通关系保留，不强行连为一体。

完整模型以Rhino8文件格式保存（实际执行Rhino9.1）；GH本次未变。随附Perspective/Top及局部审阅截图、逐层标高表和验收报告。文件已按日期保存桌面项目目录，并正常关闭Rhino。
''')
shots=sorted((w/'最终截图').glob('*.png'));assert len(shots)>=4;files=[dest,w/'逐层窗台窗顶标高表.csv',w/'窗户及窗洞修改说明.txt',w/'qa-report.json']+shots;archive=w/'20261125-南方某小学-窗户窗洞相对标高校正.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(archive)as z:assert z.testzip()is None
report={'path':str(archive),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'model':str(dest),'model_sha256':h,'files':[p.name for p in files]};(w/'package.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
