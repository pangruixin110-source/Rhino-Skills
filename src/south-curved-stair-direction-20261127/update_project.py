from pathlib import Path
import json,shutil
w=Path(__file__).resolve().parent;a=json.loads((w/'archive.json').read_text());j=json.loads((w/'validation.json').read_text());e=json.loads((w/'email-delivery.json').read_text());assert e['status']=='accepted_by_smtp'
p=Path.home()/'Desktop/rhino建模文件/南方某小学/南方某小学-建模清单.md';s=p.read_text();assert '清单版本：1.25' in s
if not(w/'建模清单-修改前.md').exists():shutil.copy2(p,w/'建模清单-修改前.md')
s=s.replace('清单版本：1.25','清单版本：1.26',1).replace('- 当前唯一最新接续模型（UID180新222图，GF升板及弧形楼梯更新）：','- 历史接续模型（UID180新222图，GF升板及弧形楼梯更新）：',1)
entry=f"- 当前唯一最新接续模型（首层至二层弧形梯上下端纠正）：[{Path(a['full']['path']).name}](<{a['full']['path']}>)。SHA256 `{a['full']['sha256']}`。基于UID180更新最终第6次，只将原弧形梯高低端对调，XY/CAD不变；沿+X从0上升至4800，32×150，约270踏面及1800中平台保留。梯体、侧板、上10mm饰面/下行−X鼻口10mm、扶手及227竖杆同步重建。原53目标替换54，其余6005几何属性不变，最终6059对象。完整模型仅本地保存；按本次要求邮件直接附单独楼梯第2次，不附整栋。\n\n"
s=s.replace('## 1. 接续入口与最新有效版本\n\n','## 1. 接续入口与最新有效版本\n\n'+entry,1)
rec=f'''\n\n## 20261127 弧形楼梯上下端纠正（v1.26）

- 用户指出首层通往2层的楼梯做反，要求高低端对调并只发送这座楼梯。撤销UID180第6次曲梯沿+X下降的错误方向，现沿+X上升0→4800；不是旋转XY或整体Z镜像。原CAD真圆弧、33水平区域、两跑270进深及1800平台、32×150高差保持。
- 重新生成向上10mm饰面及−X下行鼻口10mm；侧板位于梁包络下方、保留开放底部，中平台侧板底水平；扶手用原截面Sweep1+Cap重新计算高度，不能将扶手或饰面整体镜像倒置。GH原17组件、110/1100/5/20Cap参数保持，2路径227杆逐杆重算实际踏面脚点，重开求解通过。
- 原生保存文件33实际修剪水平面与CAD区域逐一比对，55弧边保留；35封闭饰面/扶手有效零裸边，开放梯体侧板连接非流形0。227脚点到实际保存的修剪顶面最大距离4.025e−7mm。BrepFace本身bbox可能包含底层未修剪平面，应DuplicateFace后查真实bbox；ClosestPoint落在极小端点误差下的Exterior不能直接当悬空，用修剪Brep实际最近距离确认，不放宽CAD外形。
- 完整模型原53曲梯目标替换54，其余6005对象几何CRC、公开属性、原组及图层GUID语义不变（含本人、宿舍、板洞/墙/其他梯）。独立件54对象中52可见、2隐藏轨道，9层、楼梯/扶手/栏杆3组，逐组实际SelGroup一致；净化不带整栋对象和无关块定义。保持项目世界坐标，导入前删除旧曲梯及其扶手栏杆避免叠加。
- 最终独立第2次SHA{a['single']['sha256']}，{a['single']['bytes']}字节；完整第2次SHA{a['full']['sha256']}；GH第1次SHA{a['gh']['sha256']}，均桌面归档一致。Rhino8文件格式，Rhino9.1宿主实测；两视角ZoomSelected/ViewCaptureToClipboard及未选中细部保存，Rhino68635保存会话后正常close_slot并核进程结束。
- 本次仅单独楼梯云端归档，大小/名称/父目录回读通过：[private] 。REDACTED，SMTP已接受，Message-ID {e['message_id']}。没有发送整栋模型；完整本地版用于后续接续。待用户审阅，不沿用前版验收；本轮未发布技能更新。证据artifacts/south-curved-stair-direction-20261127/。
'''
p.write_text(s+rec)
m=Path('memory/2026-11-27.md');old=m.read_text();m.write_text(old+f"\n- 用户纠正首层至二层弧形楼梯上下端反了；保持CAD XY真圆弧，改沿+X从0升至4800、32×150，270踏面/1800平台保持；重新生成侧板、上10mm饰面/下行−X鼻口10mm、扶手及227杆。单独第2次54对象、3独立组，实际脚点到修剪顶面最大4.025e−7mm。完整第2次6059对象，其余6005几何属性不变；模型和GH桌面保存，Rhino68635正常关闭。邮件直接附独立楼梯3dm+预览，SMTP接受{e['message_id']}。独立SHA{a['single']['sha256']}，完整本地SHA{a['full']['sha256']}，主清单v1.26。仅独立件归档Drive[private]。证据artifacts/south-curved-stair-direction-20261127/。不将前版错误方向再接续；本轮未发布云技能。\n")
print('Project v1.26 and daily memory updated')
