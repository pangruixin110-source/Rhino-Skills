# 控制、编码与回执可靠性

先使用 rhino9-official-guide 的 Rhino 9 调用契约。本页仅补本机已遇问题，不更改插件权限或强制解锁。

## 中文与默认ASCII
2026-10-28 Rhino Python 的 Path.read_text()/write_text() 默认编码为ASCII；控制器读取含中文的request.json发生UnicodeDecodeError，另一次几何已创建却在写中文结果回执时UnicodeEncodeError。
- 自写文件读写一律 encoding='utf-8'；跨控制器传入的code可用 ASCII 包装 exec(ascii(source))，只转义传输文本，保留运行时中文层名。
- 返回结果优先ASCII键和数字/布尔/ASCII文本；中文完整报告写入显式UTF-8旁文件，返回路径或安全摘要。只转义代码不能解决控制器写中文回执的问题。
- 底层 runtime 需要显式UTF-8的地方属于控制插件维护范围；在 rhino-operation 中记录故障，不默改缓存插件、关闭权限门或修改启动项。

## unknown的处理
1. 查原request_id状态、原请求/日志、实际对象、run_id/生成GUID清单、保存文件。unknown不等于未执行。
2. 对比异常阶段：读request失败在execute之前；写response失败可能全部几何已生成。阶段判断还要以实际状态核对。
3. 未证实未执行前绝不重发建模。不得删除inflight/锁文件、伪造completed或仅凭生成数量补写原回执。
4. 若需恢复原请求，应同时保留原异常、原请求与经核验状态，使用控制器支持的恢复方式；不支持时停止依赖未决请求的写入，并报告具体阻塞。另写“状态核对报告”与原回执分开，不篡改历史。
本次手工重建completed回执仅为历史经过，不推广为通用操作。

## 启动与保存
- 启动参数在Mac可能被解析成待打开文件，出现_StartScriptServer打不开提示；读实际界面并关闭提示，discover确认server和模型viewport，勿不断开新实例。具体流程见下载与启动。
- SaveCopy工具报错仍可能已写文件，先检查存在、长度并File3dm重读；不要换名反复保存。
- WriteFile成功也可能doc.Path为空或Modified=True；稳定交付文件验证上传后保持字节不变，用独立session-recovery.3dm执行正常SaveAs，处理退出保存提示。
- 正常退出后CUA出现procNotFound可由应用已退出引起，需进程核验；不是重新启动Rhino的理由。

## Slot与文档不是同一身份

同一个Rhino进程可开多个文档，slot注入的__rhino_doc__可能仍绑定先前CAD，界面已切换到建筑模型。写前核document serial、Path、对象数和目标GUID；不以“活动窗口看起来正确”替代。需要别的文档时，按实际已发现的RuntimeSerialNumber显式绑定，并回读目标对象；不用历史案例序号，也不盲信ActiveDoc。捕获、隐藏、保存、选择必须使用同一个已核文档。

退出被模态信息挡住时读实际UI，处理当前已保存文档的真实提示再正常Quit；不能因slot刷新被标adopted就强杀进程。UI提示已退出/连接断开后核PID，不重新启动只为取得成功响应。
