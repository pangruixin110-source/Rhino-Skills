# Grasshopper 1 与 2

来源：[官方 GH2 介绍](https://www.rhino3d.com/stories/grasshopper-2/)、[GH2 文档](https://www.rhino3d.com/docs/grasshopper2/)、[GH2 开发入口](https://developer.rhino3d.com/guides/grasshopper2/getting-started/)。

## 先选择引擎

Rhino 9 同时提供 GH1 与 GH2。新定义使用用户指定版本；接续旧定义时先检查其引擎与插件依赖。GH2 可以读取 GH1 文件并承载或升级其中组件，但不能据此保证所有第三方组件无损迁移。先在副本打开，检查诊断与输出，再保存新文件。

GH1 入口和选项见 [Grasshopper 命令](https://docs.mcneel.com/rhino/9/help/en-us/commands/grasshopper.htm)；不要把 `-Grasshopper` 的文件／Solver 选项直接套到 GH2。GH2 帮助可从自身 Help → Documentation 或 Rhino `GH2Docs` 打开。启动 GH2 的具体命令应查本机命令表，不猜名称。

## 官方组件检索

- [组件目录](https://www.rhino3d.com/docs/grasshopper2/specs/index.html)：按工具栏分类查真实名称及输入／输出类型，不从 GH1 昵称猜 GH2 组件。按需打开目标组件页，核对本机版本。
- [主题](https://www.rhino3d.com/docs/grasshopper2/topics/index.html)：查数据、显示、单位与公差等。
- [术语](https://www.rhino3d.com/docs/grasshopper2/glossary/index.html)：遇到概念先查释义；如路径无效从文档首页进入。
- 官方网页当前标注的文档构建为 2026-11-14 的 9.3.26318.2001；本机应读取实时实例完整版本。新选项要与实际已安装版本比较。

## 搭定义与排错

先写明输入参数、单位、范围、几何关系和输出，再从一组数据建立最小图。逐步查看数据类型、列表长度、路径和错误信息，正确后再扩大数量。给参数可理解的名称与分组，保留连接关系。

[数据修改器](https://www.rhino3d.com/docs/grasshopper2/topics/DataModifiers.html)：Flatten 合并分支，Graft 为各项建分支，Simplify 简化共同路径。它们改变配对关系，不应作为遇到错误时的通用补丁。多个修改器有执行顺序；GH2 与 GH1 可启用的组合存在差异。先观察树，再调整最小范围。

[元数据](https://www.rhino3d.com/docs/grasshopper2/topics/MetaData.html)：用名称访问条目而不是依赖条目顺序。数据面板可显示元数据；显示／烘焙标准名称从 Meta Name Picker 获取，不自行编造 layer 属性键。先验证元数据确实传到最终几何。

求解前估计列表乘积、循环与网格规模。先小样验证，修改全局求解状态前检查现状。GH2 的并行与取消机制不意味着现有控制器已适配；GH1 的 SDK 类型不可冒充 GH2 API。

## 预览、烘焙和保存

预览不是 Rhino 文档对象。烘焙前核实目标 Rhino 文档、图层、属性、输出树与几何有效性；烘焙后读回对象和数量，重复执行不要重复烘焙。GH2 元数据可影响烘焙属性，实际结果需检查。GH2 定义用原生 .ghz，与 Rhino 模型分别保存；迁移文件保留原件。GH2 的 [DocumentIO](https://developer.rhino3d.com/api/gh2/type/grasshopper2.doc.documentio/) 可保存副本和重新读取，重开后再求解并核对输出。

若确需开发插件，使用官方 GH2 模板和对应版本 NuGet／API 文档；一次性操作优先评估内置脚本组件。不能仅为普通建模任务安装开发环境。
