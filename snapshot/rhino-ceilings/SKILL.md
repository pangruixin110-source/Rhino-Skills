---
name: rhino-ceilings
description: 根据CAD或SKP平面在Rhino生成吊顶、铝方通格栅与收边，区分净距和中心距、保留孔洞并处理旋转裁切。用于吊顶和格栅的新建或替换。
---

# 吊顶与格栅

## Rhino 9 执行入口

Rhino 9 的文档读写、建模脚本、命令、视口、Grasshopper 与保存统一走官方 MCP。先用 `list_slots` 和 `get_context` 核对目标，后续显式传入同一 slot。需要 RhinoCommon 时用 MCP 的 `run_python` 或 `run_csharp`，以注入的文档句柄绑定目标。连接恢复与例外授权见 [Rhino 9 官方指南](../../skills/rhino9-official-guide/SKILL.md)。CAD 数据分析和离线报表可在 Rhino 外执行。


执行用 `rhino9-official-guide`，项目和交付用 `rhino-operation`。只处理本次吊顶/格栅，保留建筑主体、源网格和未授权构件。

- 确认实际边界、内洞、方向、底/顶标高、条宽高、净距或中心距，以及体量还是薄壁型材表达；净距不能直接当阵列中心距。
- SKP可能只有Mesh，先核其共面性、单位和轮廓。裸边环按包含关系区分外环、洞和岛，不能仅挤最大外环。局部平面计算后还原位置，不把已有模型归零。
- 收边在原区域内部生成；洞边向材料侧扩张。先裁整个格栅宽条再挤出，不能只裁中心线而让斜边越界。保留所有独立片段和真实圆弧。
- 两方向同底Z可发生体量相交；半榫、开槽、错层或制造节点须有当前依据，不通过擅自错层破坏底面齐平。

详细流程与现有无文档副作用助手见[吊顶方法](../rhino-operation/references/ceiling-grilles.md)及[ceiling_plan.py](../rhino-operation/scripts/ceiling_plan.py)。历史30×90、100净距等只作案例。斜平面需显式平面变换，脚本的水平直边限制不等于允许折线化任意曲线。

核真实尺寸、间距定义、方向、边界内覆盖、收边与格栅关系、内洞保留、实体闭合及源对象保护；密集选中图以外补未选中近景。保存重读与交付统一由总控执行。
