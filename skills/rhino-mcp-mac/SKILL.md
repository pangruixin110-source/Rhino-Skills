---
metadata:
  version: "1.1.0"
name: rhino-mcp-mac
description: 在 macOS 配置或恢复 Rhino MCP、验证 Python 权限、调用 Grasshopper、安装和诊断 Yak 插件、求解与烘焙 GH 定义时使用。适用于 Rhino 9.2 RC 和 tunnel-client v0.0.16 的已验证案例。
---

# Rhino MCP 与 Grasshopper

配合 rhino-grasshopper-control 及其 references/api.md 使用。先尝试现有连接，正常时跳过配置。仅检查时不改模型。

1. 调 rhino_discover() 取得实时 pipeId。调 rhino_inspect(instance=pipeId) 核对版本、路径、单位、容差与 document_serial。多实例或多文档按目标文件定位，有歧义先澄清。重开后重新发现，不能复用旧 PID、文档序号或 GH 实例 GUID。
2. 超时、无实例、Python 被拒或迁移机器，读 [连接与恢复](references/connection.md)。区分云端工作区、用户 Mac 的终端和 Rhino 内嵌 Python。
3. 操作 GH 或插件时读 [调用和验收](references/grasshopper.md)。优先结构化动作。使用 rhino_task(instance, request_id, request)，每次新操作用新 UUID。超时先用 rhino_request_status 核对回执并检查现场，同 ID 同参数只重放回执。失败可能已有部分写入，禁止直接重复烘焙或安装。
4. 汇报实际通过的最高阶段、未通过原因、输出路径和回读结果。扫描逆向或打印交付另按项目对应技能执行。配置笔记不代表后续任务已授权开启任意 Python、安装插件或执行未知定义。

## 输出与版本核对
记录运行时就绪、Rhino 实例可见、Python 探针、GH 求解、烘焙及文件回读各阶段的实际结果。就绪不代表有 Python 权限，Yak 已安装不代表组件能求解。记录定义版本、输入参数、单位、插件版本与输出对象数，省略认证信息。鞋款对比优先离线读取两份 3DM，必要时才在独立副本操作。逐层核对隐藏参考件、重复壳、坐标变换及材质来源，分别检查着色与渲染。离线回读不能代替 Rhino 实机显示验证。
