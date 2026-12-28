# 脚本接口

`plan_stages.py`在本地Python中使用Shapely 2，`planar_solids.py`在真实Rhino的Python中导入RhinoCommon。二者不安装依赖、不改项目或源对象。缺依赖时先检查已有环境，按授权解决，不擅自全局安装。

## 标高材料区域 → 外壳计划

每个标高段提供局部XY材料多边形，不是房间边界；外环/孔洞均为显式闭合的二维点列：

```python
levels = [{"z0": 0, "z1": 300, "polygons": [{
    "outer": [[0,0],[4000,0],[4000,3000],[0,3000],[0,0]],
    "holes": [[[1000,1000],[2000,1000],[2000,2000],[1000,2000],[1000,1000]]]
}]}]
component = plan_stages(levels)
```

高度段按Z有序且连续；空材料段用`polygons: []`表达。输入自交、重复重叠材料、倒置高度、空体积均报错，不自动改形。

组件输出：`levels`、`caps[{z,polygons}]`和`expected_volume`。底顶使用实际材料区，过渡高度使用上下材料双向差集，避免内部重复盖。

CLI：

```sh
python /.codex/skills/rhino-planar-solids/scripts/plan_stages.py input-levels.json new-component.json
```

输入可为高度段列表，或含`levels`键的对象。输出路径必须不存在。

## 在Rhino内生成

通过当前控制技能发现实际实例、绑定实际文档；用`importlib.util.spec_from_file_location`导入本技能脚本，不把旧案例pipeId或文档序号写死。

```python
breps, report = module.build_staged_shell(component,
    origin=(model_origin_x, model_origin_y, floor_z),
    tolerance=doc.ModelAbsoluteTolerance,
    expected_solid_count=1)
```

`origin`为最后的XYZ平移；component中Z为局部高度。确实分离的墙岛可传实际数量或省略，不强制所有项目只有一个实体。构造函数返回内存对象，调用方核验门窗采样与报告后再按目标GUID添加或替换。

```python
brep, report = module.extrude_profile(closed_straight_profile,
    Rhino.Geometry.Vector3d(0, stair_width, 0),
    tolerance=doc.ModelAbsoluteTolerance)
```

剖面需平面、闭合、每段直线；向量不能位于剖面平面中。函数不修改源曲线。带孔XY板使用材料区接口，不把孔环当作另一个实心剖面。

`audit_solid`只检查一个Brep；完整任务还要审阅独立位置取样和范围外对象保护。相对体积阈值默认1e-6，绝对阈值为公差³；不能为了失败结果随意增大。

## 维护回归

- `python scripts/verify.py --fixtures /新路径/fixtures.json`：离线规划、解析面积体积及非法输入检查。
- Rhino内导入`verify.py`并调用`run_native(fixtures)`：带孔板、门窗分段墙、两独立实体、闭合楼梯剖面、空洞取样及错误输入拒绝。只创建内存几何，不写文档。
- 有实际复杂案例时额外调用`build_staged_shell`回归，不把简单方盒通过当作真实墙已验证。


## 共享质检接口（2026-11-25升级）

`create_planar_cap(polygon, z, tolerance)`：直边合法材料多边形→单面Brep与面积/内环报告。先单外环建面，再显式加每个Inner环，独立鞋带公式核净面积及孔内不覆盖。输入的自交、包含与重叠关系由离线planner核验；它不是任意非法轮廓修复器。真实曲线不能为调用它折线化。

`audit_solid(..., expected_surface_area=None)`：新增表面积结果和可选独立表面积依据；旧调用位置参数保持。内核自动比较Join及共面合并前后表面积，不能以同体积接受额外内部面。

```python
columns = [{"id": "room-A", "xy": [world_x, world_y],
            "z0": floor_z, "z1": wall_top_z}]
report = module.audit_air_columns(all_relevant_wall_breps, columns,
                                  tolerance=doc.ModelAbsoluteTolerance)
# 或生成时直接传入，columns已经是最终世界坐标：
breps, report = module.build_staged_shell(component, origin=origin,
    tolerance=working_tolerance, air_columns=columns)
```

空柱检查3个高度内部点及范围内所有水平面覆盖，可发现体积抵消但仍存在的膜片。`raise_on_failure=False`仅用于收集诊断，返回passed/失败位置；不能把未抛异常当通过。空区边界点会明确报歧义，应选择源图已知空区内部位置。只传需检查的构件，如墙体，不能把应存在的楼板/吊顶一起当多余膜片；同一墙的所有实体都要传，不能只取第一个。

`verify.run_quality_regression()`：读取随包的真实失败轮廓，核显式封面、完整墙壳、空区、错误填实和两个相反水平膜片。只在内存运行；不会写模型或改变文档。`quality-verification.json`记录实测版本和边界，Rhino9实测与Rhino8格式回读不等于Rhino8宿主执行。
