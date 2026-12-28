# 南方某小学项目校园漫游

双击“campus.html”，用支持 WebGL 2 的现代浏览器打开。模型和 Three.js 都内嵌在 HTML 中，可离线使用。

- 校园总览支持拖动旋转、滚轮或双指缩放。
- 点击教学区进入近景。“揭顶”隐藏教学区上部构件，露出课堂、走廊与楼梯。
- 人视角从架空运动场开始。拖动转头，用 WASD、方向键或屏幕按钮移动。Esc 回总览。体验范围以同一楼面为主。

源模型是桌面项目目录中的 `20261209-南方某小学项目-54897984655墙门窗更新-Rhino8.3dm`。网页采用展示配色和轻量网格，略抬高球场铺装与标线以改善远景深度冲突，省略地下深处和宿舍家具。Rhino 模型无需改动。

`export_mesh.py` 经 Rhino 9 MCP 读入源文件并生成二进制网格，运行时传入 `SOURCE`、`OUTPUT`。如需重建网页，在此目录安装 `three@0.181.2` 与 `esbuild@0.28.2`，将导出文件命名为 `campus.bin`，再执行 `node build.cjs`。

使用 [Three.js OrbitControls](https://threejs.org/docs/pages/OrbitControls.html) 实现鸟瞰交互。镜头切换、揭顶和校园导航基于本项目几何编写。
