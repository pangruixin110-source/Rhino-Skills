---
name: rhino9-official-guide
description: Codex 的默认 Rhino 9 操作与自动化入口。用于本机建模命令、RhinoCode、RhinoCommon、官方 RhinoMCP、Grasshopper 1 与 2，以及几何验收。建筑项目配合 rhino-operation。
---

# Rhino 9 操作与自动化

默认使用 /Applications/Rhino 9.app。每次发现真实实例，核对主版本、活动文档序号、单位、公差、当前命令、选择与图层。旧 Rhino 8 专用技能已退役。用户明确指定 Rhino 8 时才考虑旧环境；Rhino 9 连接失败时先诊断目标实例。

## 手机／网页与本机的入口

手机或网页通过已连接的 `rhino-grasshopper-control` MCP 工具先 discover/inspect。实际运行版本由回读确定；用户明确指定Rhino8时核该环境，不能只保存8格式代替。Mac 本机 Codex 使用下节的官方 RhinoMCP。

远程动作仅用服务已开放的能力；若Python执行被禁用，不借宏或其它通道绕过，不能声称本机共享Python质检已在云端执行。可用本机受控执行器时按实际文档绑定调用，原件写入范围与授权保持。

## 在 Codex 中执行

- 本机 Rhino 9 的读取、建模、运行脚本、视口、Grasshopper 和保存统一通过 McNeel 官方 `mcp__rhino9` 工具。先 `list_slots`，已有目标先读 `get_context` 并核对目标文件路径、版本与模型范围。需要新会话且没有合适的 slot 时用 `spawn_slot(version=9)`；空列表仅表示当前没有已连接会话。
- 所有后续调用显式传入验证过的 slot。通过 MCP 的 `run_python` 或 `run_csharp` 使用 RhinoCommon，将 `__rhino_doc__` 作为目标文档，并在写入开始前核对路径或运行时序号。命令用英文前缀、完整选项和明确对象。见[入口与故障处理](references/connections.md)、[命令速查](references/commands.md)和[执行与核验](references/execution.md)。
- MCP 连接失败时先恢复 MCP 并重查目标。无法连接或工具能力不足时，报告具体障碍；切换到非 MCP 的 Rhino 控制入口须用户明确授权。现有 RhinoCode 适配器仅用于获授权的例外和维护既有连接。手机或网页继续通过已连接的 Rhino MCP 工具操作。
- DWG 先读[专用导入流程](references/execution.md#通过-mcp-导入-dwg)。在隔离文档里显式传入 DWG 选项，回读文件和单位后再按图框建模。
- 任务失败或超时时先查同一 request_id 的回执及模型实际状态；保留已有串行锁和防重复烘焙语义。

## 按任务选 Rhino 9 功能

- 局部立面、墙厚调整优先评估新版 PushPull。自由曲面补接优先评估新版 Patch，验收裸边、偏差和所需连续性。重复构件可评估新版 ArrayCrv；按净距、起止位置和朝向验收。
- 建筑出图考虑新版剖面样式、非矩形详图和布局另存 DWG；检查比例、裁剪范围、线型和图层。
- 既有 .gh 首先使用 Rhino 9 中的 GH1。模型适合参数化出图或手动调参时考虑 GH1 新增剖切、填充或视口控件。新任务确需循环、元数据或并行求解时优先评估 GH2；GH1 和 GH2 分别使用官方 MCP 的 `g1_*` 和 `g2_*` 工具。见[引擎与验收](references/grasshopper.md)。
- 先用代表性副本核对新版命令在本机的提示和输出。复杂墙洞、楼板和格栅按 rhino-operation 的成熟几何流程验收，选择最能满足尺寸与拓扑要求的功能。[官方新增功能](https://www.rhino3d.com/9/new/)

建模后读回关键尺寸、对象数量、类型和有效性。实体补查闭合和体积，曲面按要求检查裸边或连续性。使用 GH 时把最终定义（GH1 为 .gh，GH2 为 .ghz）与 .3dm 按同一版参数另存并重读；只使用 Rhino 时保存模型。更多参见[官方来源](references/sources.md)与[精确建模基础](references/basics.md)。

楼梯插件的原生执行、CAD适配和开放构造分别记录，见[执行与核验](references/execution.md#楼梯插件输出与实际构造)及`rhino-stairs`，不将插件默认封闭母体直接交作开放台阶。

## 迁移旧定义与项目经验

- 原生 Python 3 组件依赖类型提示与输入 access，见 [GH1 Python 3](references/gh1-python3.md)。
- 中洲玻璃等阵列项目见[密排与边界核验](references/frit-glass.md)，既有尺寸只用于对应项目。
- 重开、替换烘焙和双文件交付见[状态与交付核验](references/model-delivery.md)。

## 小体积保存与几何表达

模型过大、SaveSmall、Brep转轻量Extrusion或重复构件Block测试，读[体积优化与验收](../rhino-operation/references/model-size-optimization.md)。按实际文件格式标注兼容性；减少缓存不等于降低精确几何质量，图块化也不保证比轻量挤出更小。
