# 调用契约

此页记录历史 RhinoCode 适配器，供获用户授权的例外与既有服务维护。正常 Rhino 9 操作使用官方 MCP，见[连接说明](connections.md)。

本机 Rhino 9 CLI：

```sh
python3 ~/.codex/skills/rhino9-official-guide/scripts/control.py discover
python3 ~/.codex/skills/rhino9-official-guide/scripts/control.py call --instance INSTANCE_ID --request /absolute/request.json --request-id UNIQUE_ID
python3 ~/.codex/skills/rhino9-official-guide/scripts/control.py status --instance INSTANCE_ID --request-id UNIQUE_ID
```

request 文件格式：`{"action":"inspect","document_serial":123}`。本机 CLI 也支持 documents 和 inspect。`--request -` 从标准输入读 JSON。路径均为 Rhino 所在机器的路径。

| action | 必填字段 | 行为 |
|---|---|---|
| documents | 无 | 已打开 Rhino 文档清单 |
| inspect | document_serial | 对象、单位、公差、图层；可选 object_ids、limit（最多 500） |
| create_circle | document_serial、radius | 默认 center=[0,0,0]；可选 name；返回 GUID 和几何回读 |
| macro | document_serial、macro | 完整官方命令宏；目标必须为活动文档；返回新增对象与命令结果，另行验证 |
| save_copy | document_serial、path | 写新 .3dm 文件并读回，不覆盖 |
| python | document_serial、code | 进程内代码；上下文含 Rhino、doc、request；给 result 赋 JSON 可序列化结果。显式启用 |
| gh_documents | 无 | 会初始化 GH；返回所有已加载定义 |
| gh_search | query | 查询本机组件库；结果包含类型 GUID、类别 |
| gh_create | 无 | 创建空 GH 定义，返回 gh_document_id |
| gh_open | path | 读取 .gh/.ghx 并注册；文档求解停用 |
| gh_inspect | gh_document_id | 组件、实例、端口、连线和诊断 |
| gh_add_slider | gh_document_id、minimum、maximum、value | 可选 x/y；添加滑块，返回 instance_id |
| gh_add_component | gh_document_id、type_id | 可选 x/y；先 search 类型 GUID |
| gh_connect | gh_document_id、from_id、from_port、to_id、to_port | 实例 GUID + 0 起算端口索引 |
| gh_set_slider | gh_document_id、instance_id、value | 超出配置范围报错 |
| gh_solve | gh_document_id | enable_document=true 明确开启该定义；不修改全局锁 |
| gh_output | gh_document_id、instance_id | 可选 port=0、limit=100；返回分支和字符串摘要 |
| gh_bake | gh_document_id、instance_id、document_serial、layer | 求解后烘焙到顶层图层，返回 Rhino GUID |
| gh_save | gh_document_id、path | 写新 .gh/.ghx 路径，不覆盖 |

最小 GH 流程：gh_create → gh_search → gh_add_slider / gh_add_component → gh_inspect 确认端口 → gh_connect → gh_set_slider → gh_solve → gh_output → gh_bake → inspect → gh_save / save_copy。

新建定义注册在 GH1 DocumentServer。另存副本与当前内存定义共享 ID，当前会话直接 gh_open 可能报 ID 冲突。可用 GH_DocumentIO.Open 读取保存副本并核对参数，完整重开求解在独立会话或关闭对应原定义后进行。

## 回执与重放

status 为 completed / failed / unknown / not_submitted；status 查询还可能返回 not_found。相同实例、相同 request_id、相同请求只返回原回执，不重复执行；ID 输入不同则报错。收据写入 ~/Library/Application Support/RhinoGrasshopperControl/state 的当前用户私有目录；RHINO_CONTROL_STATE 可另指定目录。不要清理仍需查询或重放的任务历史。

本地适配器之间有文件锁；它不阻止用户手工编辑或其他插件同时修改模型。任务失败不保证自动回滚。未知结果下停止继续派发，保留日志与回执路径供核查。

## Mac 兼容处理

MCP / SSH 环境可能缺少 TMPDIR，适配器通过系统 getconf 解析当前用户临时目录。部分 RhinoCode 构建在某些含空格的脚本路径上返回 usage，因此适配器把驱动脚本暂存到 /tmp 的当前用户私有目录；请求和持久收据仍保留在 Application Support。

