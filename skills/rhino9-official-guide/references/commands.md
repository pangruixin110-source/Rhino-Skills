# 命令速查

来源：[Rhino 9 命令总表](https://docs.mcneel.com/rhino/9/help/en-us/commandlist/command_list.htm)。这里是任务索引，不是完整选项手册。命令详情从总表点击；不要假定每个命令对应同名独立网页。

| 任务 | 候选命令 |
|---|---|
| 查询与帮助 | Help、Commands、CommandList、What |
| 视图和工作平面 | Zoom、Pan、SetView、NamedView、CPlane |
| 精确辅助 | Osnap、Ortho、Gumball |
| 图层和属性 | Layer、Properties、MatchProperties |
| 筛选与保护 | SelCrv、SelSrf、SelPolysrf、Hide、Show、Lock、Unlock |
| 线与轮廓 | Line、Polyline、Rectangle、Circle、Arc、InterpCrv |
| 曲线整理 | Join、Split、Trim、Extend、Offset、CurveBoolean、Fillet |
| 变换与复制 | Move、Copy、Rotate、Scale、Scale1D、Scale2D、Mirror、Orient、Array、ArrayPolar |
| 建面 | PlanarSrf、Loft、Sweep1、Sweep2、Revolve、NetworkSrf、Patch |
| 拉伸与体块 | ExtrudeCrv、ExtrudeSrf、Box、Cylinder、Sphere、Pipe、Cap |
| 实体编辑 | BooleanUnion、BooleanDifference、BooleanIntersection、BooleanSplit、FilletEdge、ChamferEdge |
| 边界与投影 | DupBorder、DupEdge、Project、Pull、Section、Contour |
| 网格与 SubD | Mesh、CheckMesh、ReduceMesh、QuadRemesh、ToSubD |
| 诊断和测量 | Check、SelBadObjects、ShowEdges、Dir、Distance、Length、Area、Volume、BoundingBox |
| 出图和保存 | Make2D、ClippingPlane、Layout、Detail、Dim、ViewCaptureToFile、SaveAs、Export |

## 需要特别核实的语义

- [Join](https://docs.mcneel.com/rhino/9/help/en-us/commands/join.htm) 连接边界，不自动补齐真实缺口；Join 成功不代表封闭实体。Group 不是 Join，Join 不是布尔并集。
- [PlanarSrf](https://docs.mcneel.com/rhino/9/help/en-us/commands/planarsrf.htm) 需要共面边界；完全包含的内环可作为洞。部分重叠轮廓不能当作自动合并的楼板区域。
- [ExtrudeCrv](https://docs.mcneel.com/rhino/9/help/en-us/commands/extrudecrv.htm) 的 Solid 依赖闭合共面输入；显式确定 Direction、BothSides、Solid、DeleteInput。结果可能是轻量挤出对象，不必强行转换为 Brep。
- [BooleanDifference 等](https://docs.mcneel.com/rhino/9/help/en-us/commands/booleanunion.htm)：减法先选被减对象，再选切割对象。注意 DeleteInput／DeleteCutters，开洞后检查切割体是否贯穿，别只看命令返回值。
- [ShowEdges](https://docs.mcneel.com/rhino/9/help/en-us/commands/showedges.htm) 区分裸边和非流形边；闭合仍需结合 Check、有效性与任务尺寸验收。
- Project 是方向投影，Pull 是向目标曲面拉近；选择前核实用户要的映射关系。
- Rhino 9 新增与变更命令从[官方清单](https://docs.mcneel.com/rhino/9/help/en-us/commandlist/newinrhino9.htm)按需查，例如 ArrayCrv、CommandMode；不要把旧教程的所有命令／选项当作新版行为。
