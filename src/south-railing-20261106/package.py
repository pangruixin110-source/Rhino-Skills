from pathlib import Path
import json,zipfile,shutil
out=Path(__file__).resolve().parent;st=json.loads((out/'build-state.json').read_text());qa=json.loads((out/'geometry-qa.json').read_text());saved=json.loads((out/'saved-model.json').read_text())
assert saved['generated']==1663 and saved['all_valid_solid'] and not qa['end_exceedance_objects']
notes='''南方某小学栏杆建模｜2026-11-06

来源：QQ邮件UID158，南方某小学栏杆制作.3dm及QQ20261106-144239.png。
仅处理示意1所指的长高差路径，右侧独立短折线保留原状；本专项未并入主体建筑模型。
标准：两侧各4条长向曲线Loft，各得1个开放曲面；用两Loft内侧短边作轨道、顶部及底部直线作截面Sweep2，三面Join成1个有效开放三面Brep。
标准段长4300mm，底部基准Z=-1160mm，以标准段外端底部的Y=-11526.764138265435作横向定位基准。
沿路径水平投影长48807.141533mm连续重复12个周期（末周期截断），3D路径长48875.007164mm。保留竖向截面直立，Z按原路径三个坡度分段线性变化，保持标准段横向起伏及相对高度。
路径从低X端到高X端的Z：-1160、-2160.767401、-2490、-3591.554864mm。原路径坐标保持不变。
Contour截面垂直于长向，截面法向沿长向；沿整段水平投影连续30mm中心距，不在4300mm周期边界重置间距。
细管半径5mm（直径10），顶部扶手半径10mm（直径20），来自原模型圆柱面实测；采用平封口，与原样本一致。
共1627根Contour细管、36段顶部扶手，均为有效封闭Brep；竖管首站内退5mm，保持完整圆截面；扶手在路径两端的竖向终止平面裁切并封口，无超长残余。
底部标高沿路径变化误差小于0.001mm，Contour中心距30mm；端部极值误差约0.000013mm。
顶部扶手按原长向分段及坡度变化处分段保留，各段独立实体，未对1663个管件做整体布尔融合。该成果为几何建模，不含额外连接焊缝或结构计算。

图层：AI建模::栏杆::竖向管-R5 / 顶部扶手-R10。
ref::栏杆过程面默认隐藏，保留原三面Join标准及沿坡度裁切后的开放过程面，可打开检查。原307个对象全部保留，几何CRC核对未变，截图临时隐藏的原对象已恢复。
Perspective/Top截图选中全部1663个新管件，分别Zoom Selected与ViewCaptureToClipboard；detail.png为未选中的局部补图。
使用Rhino8原生Loft/Sweep2/Contour/Pipe对应RhinoCommon几何接口直接建模，本次未使用Grasshopper，因此没有附加GH定义。
官方接口参考：https://developer.rhino3d.com/api/rhinocommon/type/rhino.geometry.brep/ 与 https://developer.rhino3d.com/api/rhinocommon/type/rhino.geometry.sweeptworail/
'''
(out/'使用说明.txt').write_text(notes,encoding='utf-8')
report=out/'核验报告.json';report.write_text(json.dumps({'standard':json.loads((out/'standard.json').read_text()),'geometry':qa,'saved':saved,'build':{k:v for k,v in st.items() if k not in ['ids','surface_ids','source_crc','hidden_source_ids']}},ensure_ascii=False,indent=2))
files=[Path(saved['path'])]+[out/n for n in ['perspective.png','top.png','detail.png','使用说明.txt','核验报告.json']]
zipfile_path=out/'南方某小学-20261106-栏杆建模-完整成果.zip'
with zipfile.ZipFile(zipfile_path,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(f,f.name)
with zipfile.ZipFile(zipfile_path) as z:assert z.testzip() is None and len(z.namelist())==6
for n in ['使用说明.txt','核验报告.json']:shutil.copy2(out/n,Path(saved['desktop_path']).parent/('20261106-栏杆建模-'+n))
print(json.dumps({'archive':str(zipfile_path),'bytes':zipfile_path.stat().st_size,'files':6},ensure_ascii=False))
