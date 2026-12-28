from pathlib import Path
import json,hashlib,shutil,html
r=Path('.//artifacts/south-skp-analysis-20261112');s=json.load(open(r/'analysis-summary.json'));rows=json.load(open(r/'relationships.json'));s['sample_distance_extrema_mm']=[min(x['min_sample_surface_distance_mm'] for x in rows),max(x['min_sample_surface_distance_mm'] for x in rows)];(r/'analysis-summary.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
text='''# 南方某小学：立面与主体关联分析

2026-11-12 · 来源为邮箱UID163的两份20261110 SKP。本次为独立分析分支，不改动原SKP，不替换既有多层建模或栏杆模型。

## 结论

两份模型可以按原坐标直接叠合。找到217个误差≤0.01mm的同位顶点，分布跨越多个位置和高度，其中3个锚点不共线；保留原始坐标、比例和标高，未应用配准移动。此证据支持共用坐标系，不表示所有设计构件完全一致。

主体的site标签所在祖先分支及其全部后代已排除，原本隐藏的分支也未进入可见几何比较。主体只提取与立面直接几何包围盒相距≤3000mm的候选实例。该选择按部件整体提取，部分大型构件因此延伸到立面之外；分析图中仍看到的平台不代表site标签被重新打开。

立面整体围绕主体楼层边缘、开口及竖向部位布置。可以定位局部贴合、邻近和外挑关系，但单凭两份几何不能推定锚固方式、节点构造或支承是否合格。

## 实体读取

采用Rhino8内置的官方SketchUp C API，直接读取SKP22源文件，保留组/组件层级、实例变换、标签、材料名称及来源路径；官方网格化提取三角形后统一由英寸×25.4转换为mm。无需重建建筑，也未将所有网格盲目转为Brep。

- 立面：2011个层级实例记录，其中1640个可见的“直接含面几何实例”，复用79份直接几何定义；展开实例后44736个三角形。容器与子实例不能相加当作独立建筑构件总数。
- 主体：先读取层级边界，选择30021个附近直接几何实例，复用2767份几何定义；展开后3333075个三角形。未遍历site的几何细节。
- 立面直接几何按0.0001mm坐标焊接后，1504份实例闭合，136份含边界或非流形边。该统计只描述每个实例的直接面，不代表完整复合组的实体性，也不自动补面。
- Rhino成果为保留组件复用的Mesh实例分析模型，31661个实例、2846个定义。不是本轮重新生成的封闭Brep建筑模型。材料以分析颜色替代显示，原材料名称记录于清单/元数据，未复现全部贴图。

## 距离分组与接合

对1640个立面直接几何实例做实际表面采样，共61627点。每点对主体实际三角形求最近点，非包围盒距离。初检后对间隔较大的495个实例增加边线和三角形中心采样，避免只看端点漏掉中部接触。

| 分组（每实例最小采样点面距） | 数量 | Rhino配色 |
|---|---:|---|
| ≤1mm |1093|绿|
| >1至50mm |142|蓝|
| >50至200mm |79|黄|
| >200mm |326|红|

这里的“最小采样点面距”是有限样本的上界估计，不能当作完整网格之间的最小净距；绿色只证明某个采样位置邻近，不证明整件正确连接，红色也不能直接认定悬空。未做完整碰撞/支承审查。

典型剖面来自实际三角形与竖直剖切平面的交线，橙色为目标立面构件，灰色为附近主体；世界坐标及剖面方向见section-cases.json。

1. ID161，源定义“右框#H#2”：采样点与主体相差12.89mm，主要体现细小竖向/侧向差。需结合节点允许间隙判断，不直接吸附修改。
2. ID756，源定义“组件#41”：细长竖向构件的采样点距主体面约760mm；剖面显示外置构件与主体退距关系。建议优先核对这里是否本来就设计外挑、是否另有未提供的连接件。
3. ID1793，源定义“组件#54”：长条形水平构件中部与主体接触，距离约0.00003mm。初步稀疏采样曾测到900mm，补采样后找到实际接触，说明不能只凭端点判定脱开。

完整实例路径、最近主体来源和距离向量见CSV。名称为源文件自动名称，不能单靠“组件#”推断门窗梁柱用途。

## 成果及复核范围

- 01整体透视、02顶视：灰色主体与彩色立面叠合；03立面单独；04典型接合剖面。
- 立面完整层级清单.csv：含祖先容器和可见性；立面构件清单.csv：直接几何/拓扑；立面与主体对应表.csv：采样距离及来源。
- 独立3dm保留世界坐标与组件定义，按采样距离分层，主体参考层可单独关闭。使用Zoom Selected及ViewCaptureToClipboard生成截图，清晰图已取消选中高亮。
- 距离原语的已知三角形测试通过；模型另存后重读对象数、定义数和mm单位。源文件SHA256应与下载记录一致。
- 本次未修改原建筑设计，未推定连接件，未发送邮件。后续如需改节点，应先确定具体构件、连接方式及允许间隙。
'''
(r/'分析报告.md').write_text(text,encoding='utf-8')
# Self-contained images improve portability of the report.
import base64
imgs=['01-整体对应-透视.png','02-整体对应-顶视.png','03-立面单独.png','04-典型接合剖面.png']
page='<html lang="zh"><meta charset="utf-8"><title>南方某小学立面关联分析</title><style>body{font:16px/1.75 system-ui;max-width:1200px;margin:40px auto;padding:0 24px;color:#25313c}img{width:100%;border:1px solid #ddd}pre{white-space:pre-wrap;font:inherit}h1{font-size:28px}</style><h1>南方某小学 · 立面与主体关联分析</h1>'
for name in imgs:page+='<h2>'+html.escape(name[3:-4])+'</h2><img src="data:image/png;base64,'+base64.b64encode((r/name).read_bytes()).decode()+'">'
page+='<h2>分析说明</h2><pre>'+html.escape(text)+'</pre></html>'
(r/'分析报告.html').write_text(page,encoding='utf-8')
