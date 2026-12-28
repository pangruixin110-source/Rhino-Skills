# 诊断与适用边界

| 现象 | 先检查与处理 |
|---|---|
| 要求封闭的实体Join后开口 | 外环/内孔闭合、重复/零长边、段高交接、漏盖；保存裸边和失败输入位置，不直接FillHoles |
| 仅踏面踢面景观台阶有裸边且非IsSolid | 按开放构造验收；回到rhino-stairs核CAD覆盖、平台Z、面积和底部截图，不调用FillHoles封成实体 |
| 多个闭合高度段 | 是否把每段当独立实体封内部整片；按相邻材料差集建外露盖后接合 |
| IsSolid但墙面分段发暗 | 各面IsPlanar、跨折角包裹面、内部共面边；逐直线边成面再MergeCoplanarFaces；单改WireDensity不能修复拓扑 |
| 体积吻合但洞口错 | 独立验证门窗位置/高度和材料/房间点；体积守恒不是空间正确性证明 |
| 少量极薄碎片 | 检查源CAD端点误差、重叠投影与布尔边界；保留最小构造，记录精度依据，不按固定尺寸批删 |
| 旧墙体统计久不返回 | 默认MassProperties可能计算不必要高阶矩；只算体积。已有未决任务先查回执和实际状态，不重放修改；不能默认杀掉有未保存模型的进程 |
| 保存后层数字改变 | GUI可能重排层索引，比较LayerId/FullPath；调查几何CRC差异，不能把所有差异都当缓存忽略 |

脚本定位为直边平面壳，不保证任意CAD都能一次封闭。输入语义、连通性和拓扑不成立时应明确失败。没有经独立验证的自动回退，尤其不把布尔失败后的分段pieces当成功。

## 来源与实测

2026-11-23南方某小学宿舍修正：旧单层Brep虽闭合，131面中80非平面；逐边平面外壳2851面经共面合并为682面，体积116214711100mm³，代表墙1977边无共面内部边。4层墙752门窗、1696材料/房间检查通过；原件几何保持。该数据只为案例，不作其它项目尺寸或数量默认值。

来源：`~.//artifacts/south-dorm-fix-20261123/`中的wall_test.py、qa-report.json、seam-check.json及项目主清单v1.13。新通用脚本另作离线和Rhino内回归，实际验证结果见[实测报告](verification.json)；未测试Rhino8执行时只报告Rhino9实测及Rhino8文件兼容。


## 合并公差与微小原材料区（2026-11-25实测）

南方某小学已有CAD材料轮廓包含密集的圆弧近似直边。该输入已经是折线，不为本技能新增折线化。逐边外壳Join后体积与面积积分吻合，但MergeCoplanarFaces在0.01或0.001工作公差下会合并微小转折并改变体积；0.0001保留了原材料。处理时分别测量合并前/后体积，通过几何诊断选择更细工作公差，文档公差保持，不以放宽体积阈值接受偏差。不能把本案例0.0001作为所有项目默认值。

相邻高度材料区域的投影并集连通，不代表三维墙必然一个连通实体；跨段连接需实际面积接触。原CAD极小材料区仍可能受核内接合影响分离。若用户只修改窗洞，保留这些源材料，逐项核对其原位置、数量和体积；不因体积小自动删除，也不全局取消实体数检查。此次一个源微片5263.5mm³与主墙分离保留，整体材料体积及7884位置探测均通过。案例依据位于工作区artifacts/south-windows-20261125中的diagnosis.json、fragment-check.json、qa-report.json。


## 内环自动分组与抵消膜片（2026-11-25）

已验证的南方某小学墙体案例中，CreatePlanarBreps自动分组漏掉大房间内环，并把该环返回为独立填充面。相反朝向重叠面导致Brep仍有效封闭、体积和房间内部点检查仍通过，但房间上方出现多余平面。因此旧版脚本的通过不包含这类保证。2026-11-25升级后显式内环、封面面积和整体表面积检查已纳入内核；独立房间空区仍需调用audit_air_columns。

当内环排序结果与目标材料不符时，本次已验证：先单外环建面，再用 `brep.Loops.AddPlanarFaceLoop(faceIndex, BrepLoopType.Inner, [holeCurve])` 显式添加每个内环；核IsValid、环数、原生面面积=外环面积减内环面积，以及外壳合并前后总表面积与体积。不要只按返回数组个数或索引表认定孔已保留。不能给自交或非平面非法环强塞Inner；应先检查输入。

在房间实际XY、各水平面Z投影，结合ClosestPoint距离和IsPointOnFace检测覆盖，避免仅靠IsPointInside漏掉抵消膜片。来源为工作区 `artifacts/south-update-20261125/` 的 cap-test.json、explicit-cap-test.json、build_walls.py和最终qa-report.json：177房间内空、367水平面检查通过。内核升级已用该真实轮廓与正反样本在Rhino9.1回归，并另存8格式回读；未进行Rhino8宿主执行，见quality-verification.json。

官方接口：[AddPlanarFaceLoop](https://developer.rhino3d.com/api/rhinocommon/rhino.geometry.collections.breplooplist/addplanarfaceloop)、[CreatePlanarBreps](https://developer.rhino3d.com/api/rhinocommon/type/rhino.geometry.brep/?member=createplanarbreps-rhino.geometry.curve)。
