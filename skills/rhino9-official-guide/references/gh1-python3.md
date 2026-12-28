# Rhino 9 中的 GH1 Python 3 迁移

以下为 Rhino 8 项目验证记录。用于 Rhino 9 时重新发现组件、核对端口和运行时行为，并保存重开求解。

## 何时采用
新建 Rhino 8 的 GH Python 定义，或用户反馈旧 Python 组件无法打开时，使用本机组件库中的 **Python 3 Script**。不要把外部 Python 3 控制脚本和 GH 文件内部的 Python 组件混为一谈，也不因旧 GhPython 在当前机器可求解就声称用户端兼容。

先用官方 MCP 的 `g1_search_components` 发现并核对实际类型；本次 Rhino 8.36 实测原生类型为 `RhinoCodePluginGH.Components.Python3Component`，类型 GUID 为 `719467e6-7cf5-4848-99b0-c5dd57e5442c`。旧 `GhPython.Component.ZuiPythonComponent` 不是同一类型。GUID 是已验证参考，仍需本机发现；不要猜测实例 GUID。

## SDK 方式配置（通过 MCP 的 run_python）
本次本机反射与实测确认：

- 用原生组件的 `CreateParameter(GH_ParameterSide.Input, index)` 创建输入，再注册到 `Params`；不要把旧 `Param_ScriptVariable` 类型直接套到新组件。
- `SetSource(source)` 嵌入代码，`TryGetSource()` 可检查；代码应随 GH 文件保存，不依赖任务临时脚本路径。Script-Mode 中输入由变量名访问，给输出变量（例如 a）赋值。
- 曲线输入明确设 List access 和 Curve Type Hint。实测 `param.TypeHints.Select(clr.GetClrType(Rhino.Geometry.Curve))` 可设置提示。默认 ghdoc Object hint 可能传入 `System.Guid`，直接调用 TryGetPolyline 会失败。
- 需要 rhinoscriptsyntax 时，ghdoc Object 的 Guid 与代理文档机制是官方支持的；不要为消除 Guid 错误而擅自烘焙到用户 Rhino 文档。
- 本次 Script-Mode 使用 `MarshInputs=True`、`MarshOutputs=True`；返回普通曲线列表可供原生 Boundary Surfaces 使用。属性含义和可写性以本机反射为准；不要把某次 flags 当所有脚本的固定配置。
- 修改输入后更新 Params、使组件过期并在目标文档中求解；检查每组件 Error/Warning 和输出类型、树结构、数量。整数类滑块设整数精度；尺寸及比率按任务限制。

这些是授权 SDK 脚本的用法，不是新增 MCP action；远程 Python 未开放时遵循现有工具契约，不绕过开关。

## 文件验收
1. 保存 .gh 到新路径，检查实际保存返回值、文件存在与长度。按用户需要可同时导出 .ghx；XML 格式不会自动修复组件依赖。
2. 使用 GH_DocumentIO.Open 或 gh_open **重读保存文件**，通过 MCP 在目标会话开启该定义求解，核对实际组件类型、完整连线、内置边界、脚本和输出。
3. 改一个关键滑块，验证真实几何尺寸随之变化，恢复默认值并再次求解。仅比较数量无法证明尺寸控制有效。
4. 用隔离重读文档或独立会话测试。序列化重读可能保留 DocumentID 和组件 InstanceGuid；不要在旧定义仍打开时把同 ID 副本混入 DocumentServer，再按 ID 删除“旧文档”。本次此做法造成对象查找失败；改为不注册服务器的隔离重读成功。
5. 保存的 GH 保留用户需要的最终曲面预览；临时隐藏预览供截图，不应把整个定义保存成用户无法看到输出的状态。已烘焙成果不会随滑块自动更新，交付说明需告知隐藏/替换旧烘焙以免叠显。
6. 只报告实际验证过的 Rhino 版本/平台及文件格式。本次验证 .gh 在 Mac Rhino 8.36 重读并求解；.ghx 已导出，未单独重开验证，也未测试 Windows/其它 Rhino 小版本。

## 官方依据
[Grasshopper Scripting: Python](https://developer.rhino3d.com/guides/scripting/scripting-gh-python/)：原生 Python 3 Script、Script-Mode、输入 access、Type Hints、Guid 代理文档及数据 marshalling。官方页面可能更新到新版本；本机 Rhino 8 API 反射及实际求解是最终核验。
