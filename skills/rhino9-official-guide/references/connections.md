# Rhino 9 的 Codex 与手机连接

## McNeel 官方 RhinoMCP

本机 Codex MCP 名称 rhino9，通过 Rhino 9 应用自带的 rhino-mcp-router 以 stdio 接入，配置固定 --default-version 9。路由默认版本可因省略这个参数而退回 Rhino 8。新建验证会话时显式 spawn_slot 版本 9；已有模型只写入已核对文档路径与范围的 slot。需要精确绑定文档时，通过 MCP 脚本查验 `__rhino_doc__.RuntimeSerialNumber`。Mac 已开目标文档但 list_slots 为空时，在所需 Rhino 9 文档运行 _MCPStart 10500 并确认监听为环回地址，再重新发现 slot；遇到占用先核对实际监听实例。路由自动启动的临时会话可能随路由退出而关闭，提交前保存要保留的文档。

Codex 新会话读取 MCP 配置。先用 list_slots 与 get_context 确认目标；模型写入用同一 slot，回读几何或视口。GH2 使用 g2_start、g2_search_components、g2_apply_graph、g2_solve_canvas 和 g2_get_canvas_graph。修改后回读连线、输出、错误与警告。现有 GH1 批处理使用 MCP 的 g1_* 工具。MCP 不可用时按本页恢复；改用非 MCP 控制方式需用户明确授权。 [官方 Codex 配置指南](https://mcneel.github.io/RhinoAI/docs/getting-started/codex/)

## 已有手机／网页私有隧道

沿用 rhino-grasshopper-control 私有连接，其本机服务已改为导入当前技能中的 Rhino 9 适配器。依次调用 rhino_discover、rhino_inspect；结构化修改用 rhino_task，任务结果不确定时用 rhino_request_status。工具描述中的版本可能来自旧插件元数据；以 discover 的主版本与 inspect 的实际版本为准。

Mac 需运行 Rhino 9 并打开目标文档。探测返回 429 时先查隧道 healthz、readyz 与控制面 poll，再查本机 DNS 和 TLS。此机的 Rhino 隧道专用回环 CONNECT 代理由 local.rhino9-tunnel-dns LaunchAgent 运行。隧道启动时的 HTTPS_PROXY 只指向此代理，代理只转发 api.openai.com:443，TLS 仍由原客户端验证。重启隧道可运行 ~/.local/share/rhino-grasshopper-control/reconnect-rhino-tunnel.py，使用现有绑定与密钥引用；重启后重新验证控制面 poll 和远程读回。不要修改其他隧道或输出密钥。
