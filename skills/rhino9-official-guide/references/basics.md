# 基本操作

依据： [Rhino 9 精确建模](https://www.rhino3d.com/en/docs/guides/user-guide/accuracy/)、[CPlane](https://docs.mcneel.com/rhino/9/help/en-us/commands/cplane.htm)、[官方培训目录](https://wiki.mcneel.com/rhino/trainingguides/en)。Mac 菜单／鼠标设置以本机为准，Windows 快捷键不要直接照搬。

## 从空文档开始

1. 先确认模型单位、绝对／角度公差；尺寸显示小数位不代表几何精度。按最小特征与项目标准选公差，不为强行 Join 随意放宽。
2. 确认活动视口和工作平面。Top／Front／Right 用来校核正投影，Perspective 用来观察空间关系。缩放／旋转视图不移动模型；Zoom 的 Extents／Selected 用来找对象。
3. CPlane 是当前视口的局部绘图坐标；各视口可不同，不等于世界坐标。几何脚本明确使用哪个平面与方向，不能凭屏幕“向上”推断世界 Z。
4. 精确点位用数值、对象捕捉与约束。端点 End、中点 Mid、圆心 Cen、交点 Int 等按任务开启；不要把网格捕捉当对象捕捉。Ortho 约束方向，Gumball 适合交互变换，精确结果仍需数值校核。
5. 普通绝对坐标相对当前 CPlane；需要世界坐标时用 `w` 前缀，相对上一点用 `r` 前缀；实际输入语法按当前提示核实。不要把模型整体归零当作常规准备。

## 选择、命令与组织

- 先选对象再运行命令（预选），或先命令再选对象（后选）；看提示判断何时 Enter。选中高亮不代表类型适合该命令。
- 用界面或真实 GUID 限定目标；全模型 SelAll、Delete 等不适合作为局部自动化的默认范围。锁定／隐藏和图层可用于保护参考对象，结束时恢复所改状态。
- Group 管理选择；Block 管理定义和实例；Join 改变几何连接关系。三者不是同一操作。编辑 Block 定义可能影响所有实例。
- Enter 完成当前输入阶段；Esc 取消当前命令；连续命令先确认上一命令退出。Undo 仅用于已知本次修改，不能盲目撤销用户操作。
- 曲线、修剪曲面、Brep、轻量 Extrusion、Mesh 和 SubD 分别处理。实体通常以闭合边界表示；显示上“有面”不证明水密。

## 常见任务规划

以下是工作建议，不是官方规定的唯一做法：

- 楼板：外轮廓与洞口共面且闭合 → PlanarSrf → 指定方向／厚度挤出 → 查洞口、厚度、闭合性。
- 墙和开洞：可靠封闭墙体 → 构造贯穿墙厚的切割体 → BooleanDifference → 查洞口位置与尺寸。
- 管件／栏杆：中心线及截面 → Pipe 或 Sweep1 → 查半径、端部、弯折与自交。
- 自由曲面：整理截面顺序和方向 → Loft／Sweep2／NetworkSrf 等 → 查边界、接缝与连续性。
