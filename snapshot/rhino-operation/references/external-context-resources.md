# 外部 3D 模型与配景资源

核对日期：2026-11-09。用户授权将两处资源加入建模插件作为按需来源；本次只研究资源并更新技能，没有安装sand3d/Blender或导入Rhino。未来使用时复核当前资源卡、实际文件及许可，不把这里的版本和数量当永久常量。

## 调用时机与地域边界

| 当前需要 | 选择 | 调用边界 |
|---|---|---|
| 家具、灯具、日常器物、设备等可复用物件配景 | sand3d示例、关联数据集或程序化生成 | 先看物件类别/风格/尺度、质量与许可，不能保证每类人物/树木/车辆都有合适资源 |
| 工业设备、机器人、仓储与工厂道具、仿真数字孪生 | NVIDIA SimReady Central | 作为现成模型的常规检索来源，与 sand3d 按类别比对；逐件核对许可与格式 |
| 需要可调尺寸、分件或姿态的概念物件 | sand3d程序 | 在独立Blender/bpy环境中构建，再导出供Rhino测试；不是Rhino内直接运行的API |
| 日本项目的真实区域城市背景 | plateau-city-glb | 必须覆盖目标日本城市/经纬度，按tile元数据与CRS定位；只取需要的分块 |
| 明确日系/日本风格的示意场景 | plateau-city-glb可选 | 核当次任务确属日系场景，说明来自哪个日本城市，是否仅作风格示意 |
| 项目或其它非日本、非日系项目 | **不调用PLATEAU** | 用户2026-11-09明确要求，日本限定资源不要放入项目；不能以“通用背景”“远景”绕过此限制 |
| 精确墙、柱、梁、楼板、真实洞口/可施工构件 | 继续Rhino原生流程 | 外部配景网格不替代需核闭合/厚度的主体Brep |

先在项目清单确认地点、场景类型、配景需求、真实定位或示意表达。只有主体修订任务时不自动增添无关配景。地域明确为时直接排除PLATEAU，不反复询问是否允许。未来用户明确改变该限制时再按新指令更新清单。

## sand3d：单体物件及生成程序

