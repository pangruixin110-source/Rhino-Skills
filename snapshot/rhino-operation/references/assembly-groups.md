# 建筑构件分组与图层

用于用户要求便于选取、按部件分组或纠正旧Bake混组的任务；不改变实体几何。南方某小学明确要求楼梯、扶手分别成组，竖杆栏杆也独立。其他工程按其实际要求确定粒度，不把本项目组数和层名推广为全局默认。

## 分组范围

按栋别、楼层、楼梯编号建立组。一座楼梯的梯体、平台、侧板和饰面同组，扶手实体另组，竖杆栏杆另组；隐藏轨道不参加实体组，放独立隐藏参考层。不能将全楼全部楼梯成一个大组。优先用来源元数据/已核GUID绑定同一楼梯，不用枚举顺序、包围盒近邻或旧CAD数组索引配对；不同构件元数据的core/assembly可能带轨道后缀，应核对规范化映射。

仅改用户授权对象。目标对象的旧跨类别组会使点击楼梯连带选扶手；从目标属性RemoveFromAllGroups后重新归入对应组，非目标成员和旧组表保留。不能删除含非目标成员的整组。用户保护图层中的物件保持；“所有楼梯”应先列出实际AI/用户构件边界，不因重组修改本人建模几何。

## 图层与API

已有对应部件层优先复用。需要楼梯整体层选择时，可在既有AI父层下增“楼梯”父层，将梯段/侧板/饰面子层改ParentLayerId，保留它们的Id及样式；扶手/栏杆为独立同级部件层。独立参考层用IsVisible=False及SetPersistentVisibility(False)，保留路径原隐藏属性。不要移动无关墙门窗板或修改无关图层颜色。

RhinoDoc可用Groups.Add(name, ids)；File3dm用AllGroups.AddGroup()取得索引，再AllGroups.FindIndex(index).Name赋名，成员在ObjectAttributes.AddToGroup(index)。Rhino.DocObjects.Group不能按零参数构造。合并文件时显式重映射组表，源GroupIndex整数不构成组身份。

## 验证与交付

- 保存并重读，对照所有对象GUID与几何CRC。分组任务不应改变几何数量、位置或形状；属性只允许已列出的目标组关系、参考路径层归属，以及明确的图层父子关系变更。保留旧锁定/隐藏、UserString、材质、实例定义。
- 比较组实际成员集合与计划GUID集合；每个可选部件仅有预期类别关系。实际Rhino逐组_SelGroup后枚举选择对象，验证无漏选、无跨楼层或跨类别串选，不只统计GroupCount。
- 给出可识别组名（栋别/楼层/楼梯编号/类别）、组清单和楼梯单选/扶手单选截图。第一个组有多个独立实体是允许的，Group不等于Join或BooleanUnion。
- 纯分组不重新求解/烘焙GH；原GH字节保持并说明成品已在完整模型中，避免重复Bake。保存回读、归档和正常关闭仍走既有交付约定。

已验证案例见[20261126–27楼梯源码与分组](../../rhino-stairs/references/cases/20261127-south-source-and-groups.md)。

## File3dm父层持久化修正

仅在内存设置ParentLayerId或调用CommitChanges不能证明File3dm写盘后仍正确。若遇到此类丢失，已验证的处理是：先固定原Layer GUID、样式、父层GUID和对象LayerIndex基线；用Layer.FromJSON(layer.ToJSON(SerializationOptions()))取得脱离表的副本，在副本设置ParentLayerId；AllLayers.Delete传原Layer对象，再Add副本；按保存的GUID找到新Index并重映射该层对象。不要改GUID或丢原样式，也不在枚举对象过程中随手更改所有同名层。

层表重排后原整数Index可能改变；保存重读以层GUID和FullPath及真实父GUID核身份，范围外对象比较按层身份规范化后再比较属性。上版声称层级正确但本日写盘读回发现失败，现以读回结果为准。源对象或引用使删除受限时先诊断，不能强删无关层。这个修复路径为已遇故障的候选，不要求所有正常图层更新一律删添。
