# 源码阅读顺序

先运行仓库根目录的 `replay.py`。该入口只在临时目录写计算结果，保留输入。工程脚本按任务日期保存，供追溯算法与对照工程过程。请勿直接批量执行，历史脚本中有修改文档、保存文件、注册组件和替换旧对象的操作。

## 最后一轮

|步骤|代码|输入与结果|
|---|---|---|
|配准|[图框](south-latest-cad-20261209/frames-native.py) · [测量](south-latest-cad-20261209/survey.py)|读取 CAD 导入件，按框标题和图层提取矢量|
|筛选|[准备输入](south-latest-cad-20261209/make_inputs.py)|按块路径组织门窗，保留原弧数据与楼层基准|
|平面|[材料域](south-latest-cad-20261209/plan_raw.py)|用分区边界隔离教学区和宿舍，检查门垛配对|
|三维规划|[分段](south-latest-cad-20261209/plan_solid.py) · [封盖](../skills/rhino-planar-solids/scripts/plan_stages.py)|按墙顶、门头、窗台和窗顶分段，计算相邻层水平暴露区域|
|Rhino 几何|[建墙](south-latest-cad-20261209/build_walls.py) · [补建](south-latest-cad-20261209/build_fallback.py)|原生 RhinoCommon 造型，记录失败构件，分开处理|
|范围控制|[差异](south-latest-cad-20261209/component_diff.py) · [合并](south-latest-cad-20261209/merge.py)|对照 M69 的目标构件，仅合并本轮变化|
|回读|[校验](south-latest-cad-20261209/verify.py) · [轴线比较](south-latest-cad-20261209/compare_axes.py)|检查文件版本、非目标对象与窗轴差异|

平面复算需要的八层参数和宿舍分区边界已随仓库提供。其余工程脚本还依赖当时的 Rhino 会话、临时 JSON、私有路径或原件哈希。运行前应在独立目录准备输入并重设路径，核对原始哈希和公开件哈希的区别。历史合并脚本中的哈希保护会阻止直接使用已脱敏文件。

## 第三方代码

- [StairsGen](south-landscape-stairs-20261126/stairsgen-source) 与 [楼梯适配](south-stairs-source-rebuild-20261126/source) 保留 MIT 许可及原作者声明。
- [Chromodoris](south-stair-rails-20261120/chromodoris-source) 的参考源码及许可独立存放。编译产物、第三方 Python 环境与本机凭据均不随仓库分发。
- [校园漫游](../tour) 的生成页面内含 Three.js 许可。预览图可在安装 Mitsuba 3.10 和 NumPy 后用 `python tour/render.py` 重渲染。
