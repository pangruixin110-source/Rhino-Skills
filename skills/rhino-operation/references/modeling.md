# 建模与核验

## 预检及图块关联

读取 CAD 导入日志、单位、公差、所有目标层、图框形状和闭合状态。中文图层名可能是 `\M+5BDA8-\M+5C7BD-\M+5D7A9`，按每个 `\M+5` 后四个十六进制字符转为两字节 GBK 后得到“建-墙-砖”。保留原 layer GUID/name；仅对解码结果做查找。

保存原始导入 `.3dm` 并从它读取 `File3dm`，以便在炸开后追溯窗块。File3dm.Objects 同时包含定义几何和场景实例；仅从 Attributes.Mode != InstanceDefinitionObject 的场景对象开始递归。嵌套变换必须累乘。

本次窗块 `WINDOW2DLIB$DYNSTYLE$00000005` 是六条线：四条外框和两条内部分格；它们在 `0` 层，父实例在“建-窗”。另一个窗层块 `fg(6)` 是多根 200 mm 分格短线，不能把整组包围盒当成一扇巨窗。识别原则是实际闭合矩形、几何和块层语义，不依赖这些名字。

对定义外框确认矩形后才能用定义坐标系的矩形角点随实例完整变换，生成实际轮廓；不能对任意旋转形状直接用世界轴包围盒替代。内部分格不作为新的独立外窗。非矩形窗要按实际轮廓适配，不能强行套本次矩形算法。

## 范围与归零

- 确保图框本身为 WorldXY 封闭曲线。多个候选时先用图纸内容判断，无法确定才问用户。
- 边界相交对象不整件处理。矩形图框可用全部包围盒角点包含测试（保守筛选）；非凸图框使用 PlanarClosedCurveRelationship/CurveCurve 相交及曲线包含检查。
- 实体外的二维点/线使用 Transform.PlanarProjection(Plane.WorldXY)，保留 XY，逐项验证变换成功。
- 在范围内递归炸块（如 rs.ExplodeBlockInstance(id,True)），检查返回值和剩余实例；框外块允许保留，单独报告。

## 墙

对范围内墙层曲线调用 Curve.JoinCurves(curves,tolerance)。按新组合各自的源线匹配属性，尤其颜色、线型、材质、组；不要无条件把第一个源对象的全部属性复制给所有墙。所有生成墙物件仍归该墙层。

Surface.CreateExtrusion(curve, Vector3d(0,0,H)).ToBrep() 明确世界 +Z；闭合轮廓调用 CapPlanarHoles(tol)，只有实际 IsSolid 才报告实体。开口墙线仍可拉成曲面，无须为了封闭擅自补线。

先验证新几何后再用组合轮廓替换原散线。不要删掉不在范围内的线。

## 窗

设 H 为墙高，s 为窗台高，t 为窗上实体高。须满足 H>s+t 且 s、t 均正。

1. 用每窗实际四条外边连接成闭合轮廓 c，验证平面、闭合和矩形正交。
2. 找相对两条短边（不是任意两条最短边，正方形可选任意对边），连接各自中点为 l1。
3. `Surface.CreateExtrusion(l1, Vector3d(0,0,H-s-t))`，移到 Z=s；用途记为 surface_windows。
4. 对 c 用世界 +Z 分别拉 s 和 t，封口；下实体放 Z=0，上实体放 Z=H-t。
5. 保留 c、l1 在 Z=0。新外框、线、面、实体均使用窗来源层和属性。

不要直接假定 Extrusion.Create(c,positive_height,True) 沿世界正 Z：其结果受轮廓平面朝向影响。本次有 27 扇窗的两个实体沿负 Z 生成，读包围盒发现后平移修复。新实现应直接用世界 +Z 向量避免该问题。

## 必须读回的结果

- 目标源点线 Z_min=Z_max=0（数值误差不超过模型容差）；单位 mm，尺度依据明确。
- 墙 bbox Z=0..H，闭合实体/开口曲面数量分别统计。
- 窗面 bbox Z=s..H-t；下实体 0..s；上实体 H-t..H；两种实体都 IsSolid 且 IsValid。
- 所有生成物件 XY 均在图框内，归来源 layer GUID，图层属性快照完全一致。
- 范围内无剩余可炸实例；框外对象及层不改动。
- 写入文件后再读 File3dm，排除定义对象后核验场景数量、生成用途数和单位。

## 已验收案例（仅作回归依据）

2026-10-26 南方某小学：源 CAD 2510 个场景物件；范围内炸开 291 个顶层块，归零 262 个源点线；1128 条墙曲线组合成 113 条，84 个封闭墙实体和 29 个开口墙曲面；64 扇窗。H=4800、s=900、t=650。生成 546 个物件（含组合墙轮廓、窗轮廓和 l1），其中审阅选中的曲面/实体 305 个。最终文件含 10472 个场景物件，框外剩余 3 个块。参数、数量、ID不能复用于其它图纸。

## 几何助手调用

在 Rhino Python 请求中加载，不在普通 Python 中 import Rhino：

```python
from pathlib import Path
ns = {}
helper = '/absolute/skill-dir/scripts/rhino_geometry.py'
exec(compile(Path(helper).read_text(), helper, 'exec'), ns)
# outline 是已核实的单窗实际闭合矩形曲线。
parts = ns['window_geometry'](outline, H, sill, head, doc.ModelAbsoluteTolerance)
# parts 仅包含内存几何；用来源 ObjectAttributes 副本分别添加到来源图层。
# 检查 attrs.Mode 不为 InstanceDefinitionObject，并记录 run_id、role、source_id。
```

`ns['self_test']()` 可无文档修改地验证两种轮廓方向、旋转矩形、正 Z 区间、实体封闭、非矩形拒绝与 GBK 解码。2026-10-26 已在 Rhino 8.35 执行，6 项通过。

在已核验的 Rhino 9 slot 上用官方 MCP 的 `run_python` 提交任务脚本。脚本用注入的 `__rhino_doc__`，先核对文档路径或运行时序号，再执行写入。模型写好后通过同一 slot 回读几何、数量和文件格式，保存 MCP 回执。MCP 不可用时按 Rhino 9 官方指南恢复连接。
