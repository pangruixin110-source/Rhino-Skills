# 截图、保存与复核

## 可靠选择

所有对象关联使用 GUID。遍历完对象表再修改 Hide/Show/Delete，不边遍历边改变对象状态。

可为截图临时隔离本次生成的三维墙/窗面/上下实体：

1. 固化目标 GUID 集合与原本可见、需要暂时隐藏的对象 GUID 列表，写入任务产物。
2. Hide 仅作用于列表内对象；不切换图层可见性，也不改变原本已隐藏对象。
3. 对目标逐个 Show，再 FindId 重新获取对象并 Select(True)。
4. 验证 `len(list(doc.Objects.GetSelectedObjects(False,False)))` 等于预期，而不是只看 Select 调用返回值。

本次第一次使用旧 RhinoObject 包装器选中，命令日志提示“无法缩放 - 没有选取物件”，虽然宏返回 true；用 GUID 重新获取后选中 305 个并成功截图。不要只依赖 doc.Objects 默认枚举器判断对象是否丢失，先按记录 GUID 查回。

## 两个视角

从 doc.Views 读取实际 viewport 名称/ID（不猜当前活动视窗），分别设置 Perspective、Top 为 ActiveView。使用 Shaded 或用户指定显示模式，不改物件/图层颜色。两视角分别：

```text
_Zoom _Selected
_-ViewCaptureToClipboard _Enter
```

本机已验证可设置 `_Width=1600 _Height=1100`；选项以当前 Rhino 帮助为准。本次 `_DrawWorldAxes=No` 是未知选项，勿复制一串未经验证的选项。在 Rhino 9 中用同一 MCP slot 的 run_command 或 run_python 执行命令，核实命令日志和实际图像。

macOS 剪贴板图像落盘：

```sh
swift scripts/clipboard_png.swift /absolute/task-dir/perspective.png
```

脚本只读取当前剪贴板，不点击 UI；每次捕获后立即保存，避免下一视角覆盖。输出图像尺寸并用 view_image 检查非空、完整取景、对象确实高亮且为正确视角。将两张图嵌入最终对话。

## 保存

截图后恢复暂时隐藏的每个对象，保留原本隐藏状态。视窗保留本次 Zoom Selected 构图；最后选中新生成的曲面/实体。

保存到新 `.3dm` 文件，不覆盖源 CAD 或已有模型。常规另存通过 MCP 的 save_doc；需要显式指定 Rhino 8 格式或保留活动文档名称与路径时，通过同一 slot 的 run_python 用 File3dm.Write(path, 8) 或显式设置版本的 FileWriteOptions。保存后读取 File3dm，排除 InstanceDefinitionObject，按 run_id/用途验证生成对象数、层和高度。给用户可点击模型路径、Perspective/Top 图片及开口墙/跳过事项。


完成保存后继续执行 [交付约定](delivery-conventions.md)：ref::text 默认关闭、云盘与桌面同名归档一致、最后正常关闭 Rhino。

## 密集格栅与Block补充（2026-10-28）
密集格栅整体选中后黄色边线会在屏幕上连成片，补取消选择局部图说明空隙；Block选择顶层实例即高亮内部曲面，不能为了截图炸块。薄板/竖杆Top细长投影属正常。补图不能替代两张规定选中图。文档或Markdown交付使用可访问的绝对本地图片路径，保存前恢复补图造成的隐藏/选择/取景变化。
