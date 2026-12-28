from pathlib import Path
import json,hashlib,shutil
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');p=Path('.//南方某小学');saved=json.load(open(r/'saved-verification.json'));saved['sha256']=hashlib.sha256(Path(saved['path']).read_bytes()).hexdigest();assert hashlib.sha256((p/'20261112-多层立面建模-第1次修改.3dm').read_bytes()).hexdigest()=='41354a0a46bfbd2bbada0bfd8e0c4bdcf2cc47b78f023bb25f1e5af682092683';(r/'saved-verification.json').write_text(json.dumps(saved,ensure_ascii=False,indent=2),encoding='utf-8')
text='''# 南方某小学 · 立面板边与颜色修正（第二版）

用户纠正：立面使用独立统一颜色，须从现有Rhino楼板真实边缘向内控制，不能照搬SU外挑关系而超出板边。第二版在第一版增量修正，原第一版文件及其建模脚本保留；本规则优先于第一版“保留参考外挑”的做法。

## 修正

- AI建模::立面及其全部子图层统一橙棕色RGB(190,105,65)。立面对象改ColorFromLayer，块定义内部ColorFromParent，取消逐物件SU颜色覆盖。主体原层色不变。
- 从现有楼板上表面提取22个板对象、36个闭合环，按栋和标高合并；保留外轮廓、凹口、中庭和内洞。折线直接使用，非折线按0.01mm公差离散。禁止以楼板外包矩形代替真实区域。
- 高件按实际楼层分段，薄水平饰带关联最近的楼板标高；板边向内控制厚度。优先沿立面法向内移，禁止为了保留越出板端的格栅而沿切向挤在一起。板端和轮廓之外的余量裁掉。个别截面仅能保留板内部分；跨层退台处按各层分别收口，不改楼板。
- 1640个原立面实例中749个几何保留、891个局部替换/裁切，最终2101个立面对象，数量增加来自按层与轮廓分段。记录原GUID、源SU索引、板标高和移动向量；所有旧代码及原版模型独立保留。
- 原生Boolean/开放面Split失败或留下板外部分时，用三角面与楼板竖向域逐面裁切回退。原封闭构件保留闭合性；简单等高棱柱按裁后平面重挤出，复杂切面补盖并修正T接点。一个边接触的复合屋面构件拆为两个闭合流形网格，保留曲面轮廓，未把变高构件统一拉成等高体。原参考中的开放面继续按面表达。

## 核验

- 对实际成果重新网格化、按楼层检查全部投影，而非仅检查包围盒或重用计划数据。共2101个对象、2122次楼板区域检查；0.01mm容差以外的越界面积为0，最大原始顶点残差0.0085266mm。三角面投影包含内部区域，因此不仅检查角点，也检查跨凹口和跨洞。
- 所有成果几何有效；1683个闭合对象、418个开放面片，后者包含参考开放面按楼层/轮廓拆分的结果。不把开放面称为实体。
- 保存后File3dm重读112194个场景对象，779个全部组件定义（保留未用的原定义，不强制清理）。原建筑110093对象几何CRC和原层未变；2101个立面GUID/CRC/ColorFromLayer及目标层回读通过。单位mm、公差0.01，REF::text关闭。
- 第一版文件SHA未变，第二版SHA见saved-verification.json。未改主体墙、柱、板、门窗或标高；未使用GH。
- 05/06为真实选中2101个立面对象后的Zoom Selected / ViewCaptureToClipboard；07/08清晰整体、09反向、10宿舍局部。未自动发送本版邮件。

后续规则：新增或修改立面必须以当前Rhino分栋、分层的真实楼板边界验收；SU实例之间接触、或柱网整体对齐，不能代替板边与内洞核验。先保存前后几何/层基线，再改明确范围。平移不得把相邻格栅堆叠在板端。
'''
(r/'板边修正说明.md').write_text(text,encoding='utf-8');dest=p/'20261112-多层立面建模-第2次修改';dest.mkdir(exist_ok=True)
for name in ['板边修正说明.md','saved-verification.json','footprint-summary.json','footprint-checks.json','edge-plan-summary.json','last-fallback-checks.json']:
 shutil.copy2(r/name,dest/name)
for image in r.glob('*.png'):shutil.copy2(image,dest/image.name)
c=p/'南方某小学-建模清单.md';s=c.read_text();oldline=next(line for line in s.splitlines() if line.startswith('- 当前带立面接续基准：'));s=s.replace(oldline,'- 当前带立面接续基准：[20261112-多层立面建模-第2次修改.3dm](<'+saved['path']+'>)。在第一版上按真实楼板边缘内移、裁切立面并统一橙棕色；原主体不变。SHA256 `'+saved['sha256']+'`。第一版保留为历史，后续以本版为基准。',1);s+='''

## 2026-11-12 立面第二版：用户板边与颜色纠正

- 立面必须采用独立统一图层颜色；本版AI建模::立面及子层RGB190/105/65，全部对象ColorFromLayer，取消SU原逐物件覆盖。
- 所有后续立面从当前Rhino真实板边向内控制；按栋、层真实外轮廓和洞口裁切。参考SU外挑/相邻件接触不能替代板边验收，此条覆盖第一版的外挑保留原则。板端多余格栅裁掉，不沿切向挤堆。
- 第一版1640实例中749几何保留，891替换/裁切，分段后2101对象。22板对象36环，2122次实际成果区域检查；0.01mm外越界面积0，最大残差0.0085266mm；原建筑110093对象CRC/原层不变。
- 第二版224236687 bytes；详情、SHA和图见20261112-多层立面建模-第2次修改目录。原第一版保留，未从零重建，未更改原墙柱板门窗、标高与图层色；未用GH、未自动发邮件。
- 原生布尔有效或开放面Split返回值不足以证明裁掉板外部分，必须回读实际面投影。复杂回退补盖保持原闭合件闭合，原参考开放面不冒称实体。脚本和失败修复依据保留工作区，旧成功代码不删除。
''';c.write_text(s,encoding='utf-8');print(json.dumps({'path':saved['path'],'sha256':saved['sha256']},ensure_ascii=True))
