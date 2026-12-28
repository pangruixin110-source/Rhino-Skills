---
name: rhino-columns
description: 从CAD或既有截面在Rhino生成、替换矩形圆形及异形柱，按栋别楼层控制柱底柱顶，核验轮廓、封闭和范围外构件。用于柱建模及局部标高校正。
---

# 柱体

## Rhino 9 执行入口

Rhino 9 的文档读写、建模脚本、命令、视口、Grasshopper 与保存统一走官方 MCP。先用 `list_slots` 和 `get_context` 核对目标，后续显式传入同一 slot。需要 RhinoCommon 时用 MCP 的 `run_python` 或 `run_csharp`，以注入的文档句柄绑定目标。连接恢复与例外授权见 [Rhino 9 官方指南](../../skills/rhino9-official-guide/SKILL.md)。CAD 数据分析和离线报表可在 Rhino 外执行。


项目与交付用 `rhino-operation`，执行用 `rhino9-official-guide`；按[协作边界](../rhino-operation/references/component-coordination.md)只修改本次柱件。

- 递归读取真实柱截面及实例位置，Join后确认闭合、平面和材料区。不能把同一柱的Hatch、轮廓与块重复生成三次；圆柱保留圆，异形柱保留实际外轮廓及孔。
- 柱底/柱顶由该栋该层当前标高和连接方式确定。柱到楼面、板底或梁底是不同要求；不能固定4800，不因墙扣板厚就让柱也自动扣同一厚度。
- 沿明确世界向量挤出并Cap，检查闭合方向。重复柱只有在几何、尺寸及表达相同时共用定义，不统一缩放整栋以更改层高。
- 改层高先区分该柱仅平移还是需改变长度，保持XY和不相关截面。连续跨层柱不能作为每层独立柱盲目截断；共享定义的局部变化用新定义或实例方案保护其余柱。

核截面、方向、底顶Z、数量、重复柱位置、有效封闭、零裸边与截面积×高度体积；与板/梁接触关系按实际模型检查，不冒称已完成结构设计。旧首层4800案例仅供[历史追溯](../rhino-operation/references/ground-floor.md)，不加载其旧图层类型排除规则作为新任务要求。
