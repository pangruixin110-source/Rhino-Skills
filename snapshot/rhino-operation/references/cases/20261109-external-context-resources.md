# 20261109 配景来源研究与调用约束

用户提供Sandflow-ai/sand3d及codepawl/plateau-city-glb，要求了解后加入建模插件并说明调用时机。随后明确：日本限定资源不要放入项目，仅日本/日系相关使用。此纠正覆盖此前将日本城市用于示意背景的设想；未向任何项目模型导入资源。

已阅读官方仓库README/目录/许可、Sandflow Objaverse卡、PLATEAU卡与LICENSES/metadata/tiles、MLIT现行政策。上游revision与适用流程见external-context-resources.md。本次不自动Star/Watch仓库，不设置周期监控。

PLATEAU实际索引797条；单样本engine/tokyo-53392546/tokyo-53392546.glb，1175516bytes，SHA256 b7b6eea876441f98afb23230994e2e9e7e00d3c0820b8a332c1b17760ca9a92a，glTF2，长度一致，required/used extensions均空；根extras记录EPSG6677、原点及x东/y正高/z南，子层buildings_lod1/terrain/roads。该无贴图样本不能证明其它tile材质或Rhino导入兼容。

研究证据与源文档快照保留工作区artifacts/rhino-resource-integration-20261109/；样本只在该研究目录，不在项目模型/文件夹中。未安装bpy/sand3d、未运行外部program、未启动Rhino。技能更新保留旧成功代码。
