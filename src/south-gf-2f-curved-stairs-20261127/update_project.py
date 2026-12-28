from pathlib import Path
import json,shutil
w=Path(__file__).resolve().parent;p=Path.home()/'Desktop/rhino建模文件/南方某小学/南方某小学-建模清单.md';s=p.read_text();backup=w/'建模清单-修改前.md'
if not backup.exists():shutil.copy2(p,backup)
P=json.loads((w/'package.json').read_text());D=json.loads((w/'drive-delivery.json').read_text());E=json.loads((w/'email-delivery.json').read_text());assert E['status']=='accepted_by_smtp'
if 'UID180 GF升板及弧形楼梯更新（v1.25）' in s:raise RuntimeError('already recorded')
s=s.replace('清单版本：1.24','清单版本：1.25',1).replace('- 当前唯一最新接续模型（楼梯、扶手和栏杆按座独立分组）：','- 历史接续模型（楼梯、扶手和栏杆按座独立分组）：',1)
entry=f'''- 当前唯一最新接续模型（UID180新222图，GF升板及弧形楼梯更新）：[{Path(P['desktop_model']).name}](<{P['desktop_model']}>)。SHA256 `{P['model_sha256']}`。GF−4500/−3100、2F4800/5400；更新5板、共边封墙与梯坡、1F完整平台、2F→1F真实圆弧楼梯、3F大台阶和配套栏杆。最终6058对象；71旧目标移除、147新件，5911原对象不变，含本人1050/宿舍309。GF保留BG01出口上方开洞。CAD270踏面保留，大阶450高/900进深，小阶150高/300进深，末级余差见本次记录。模型与GH已保存，Rhino正常关闭，待用户审阅；第1至5次为内部检查点。\n\n'''
s=s.replace('## 1. 接续入口与最新有效版本\n\n','## 1. 接续入口与最新有效版本\n\n'+entry,1)
record=f'''\n\n## 20261127 UID180 GF升板及弧形楼梯更新（v1.25）

- 基准为独立分组第3次，SHA4b727afec64f36247ebc1284d39edf4972b0b645cc6dbc054d269b524845e268；源图为最新有效邮件UID180的222.dwg，46466字节，SHA90a1cb82fd894a139894750a078db22084b0aa0473042336d48d37876dc314bb。撤回UID179不使用。本人建模与宿舍和其他墙门窗柱不动。
- 更新GF低/高板−4500/−3100，1F0，2F低/操场4800/5400，厚120；原洞保留，新院落按本轮CAD。GF升板按用户确认保留BG01出口实际投影上方约9.47554m²开洞，原楼梯不动。GF1组、2F6组共边墙止于高板底，由板侧封完高差，不跨梯坡口。
- GF两长段为单跑宽台阶而非往返坡道；最终纠正尺寸为大阶高450/进深900，两侧150/300。GF大阶最后500，小阶最后200收至−4500。两宽段共享中间小梯及宽踏面，按实际连通体成1组；东北L梯9面带连接−3100→−4500。
- 1F花园梯0→1500，9踏面+完整上平台，10高差×150，实心。2F旧两处270短梯与南长梯及旧坡道保持，旧中短梯按CAD181改6000长、升600的坡道。新增弧形楼梯4.8→0，32×150，分两段16×270及1800平台，保持真实圆弧；用户严格保留CAD270，不改300。
- 3F按新CAD34区：8600→5400，大阶450/900，小阶150/300，舞台6350；末侧小阶6200/6050/5900/5750，最后350接操场。末级L形两臂均按真实外部前缘补踢面，不以包围盒/minV误补内边，短端面由侧板保留。2F/3F饰面上10、仅下行前缘鼻口10；开放底部仍有遮梁侧板。
- 适用直边调用StairsGen原源码及既有CadPrism适配；圆弧为原生Rhino精确Trim/扫略适配，不将弧段折线化。15条连续封闭扶手、15分支1279竖杆；GH保留原17组件和110间距/半径5/20边Cap，杆长按本轮真实踏面落脚持久化，换轨道须重算。GH SHA{P['gh_sha256']}。
- CAD块内leaf几何必须乘实例路径变换后对位。实际控制线网0.05mm阈值下漏/多线0；GF源端0.669445mm尾巴按另一原CAD边交点截断并披露。实际曲线楼板比较最大0.004975mm，曲线实体保留55弧边。96新封闭实体有效零裸边，4开放梯体与侧板连接非流形0；1279杆实际脚点及885扶手轨道采样通过；24处梯坡板面接口通过。
- 23新组132可见成员逐组原生SelGroup验证，15参考轨道隐藏独立。修复上一分组版3个楼梯子层ParentLayerId未持久化问题：保留GUID/样式的脱离副本，删除旧Layer再Add并映射对象索引，写盘重读核验真实父子关系；不是仅内存CommitChanges。范围外5911原对象几何、公开属性、UserString、原分组与图层GUID语义保持。
- 最终第6次Rhino8文件格式，实际宿主Rhino9.1保存并重读6058对象；不声称Rhino8宿主实测。Perspective/Top选中Zoom Selected及ViewCaptureToClipboard、GF/弧形/3F/平台细部与4组CAD叠图已归包。模型、GH、ZIP桌面字节一致，本次Rhino54244正常应用Quit退出并核进程结束。证据artifacts/south-gf-2f-curved-stairs-20261127/。本轮不发布新云技能。
- 交付：ZIP {P['bytes']}字节，SHA{P['sha256']}；Drive元数据名称/大小/父目录校验通过：{D['url']}。邮件包含完整下载链接、直接GH/截图/组表，REDACTED，Message-ID {E['message_id']}；不是声称全模型直接作为邮件附件。
'''
p.write_text(s+record)
m=Path('memory/2026-11-27.md');old=m.read_text();m.write_text(old+f'\n- UID180最新222图更新完成：GF−4500/−3100、2F4800/5400及1F板，BG01出口上方开洞经用户允许保留。GF/3F大阶最终450高900进深（撤销误选900/450），小阶150/300，末级余差GF大500/小200、3F350；弧形2F→1F保留CAD270及真实圆弧，32×150。完整第6次6058对象，5911范围外不变（本人1050/宿舍309），23新组实际选择、24接口、CAD/原生构造核验通过；GH15路径1279杆保存重开。模型SHA{P["model_sha256"]}，桌面归档，Rhino54244正常关闭。主清单v1.25。Drive {D["url"]}；下载链接+GH截图CSV邮件SMTP接受{E["message_id"]}。证据artifacts/south-gf-2f-curved-stairs-20261127/。本轮未发布云技能；File3dm父层需脱离副本删添保持GUID并重映射索引、写盘重读，不能只信内存父层。\n')
print('Project v1.25 and daily memory updated')
