# 宏、脚本与验收

官方：[命令宏](https://developer.rhino3d.com/en/guides/general/creating-command-macros/)。

## 命令宏

- 英文命令与英文选项加 `_`，避免随界面语言变化。支持命令行模式的命令可加 `-` 避免弹框；不是所有命令都具有相同的无界面版本。
- `_Enter` 结束一个提示阶段；空格也能分隔输入。文件路径有空格时加双引号。宏必须覆盖选择、数值、选项和退出各阶段。
- `!` 会取消进行中的命令，仅确认可中断时使用；`_Pause` 是等待人工输入，不适合声称无人值守完成的宏。
- 先在目标版本命令行逐步确认提示，再组合短宏。官方网页选项或教程可能早于本机版本，实际提示与本机帮助用于核对差异。

只改变视图的示例（需要已有有效选择）：

```text
_Zoom _Selected
```

不要在现有模型用 SelAll 代替目标选择。涉及文件和对象的操作，通过接口限定文档及对象 GUID；不知道参数时不要生成假装可直接执行的长宏。

## 何时用 API

- 单个明确命令：原生命令／宏。
- 批量几何、精确坐标或需要结构化验收：RhinoCommon／当前版本官方脚本入口。Mac 上不采用 Windows 专用 COM 自动化。
- 离线 .3dm 读写可以使用 rhino3dm；它不等于在桌面 Rhino 执行命令，也不提供 GH 求解会话。
- 本机 Rhino 9 CLI 路径：`/Applications/Rhino 9.app/Contents/Resources/bin/rhinocode`。先查看其帮助并发现实例；不要据路径存在就断言脚本服务已启用。
- 调用本技能随附适配器时读取 [调用契约](control-api.md)，不臆造 action、端口或 GUID。超时后先核查原请求与实际文档，不直接重发产生重复对象。

## 操作记录与读回

记录目标版本、文档、单位／公差、输入 GUID、输出 GUID 和保存路径。验收至少覆盖：

1. 输入是否被意外删除、移动、缩放、炸块或改层。
2. 输出的类型、数量、包围盒、关键尺寸是否符合任务；实体补查有效、闭合、体积。
3. 开洞是否保留，阵列中心距与净距是否区分；自由曲面按要求检查连续性。
4. 保存后确认文件存在且可重读；调用完成回执不能替代模型或文件验证。

首次使用新命令或 GH2 工作流时用临时文档验证，记录实际兼容范围。


## 楼梯插件输出与实际构造

用户指定第三方楼梯插件时，核实际发行版、许可、宿主及平台，再在副本或内存测试其原生输出。可通过已允许的本机RhinoCommon/.NET入口调用插件公开几何API；记录实际调用，而不是仅安装后改用自写算法并声称插件完成。原生母体、CAD形状适配及原GH栏杆分别报告；远程未开放Python时仍禁止借宏绕过。

StairsGen1.4.0在Rhino9.1曾加载并执行StairGeometry.Build，通过后仍因开放底部要求进行CAD踏面踢面适配；这只是日期实测，不保证未来版本或Rhino8宿主兼容。参数与实例见[验收案例](../../rhino-stairs/references/cases/20261126-south-landscape-accepted.md)。本次纯技能整理不重复启动Rhino。

## 通过 MCP 导入 DWG

在已核对的空白或副本 slot 上用 `run_python`，绑定注入的 `__rhino_doc__`。输入为本机 DWG 绝对路径，按源图确定模型和布局单位。通过 `Rhino.FileIO.FileDwg.Read(path, __rhino_doc__, options)` 调用专用导入器，显式提供 `FileDwgReadOptions`，并按是否需要空图层、未引用块、线型及嵌套图层设置选项。导入前后核对返回值、对象数、图层和单位；另存后检查 `File3dm.Read` 的格式和对象表。

1212121.dwg 在 Rhino 9.2 上通过此入口导入成功。源图为毫米，启用未引用图层、块和线型，关闭图层嵌套。通用的 `RhinoDoc.Import(path)` 在隔离会话复测时停留在导入调用，排查时分别记录导入前、导入返回、写出和回读，避免空的断言信息掩盖失败阶段。对超时先读回对象数，避免在同一文档重复导入。旧图档的读入选项按源图核定。

可在 MCP 的 Python 调用中执行 [导入脚本](../scripts/import_dwg_mcp.py)，传入 `DWG_PATH`、`OUTPUT_PATH`、`MODEL_UNIT`、`TARGET_SERIAL` 和注入的 `__rhino_doc__`。中间件默认 Rhino 9，需兼容格式时显式设 `ARCHIVE_VERSION=8`。

[McNeel FileDwg API](https://developer.rhino3d.com/api/rhinocommon/type/rhino.fileio.filedwg/)
