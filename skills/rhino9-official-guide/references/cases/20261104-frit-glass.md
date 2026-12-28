# 2026-11-04 中洲黄金台大厦：玻璃渐变纠正案例

## 用户要求与纠正
邮件指定两个梯形框内白色完整圆面、Grasshopper滑块和Graph Mapper、最小直径20mm、最短边3/4处水平结束、AI建模分层及桌面项目归档。首版旧GhPython在用户Rhino8中打不开，且仅同行相切；用户要求原生Rhino8组件与跨行相切，并将修改版发往其指定邮箱。

## 失败与修正
- 旧ZuiPythonComponent可在本机运行，不能证明用户端兼容。改为Python3Component，明确Curve hint解决Guid输入的TryGetPolyline错误，保存后用隔离GH_DocumentIO.Open重读求解。
- 首版同行相切、跨行有空隙；调整行距时还曾出现约4.318mm重叠。修正为沿斜框正交基底的刚性三角格点，顶部3行直径80mm，向下缩至20mm。
- 重读副本保留DocumentID，加入DocumentServer并按ID删除旧文档的尝试导致对象查找失败；隔离副本不注册服务器，完成重读和滑块测试。
- 当前会话含17925个上一版圆面；同名AI建模父层Add失败、负索引误挂默认层，并造成叠显。按run_id替换旧成果、复用真实AI父子层，重拍截图并重新保存。未交付的中间模型留在本机案例产物，不纳入最终压缩包。

## 已验证结果（Mac Rhino 8.36.26293.11002）
- 原生组件类型RhinoCodePluginGH.Components.Python3Component，无旧GhPython组件；保存.gh后重读求解无Error，MinD 20→22→20的真实圆径验证通过。
- 32464个有效圆面：左15804、右16660；圆径约20..80mm；同一停止下缘Y=824.9999832137837mm。
- 相切4171对，跨行2385对，593个内部圆各有6个相切邻圆。最小邻圆净距约-2.46e-11mm，最小框边净距约-1.75e-10mm，均属浮点误差。
- 保存重读共32501个对象＝32464新版圆面＋37原框线/分割线，旧run_id数量0，层级正确，全部新版Brep有效。两个源框线几何CRC保持一致；未将此指标扩称37源对象全部CRC逐一比对。

## 验证边界
.gh在同一Rhino进程中通过隔离重读实例验证，不是重启Rhino后的测试；.ghx已导出但未单独重开求解。未验证Windows或其它Rhino小版本。80mm、3密排行、75%深度及停止线位置仅属本项目。

## 本机追溯
原始代码、失败及成功回执在用户工作区`artifacts/rhino-glass-20261104-v2/`：`compatibility-validation.json`、`verify_gh.py.receipt.json`、`delivery-validation.json`、`email-delivery.json`、`delivery-manifest.json`及对应脚本。此相对路径是案例定位信息，不是远程执行前提；插件不打包私人邮件、凭证、模型或临时request_id。
