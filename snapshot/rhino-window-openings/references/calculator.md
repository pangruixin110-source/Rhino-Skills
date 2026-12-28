# 标高计算脚本

`window_levels.py`为纯Python，不连接Rhino、不修改模型、不发送文件。每行明确提供本栋的`base`和`upper`，不会跨栋推断上层，也不自动改变楼层表。

```json
{"rows":[
  {"building":"教学楼","floor":"2F","base":4800,"upper":8600},
  {"building":"教学楼","floor":"1F","base":0,"upper":4800,"sill":0},
  {"building":"宿舍","floor":"3F","base":8600,"upper":12200,
   "mode":"fixed-size","sill":1200,"height":1200},
  {"building":"特殊窗","floor":"局部","base":0,"upper":4800,
   "mode":"preserve","bottom":450,"top":2700}
]}
```

- `relative`为普通计算模式：`sill`与`head_drop`逐行覆盖调用者传入值；无覆盖则使用调用参数。
- `fixed-size`：窗底由本层+sill，窗顶由窗底+height；用于已确认的专用窗，不混用普通梁底公式。
- `preserve`：输出测得的现状上下Z并标为不变，不计算新位置。特殊跨层窗可保留，不能由此授权重建。

```sh
python /.codex/skills/rhino-window-openings/scripts/window_levels.py \
  input.json new-output.json --sill 900 --head-drop 830
```

命令要求显式偏移参数，输出路径必须不存在。输入非有限数、上层低于本层、负偏移、非正窗高或普通窗超出楼层时失败。没有屋面/上层标高时不能猜高度，应补全依据或保持该窗不动。

计算仅生成标高表；几何处理还需真实窗bbox、对应墙域和范围外对象基线，不能直接把表中的楼层应用到所有同名对象。
