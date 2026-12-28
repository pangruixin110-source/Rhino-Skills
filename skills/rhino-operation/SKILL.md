---
name: rhino-operation
description: 统筹Rhino建筑建模项目，确定基准模型、栋别标高、修改范围和建筑部件调用，统一核验、截图、保存与已授权交付。处理多部件联动、整栋更新及接续项目；具体构件由对应技能负责。
---

# Rhino建筑建模总控

## Rhino 9 执行入口

Rhino 9 的文档读写、建模脚本、命令、视口、Grasshopper 与保存统一走官方 MCP。先用 `list_slots` 和 `get_context` 核对目标，后续显式传入同一 slot。需要 RhinoCommon 时用 MCP 的 `run_python` 或 `run_csharp`，以注入的文档句柄绑定目标。连接恢复与例外授权见 [Rhino 9 官方指南](../rhino9-official-guide/SKILL.md)。CAD 数据分析和离线报表可在 Rhino 外执行。


本技能负责项目与部件协同，软件操作由 `rhino9-official-guide` 执行。按当前任务加载需要的部件；不默认加载全部技能、套用南方某小学尺寸或重建整栋。

## 任务与共同事实

1. 按[项目清单](references/project-checklists.md)识别项目。接续任务先核用户本次指定模型与源图；用户指定邮件附件时，以该附件和哈希为唯一基准，不以助手旧版覆盖，不回填用户已删除的原构件。未指定新基准时再核最新有效完整模型；新项目按真实要求建立清单，纯技能整理/只读检查不新建建筑项目。当前指令和清单优先于日期案例。
2. 明确栋层、坐标、标高、板厚、构件表达、目标图层、保护对象及允许修改集合。先比较局部修改和重建，保留版本与原件属性基线。多构件任务读[协作边界](references/component-coordination.md)，建立一份标高表，不让各部件各算一套。
3. 涉及CAD墙、门、窗新建或替换时，先执行 [rhino-cad-preprocess](../rhino-cad-preprocess/SKILL.md)，核源层对应、共用节点取整/近正交、闭环及材料域与洞口接缝；预处理通过后再从下表选择部件。仅调整现有几何标高等不涉及 CAD 的任务跳过清线。先在内存或副本中建模核验，再统一替换。记录新旧GUID和实际完成/未改/待核项。unknown回执先按[控制故障](references/control-reliability.md)核实，不能换ID重建。
4. 用户要求按部件选择或整理成品时，读[构件分组与图层](references/assembly-groups.md)，区分Group、Join和Bake组；按每座楼梯及类别验证实际选择。
5. 统一执行[几何核验](references/geometry-validation.md)、[截图保存](references/capture-save.md)和[交付](references/delivery-conventions.md)。修改GH时同步保存/重开求解；按交付约定完成 Rhino 8 格式另存与回读、本地归档和正常退出核验。仅在当次授权渠道发送，部件技能不重复发信。

## 按建筑部件调用

| 部件 | 技能 | 职责 |
|---|---|---|
| 墙 | [rhino-walls](../rhino-walls/SKILL.md) | 墙材料域、真实门窗洞口、补墙和实体 |
| 门 | [rhino-doors](../rhino-doors/SKILL.md) | 门符号、洞口计划、门扇/门平面/门套和块 |
| 窗 | [rhino-window-openings](../rhino-window-openings/SKILL.md) | 新建/替换窗、窗块、窗台窗顶与墙洞联动 |
| 楼板 | [rhino-floor-slabs](../rhino-floor-slabs/SKILL.md) | 板边、厚度、孔洞、降板与共用板 |
| 楼梯/台阶 | [rhino-stairs](../rhino-stairs/SKILL.md) | 先分疏散/景观，再定级数、局部或跨层高差、填实/开放构造、平台和必要开洞 |
| 扶手/楼梯栏杆 | [rhino-stair-railings](../rhino-stair-railings/SKILL.md) | 轨道、扫略、原GH求解与Bake |
| 柱 | [rhino-columns](../rhino-columns/SKILL.md) | 截面、分栋柱底柱顶与柱体 |
| 吊顶/格栅 | [rhino-ceilings](../rhino-ceilings/SKILL.md) | 条带、收边、孔洞、方向与净距 |

## 组合与专项

- 查找现成 3D 模型或配景时，按[外部资源索引](references/external-context-resources.md)选择来源。工业设备、机器人、仓储与工厂道具纳入 SimReady Central 检索。静态道具优先用 共享 3D 资产库（外部可选依赖） 检索、缓存、转换和通过 MCP 导入。

- [宿舍标准层](../rhino-dormitory-modeling/SKILL.md)：独立栋标高、标准层复制与保护区的组合流程，按需调用上述部件；不是另一套墙门窗算法。
- [多层对位](references/multi-floor.md)、[CAD来源读取](references/wall-window-workflow.md)：只取本次所需方法，旧首层归零/炸块/尺寸及图层限制不推广。
- [道路场地](references/roads-slabs.md)、[景观雕塑/Block](references/landscape-blocks.md)、[图版古建](references/heritage-from-drawings.md)、[外部配景](references/external-context-resources.md)：保留成熟专项，不为分类强行塞进楼板或墙技能。幕墙点阵/渐变阵列按 `rhino9-official-guide` 的frit-glass专项处理。
- 直边封闭实体用 [rhino-planar-solids](../rhino-planar-solids/SKILL.md)，它是共用技术，不拥有部件范围或项目参数。

## 楼梯验收与复用

用户确认楼梯通过时，将范围、实际构造、所用版本和证据记录到项目清单及对应案例，保留已验收模型。接续采用包含该楼梯的最新完整模型，不能退回楼梯独立件而丢失后续建筑修订。验收范围不自动扩展到其他构件。南方某小学案例见[20261126楼梯验收](../rhino-stairs/references/cases/20261126-south-landscape-accepted.md)。通用规则分到部件/共享内核，项目尺寸仅记录在案例和项目清单。

## 维护与历史

[架构与优化建议](references/skill-architecture.md)说明当前部件入口、待优化项和旧插件版本边界；[经验索引](references/experience-index.md)、[维护规则](references/maintenance.md)、[项目索引](references/projects/index.md)按需读取。南方某小学仍以桌面项目清单为主件，[技能内项目页](references/projects/south.md)只作定位/同步快照。

已有脚本、案例和资产均保留原路径；控制、归档、截图助手仍在scripts。历史代码引用不因本次分类失效，但新任务先选当前部件入口，不从历史4800/900/650等数值起步。

## 模型体积优化

用户要求减小3dm或测试墙体/组件优化时，读[体积诊断与无损优化](references/model-size-optimization.md)。按实际保存字节比较缓存、轻量Extrusion、墙体简化与大件图块复用；测试副本不自动成为正式接续模型。
