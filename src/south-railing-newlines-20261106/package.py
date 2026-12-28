from pathlib import Path
import json,zipfile,hashlib,shutil
out=Path(__file__).resolve().parent;st=json.loads((out/'build-state.json').read_text());qa=json.loads((out/'geometry-qa.json').read_text());saved=json.loads((out/'saved-model.json').read_text())
assert st['count']==1171 and qa['all_valid_solid'] and saved['source_count']==1
assert (out/'standard-surface.3dm').read_bytes()==(out.parent/'south-railing-rev1-20261106/standard-surface.3dm').read_bytes()
notes='''南方某小学栏杆｜UID160新邮件路径版
仅替换生成路径，其余沿用上一交付第一轮修改的参数与操作。
新源文件：南方某小学栏杆1.3dm，邮件UID160，原始SHA256 bbb3492927c2db3a17d37bcbb498aa370a0b1df7ab533c280d363e85733278f7。
源文件仅1条开放直线，长度35118.236216mm，XY投影35098.280748mm。保留原坐标与标高，起点Z25897.749073、终点Z24714.024671mm，不归零、不缩放。
复用上一版完全相同的已验证标准曲面文件：Loft长2000—Sweep2短300—Loft长2000—Sweep2短300，周期4600mm。标准文件字节一致性核对通过。
沿新路径随Z变化布置，竖向截面保持直立。全部长短面Join为1个开放Brep，再按垂直长向的Contour截面生成管件；等价重复截面缓存只减少计算，不改变几何和站距。
Contour全程连续站距30mm；细管R5（直径10）、顶部扶手R10（直径20），平封口。顶部长短边先连为连续曲线再Pipe。两端裁齐并封口。
1170根细管+1条连续顶部扶手=1171有效封闭实体，底部Z随源线变化误差0，Contour站距逐对30mm，两端最大残差0.000174mm，小于0.001mm模型公差。
仅在新邮件线生成，本文件不含上一版两条路径的栏杆；上一交付模型独立保留未覆盖。
源线保留且CRC未变。新过程面在默认隐藏ref::栏杆新路径-过程面；成品在AI建模::栏杆-新邮件路径。保存共1173对象=1源线+1171实体+1隐藏过程面。
Perspective/Top选中1171新实体Zoom Selected并ViewCaptureToClipboard，detail为未选中局部补图。
本次使用Rhino8原生几何接口，未用GH，无GH交付。
'''
(out/'使用说明.txt').write_text(notes,encoding='utf-8');(out/'核验报告.json').write_text(json.dumps({'geometry':qa,'saved':saved,'same_standard_as_previous':True,'standard_sha256':hashlib.sha256((out/'standard-surface.3dm').read_bytes()).hexdigest(),'paths':[{k:v for k,v in p.items() if k!='ids'} for p in st['paths']]},ensure_ascii=False,indent=2))
files=[Path(saved['path'])]+[out/n for n in ['perspective.png','top.png','detail.png','使用说明.txt','核验报告.json']];archive=out/'南方某小学-新邮件路径栏杆-完整成果.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in files:z.write(f,f.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None and len(z.namelist())==6
for n in ['使用说明.txt','核验报告.json']:shutil.copy2(out/n,Path(saved['desktop_path']).parent/('20261106-栏杆新路径-'+n))
print(json.dumps({'archive':str(archive),'bytes':archive.stat().st_size,'files':6},ensure_ascii=False))
