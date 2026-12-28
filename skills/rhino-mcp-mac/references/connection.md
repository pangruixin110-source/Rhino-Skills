# Mac 连接与恢复

本案例已有配对的私有隧道。全新机器先通过受信的连接器完成安装和配对。不要复制其他机器的认证文件。以下命令在用户 Mac 执行。

```sh
ROOT="$HOME/.local/share/rhino-grasshopper-control"
TC="$HOME/.local/share/director-obsidian/tunnel-client-v0.0.16/tunnel-client"
ALIAS=rhino-grasshopper-control
find /Applications "$HOME/Applications" -name rhinocode -o -name yak
"$TC" runtimes status "$ALIAS" --json | python3 -c '
import json,sys
d=json.load(sys.stdin)
for k in ("runtime_state","healthy","ready","profile_exists"):
    print(k,d.get(k))'
```

- ready 且 healthy、ready 为真，继续 discover。无实例时检查 Rhino 是否开着及 RhinoCode 会话。仅 gh_documents 为空表示没有已加载的定义。
- stopped 且 profile_exists 为真，按下节恢复。配置缺失时返回配对流程。不要公布完整 status、环境、repair_command、密钥或组织标识。
- 本机 local.rhino9-tunnel-dns 是代理。server.py 由 tunnel-client 派生，不能按旧 PID 或 launchctl 标签猜测重启目标。不要停止 director-obsidian。关闭文档、完全退出 Rhino 和重启 MCP 是三个不同动作。

## Python 权限

结构化动作能满足任务时保持默认权限。任意 Python 具有用户级文件和进程访问能力。仅经明确授权后，核实 service/server.py 读取 RHINO_CONTROL_ALLOW_PYTHON，并检查实际 mcp-command 指向 ROOT/run.sh。先以私有权限备份 run.sh，在 shebang 后、原 exec 前加入一行 `export RHINO_CONTROL_ALLOW_PYTHON=1`，保留原解释器和路径，脚本权限 700。终端临时赋值不会更新已运行的服务。需撤销时移除该行或恢复核对过的备份，然后重启对应运行实例并验证拒绝执行。

## 原隧道重连记录

本次使用 [v0.0.16 管理器](https://github.com/openai/tunnel-client/blob/v0.0.16/pkg/codexplugin/manager.go)。其他版本先核对 runtimes connect --help。重连前完成以下预检。

1. 在本机读取 status JSON。用 Python shlex.split 解析 repair_command，再拆分 --mcp-command 的值。允许 [run路径] 或 ["/bin/sh", run路径]。本机是后者，直接比较整串与路径会断言失败。保留原参数边界。
2. 核对 runtimes connect、alias、profile_dir、profile_path 与本机部署一致。此版本 .yaml 实为 JSON，读取 control_plane，核对 tunnel_id 与对应运行实例一致。检查原 api_key 为可用的 env: 或 file: 引用。检查代理 base_url 与可选 url_path。引用不可用、内联密钥、路径异常或格式不符时先停止排查，不打印密钥。
3. 私有备份原 profile，权限 600。仅在确需重新加载且授权中断时执行 "$TC" runtimes stop "$ALIAS"。已停止则跳过。使用已验证的 TC 绝对路径，按参数列表重建 runtimes connect，保留原 --alias、--admin-profile、--profile、--profile-dir、--organization-id 和 --mcp-command。补齐原 --tunnel-id、--runtime-api-key 引用、--control-plane-base-url 与非空 --control-plane-url-path。参数冲突先停，不用 eval 或 shell=True。connect 可能重写 profile，失败时核对备份与现有配置，不创建替代隧道。
4. 检查返回码并轮询状态，随后 discover、inspect。只有在已授权时通过 python 动作运行下列代码验证。返回版本号才说明调用成功。不要只看 ready 或 ps。

```python
import Rhino
result = str(Rhino.RhinoApp.Version)
```
