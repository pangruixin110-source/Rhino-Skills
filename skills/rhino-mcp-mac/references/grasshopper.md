# Grasshopper 调用与验收

## 只读检查

下列 Python 风格示例中 call 表示当前连接器的工具调用，instance 和 serial 来自实时发现和检查。每个回执检查 status 和 data。gh_documents 会初始化 GH。

```python
from uuid import uuid4
def task(action, **fields):
    return call("rhino_task", instance=instance, request_id=str(uuid4()),
                request=dict(action=action, document_serial=serial, **fields))
task("gh_documents")
task("gh_search", query="MultiPipe")
```

权限允许时可将下一段作为 task("python", code=源码) 的代码，统计本机实际注册的类别。程序集列表不能代替组件注册表，类别名也可能与包名不同。

```python
import Grasshopper as G
from collections import Counter
s = G.Instances.ComponentServer
result = dict(Counter(str(p.Desc.Category) for p in s.ObjectProxies))
```

## 创建与求解

以下是按连接器 API 整理的流程。本次实测了 GH 文档、注册查询和 Rhino Python。没有用 GH 定义生成 G12。

1. gh_create 或 gh_open(path=Mac绝对路径) 取得 gh_document_id。打开定义默认暂停求解。先检查来源、脚本和外部写入。以下 GH 定义动作均传 gh_document_id。
2. gh_search(query=组件名) 取 type_id。gh_add_component(type_id=...) 与 gh_add_slider(minimum=0, maximum=10, value=3) 分别记录返回的 instance_id。用 gh_inspect 检查输入输出名称、类型、树结构、零起算索引及诊断。
3. gh_connect(from_id=源实例, from_port=0, to_id=目标实例, to_port=实际索引)。gh_set_slider(instance_id=滑块实例, value=4)。不要混用类型 GUID、实例 GUID 与 Rhino 对象 GUID。
4. gh_solve(enable_document=True) 仅启用已检查的定义，不修改全局锁。gh_inspect 查异常，gh_output(instance_id=输出实例, port=0, limit=100) 核对数据分支与值。最小测试可用 Addition，输入 3 和 4，预期 7，再把 3 改为 5，预期 9。插件验收另用该插件组件完成已知输入输出测试。
5. 仅按需求 gh_bake(instance_id=几何输出实例, document_serial=目标序号, layer=独立顶层图层)，用 rhino_inspect 按返回 GUID 核对对象与尺寸。gh_save(path=新路径) 保存定义，save_copy 另存 Rhino 副本。交付定义时重开、求解、核对输出，避免重复烘焙。

## Yak 和兼容性记录

从当前 Rhino 应用包 Contents/Resources/bin 找 yak。本机示例在 Mac 终端执行。

```sh
YAK="$HOME/Applications/Rhino 9.2 RC.app/Contents/Resources/bin/yak"
"$YAK" list
"$YAK" search Weaverbird
"$YAK" search Dendro
```

确认包名、来源、系统架构、版本和授权后用 "$YAK" install 包名。经授权通过 MCP Python 调用时用 subprocess.run([yak,"install",name],capture_output=True,timeout=60)，检查返回码、安装目录和实际依赖。超时先查 list。不要代用户接受许可。保留未保存工作，提示用户保存后用 Cmd+Q 完全退出再打开。重新 discover 核对进程与组件。

- 本次 Rhino 9.2.26342.13002 在 packages/9.0 下安装。注册类别 Crystallon 67、LunchBox 99、Axolotl 131、Pufferfish 621。MultiPipe 和 ShrinkWrap 已检出。数量是当次快照，不是验收阈值。
- Weaverbird 0.9.0+1-yak-and-mac 程序集可识别，未注册，运算未验证。DendroGH 0.9.1-alpha 的 DendroAPI.dll 是 Windows 原生库，Mac 加载返回 not valid mach-o。仅凭 .dll 后缀不能判断兼容性。
- G12 采用 Mac 外部 Python 的 NumPy、VTK、trimesh 生成。Rhino 内嵌 Python 与 Homebrew 各解释器依赖不同，逐个核实。通过独立无界面文档导入 STL，复制网格，写毫米 3DM 并回读。此环境用 next(iter(g.Objects)) 读取单件，用 Rhino.Geometry.VolumeMassProperties.Compute(mesh).Volume 获取体积。多件逐件遍历。该路径不证明 GH 插件可用。
