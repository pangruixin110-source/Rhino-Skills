# 云盘下载与 Rhino Mac 启动

当前 Rhino 9 项目通过官方 MCP 启动或绑定会话。DWG 读入使用 Rhino 9 官方指南的 [MCP 专用导入流程](../../rhino9-official-guide/references/execution.md#通过-mcp-导入-dwg)。下文保留早期项目排查记录。

## Google Drive

1. 搜索用户提供的目录名，用父目录元数据及 list_folder 核实完整路径，不直接选同名文件。
2. 当前连接器曾验证参数：search(query=...)、list_folder(url=...)、get_file_metadata(fileId=...)、fetch(url=..., download_raw_file=True)。实际以当前工具 schema 为准。
3. DWG 是非原生存储文件，用 fetch 原始下载，不用 export_file。先把结果保存在编排状态，只打印名称、大小、file_uri 等小元数据；返回值可能意外含有整份 b64_string，不能直接 text(result)。
4. 优先使用顶层 file_uri 的认证下载 URL 或物化 workspace_path。把下载 URL 作为参数传给下载程序，不在报告或日志输出带签名 URL；不要用 shell 插值拼接任意 URL。
5. 下载后检查文件长度和头部，保存到任务产物目录，原件不覆盖。

## 邮件模型与CAD

用户口述的QQ号码可能是邮箱别名，而真实From为Foxmail等地址。仅按号码做FROM搜索会漏掉新邮件；匹配不到时按近期主题、日期和附件核实，不能把无匹配当作用户没发。只下载本任务相关CAD和模型，超大附件在本机授权通道解析；不打印签名链接或凭据。模型下载后核头部、长度、哈希，用户本次指定附件优先于助手历史成果。

## Rhino 的本地命令行

已验证安装路径（使用前检查）：

```
/Applications/Rhino 9.app/Contents/Resources/bin/rhinocode
/Applications/Rhino 9.app/Contents/MacOS/Rhinoceros
```

使用 subprocess 参数数组，或正确 shell 引号。官方支持：

```sh
open "/Applications/Rhino 9.app" --args -nosplash -runscript "_StartScriptServer"
```

本次遇到 LaunchServices `-1712` AppleEvent 超时后，直接调用可执行文件成功恢复：

```sh
"/Applications/Rhino 9.app/Contents/MacOS/Rhinoceros" -nosplash -runscript "_StartScriptServer"
```

`-nosplash` 不只是隐藏封面：官方说明它还跳过启动时的旧版/新版检查。运行中的 Rhino 不一定重新接受 startup args；不要不断创建新进程。

- 使用 `rhinocode list --json` 得到真实 pipeId，确认 activeViewport 非 null；然后 documents 读取文档序号、单位、对象数量。
- 程序不支持 `--help` 的假设不能成立：本次直接传 `--help` 实际启动了额外实例。
- 官方的路径启动例子针对 `.3dm`；本次把 DWG 放在启动参数中没有实际导入。启动空白模型后单独执行下述导入，并检查对象数。

```text
_-Import "/absolute/path/source.dwg" _Enter
```

使用 macro action 指定当前活动文档。新导入流程先在空白文档或副本验证，避免混进用户已有模型。

## 排查具体阻塞

- `activeViewport=null`：欢迎页/未完成启动；不是可建模文档。
- macOS `-1712`：启动或激活事件超时，不代表程序未启动；检查进程与 discover。
- 需要时用 `sample PID 1 -file /tmp/task-specific-sample.txt` 只读诊断。本次原实例主线程在 `MRStatusChecker _checkForObsoleteVersion → NSMetadataQuery → MDQueryExecute`；新重复实例在 `checkForOtherRhinos → NSAlert runModal`。
- 优先复用健康实例。仅在已确认是本任务创建、无未保存模型的空白进程时清理；其它实例不擅自终止。不要强制清除适配器未决请求锁。
- 正常脚本首次初始化可能稍慢；检查持久回执区分运行中、失败、unknown，避免重复写入。

DWG首次导入可能停在“设定DWG导入选项”命令提示，工具仍显示运行中。先读取实际Rhino界面；确认是正常导入选项后接受当前默认并等待原调用回执。不要重发导入、清未决锁或把正常提示判作模型失败。

## 官方依据

- [Rhino 8 Mac 启动参数](https://docs.mcneel.com/rhino/8mac/help/en-us/information/startingrhino.htm)
- [RhinoCode CLI](https://developer.rhino3d.com/en/guides/scripting/advanced-cli/)
- [McNeel GitHub 文档源码](https://github.com/mcneel/developer.rhino3d.com/blob/main/content/en/guides/scripting/advanced-cli/index.md)
- [Mac 启动日志](https://wiki.mcneel.com/rhino/mac/startupwithlog)