- [GitHub](https://github.com/Sandflow-ai/sand3d)、[API](https://github.com/Sandflow-ai/sand3d/blob/main/docs/api.md)、[程序示例](https://github.com/Sandflow-ai/sand3d/tree/main/programs)、[预览与检索](https://huggingface.co/spaces/Sandflow/sand3d-explorer)。本次仓库commit：84c980a523adcb0474420ed4e3990681d403dce3。
- 它是基于Blender bpy的Python建模库，并非仅含下载模型的素材站；没有chair()/table()这类类别专用函数，类别通过程序表达。先从Explorer和示例判断是否满足配景。
- 关联[Objaverse程序数据集](https://huggingface.co/datasets/Sandflow/sand3d-objaverse)中，按family/预览等筛选，读取id、usda_path、program、entry、sand3d_version及来源字段；优先下载已有USD再转换，确需改形才重建程序。不为找一个物件下载整个大型Parquet数据集。
- 参数建模默认mm，导出文档说明长度为m；USD示例是m/Z-up，GLB、OBJ/STL各自轴向按所用导出器确认。不要因建模代码写mm而假定导出文件仍为mm。通过已知长边和bbox确认后再换单位，避免重复×1000。
- 本次README列Python3.13或3.11和对应bpy版本；使用时检查本机架构与当前支持。把环境与Rhino内置Python分开，不向Rhino环境直接pip安装bpy，不改已有Rhino/GH控制服务。
- 外部program是待审阅代码，检查后在隔离临时场景/进程运行；不会因资源卡示例使用exec便原样执行下载的任意程序。使用自带资产时无需执行program。
- 软件库声明Apache-2.0；数据集声明CC-BY-4.0，且各记录还有source_license、attribution、license_status。保存双层许可/作者/原始URL及修改说明，不能用库许可替代单个资产许可。数据集f_score为发布方重建质量指标，不是我们独立验收。

## NVIDIA SimReady Central：工业设备与仿真资产

- 从[公开检索目录](https://huggingface.co/spaces/nvidia/simready-central)按物件名称、用途和常用英文同义词检索。目录不可用时，从[公开 GitHub 目录镜像](https://github.com/NVIDIA-Omniverse/simready-central)定位已登记数据集，再到资产发布者的 Hugging Face 数据集查找对应条目。公开资产检索无需申请贡献权限。[NVIDIA 官方说明](https://docs.omniverse.nvidia.com/simready/latest/simready-central.html)
- 选定资产后记录资产 ID、发布者、源 URL、登记版本、单项许可和署名要求。按需获取目标 OpenUSD 资产包及其引用、材质和贴图。仿真任务同时核对目标 SimReady profile 和验证证据。
- 作为 Rhino 配景时按下文先试导入单个资产，核对尺度、轴向、纹理和层级。若需转换，记录转换格式；如还需使用碰撞体或关节，另行检查这些属性在目标工具中是否保留。

## plateau-city-glb：日本城市背景

- [数据集](https://huggingface.co/datasets/codepawl/plateau-city-glb)、[README](https://huggingface.co/datasets/codepawl/plateau-city-glb/blob/main/README.md)、[预览器](https://huggingface.co/spaces/codepawl/plateau-city-glb-viewer)。本次revision：1737d033c81e17cfd9b8ddf586825a178bb97982。
- 本次metadata共797块，覆盖东京23区及大阪、横滨、名古屋、札幌的部分区域；不是日本全国，更不是中国城市数据。由CodePawl加工日本PLATEAU来源，不能声称是原官方最新测绘模型或官方背书。
- 先读`metadata.jsonl`与`tiles.json`。按city、centre_latlon/bounds_latlon及mesh_code选择；读取crs、origin_east_north_m、offset_m、layers、textured、triangles、files与尺寸字段。仅下载具体tile及所需层级。
- 以固定revision解析实际files路径：`https://huggingface.co/datasets/codepawl/plateau-city-glb/resolve/<revision>/<files.engine等路径>`，路径必须来自元数据，不手拼未知ID。
- 对Rhino/桌面转换优先试engine（无meshopt/量化），web objects需支持meshopt，KTX2/mobile可能需纹理解码；远景可选简化LOD但先核其压缩兼容。不能把名为lod3的简化档误认作原始CityGML最高精度建筑。collision仅碰撞用途，不代替展示层。并非每块都有LOD2或贴图。
- 原始GLB为局部m坐标：x东、y上（正高）、z南。未经导入器轴转换时，可映射到Rhino的东/北/上：X=1000x，Y=−1000z，Z=1000y；tile offset也必须按同一映射处理。若导入器已转换Y-up到Z-up或m到mm，勿二次旋转/缩放。
- 多tile放置在同城参考原点下应用offset_m，保存可逆局部变换、CRS及项目定位锚点。经纬度不能直接作mm坐标，不同城市/CRS不能仅按offset拼接；地形正高不应直接全压为Z=0。
- 数据集及LICENSES声明CC-BY-4.0；原始PLATEAU现行[网站政策](https://www.mlit.go.jp/plateau/site-policy/)说明出典和加工说明，并列与CC BY兼容。记录MLIT、对应地方政府、CodePawl及二次加工，逐次保留具体源数据说明，不把早期CC标注当所有数据永久许可。用于场景参照，不作测绘/施工精度依据。

## 导入、分层与交付

1. 先下载单物件/单tile到项目资源目录，例如`配景资源/<来源>/<资产ID>/`，保存原文件、metadata、来源版本、文件hash和署名。不批量镜像资源库，不安装不必要依赖。
2. 在独立文档/临时场景试导入。先核本机Rhino是否支持当前GLB/USD及其扩展；不支持时用已可用的Blender等转换为兼容格式，确认纹理/材质/层级和轴向。不能宣称已验证Rhino原生支持某格式。
3. 检查已知尺寸、bbox、单位、朝向、地面高度、面法向、面数、材质及纹理路径，必要时在副本减面；人物/家具不等比拉伸、城市区域不随意改变建筑比例。保留原资源供追溯。
4. 外部Mesh归独立`配景::<来源>::<资产ID>`层/Block，按项目规则调整命名；不改主体源层、不混入封闭墙柱板验收数。不为使统计全闭合而强封原开放地形/城市网格。重复单体可复用Block；真实城市tile按其元数据定位。
5. 项目清单加入配景来源表：用途、地点适用性、asset/tile ID、revision、下载路径、hash、许可/署名、单位/轴、完整变换、真实定位/风格示意、导入方式和实测结果。未经测试写“未验”，不复用别的项目的通过结论。
6. 截图、重读.3dm并查材质/资源依赖，确认配景没有遮盖或改变主体；交付资源署名说明与主体模型一致。不要新增与任务无关的日本场景。

## 当前核验边界

2026-12-06 核对 SimReady Central 官方说明，确认公开目录和 GitHub 镜像均可访问。

2026-11-09 读取上游文档、资源索引及一个engine GLB的JSON头部，确认该样本有buildings_lod1/terrain/roads与原点/坐标轴元数据；没有在Rhino实导入、没有执行sand3d程序。资料及样本检查记录在[研究案例](cases/20261109-external-context-resources.md)。后续实际调用必须做单样本导入验收。
