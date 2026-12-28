import hashlib,json,shutil
from pathlib import Path
import rhino3dm
w=Path.cwd()
folder=Path.home()/'Desktop/rhino建模文件/南方某小学'
src=w/'perimeter-candidate.3dm'
dest=folder/'20261203-南方某小学围墙合并-第1次修改-Rhino8.3dm'
record=json.loads((w/'qa.json').read_text())
assert record['failed']==[] and record['archive_version']==80
with src.open('rb') as source,dest.open('xb') as target:
    shutil.copyfileobj(source,target,1024*1024)
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
digest=sha(dest)
assert digest==sha(src)
f=rhino3dm.File3dm.Read(str(dest))
assert f.ArchiveVersion==80 and len(f.Objects)==record['existing']+record['added']
publication=dict(path=str(dest),archive_version=f.ArchiveVersion,sha256=digest,bytes=dest.stat().st_size,objects=len(f.Objects))
(w/'publication.json').write_text(json.dumps(publication,ensure_ascii=False,indent=2))
p=folder/'南方某小学-建模清单.md'
text=p.read_text()
(w/'项目清单-合并前.md').write_text(text)
import re
text=re.sub(r'^清单版本：[^。]*。','清单版本：1.28 · 更新日期：2026-12-03。',text,count=1,flags=re.M)
key='## 1. 接续入口与最新有效版本\n'
assert text.count(key)==1
summary=f'- 当前完整接续（围墙合并，待审阅）：[{dest.name}](<{dest}>)。Rhino 8 格式，SHA256 `{digest}`，{dest.stat().st_size} 字节。以 20261202 运动场分区及宿舍重建第3次修改为增量基准，新增围墙 1442 个实体，原 7471 个文件对象逐一通过回归。'
text=text.replace(key,key+'\n'+summary+'\n',1).replace('当前最新优化接续模型（Rhino9小体积版，待审阅）','历史优化接续模型（Rhino9小体积版，待审阅）',1)
text+='''

## 20261203 围墙建模与合并

- 邮件主题《20261203 围墙》，QQ 收件箱 UID187，附件 `20261203 围墙.3dm`，SHA256 `30a4f26f3d3d8b6f4ad23ed77836ab83c88567b7d7b4923c174780ec63879537`。用 168200×118800 图框归位，围墙 CAD 平面图位移 X−1995357.708698、Y+2088205.822548 mm。
- 北侧、西侧按立面区分实体柱墩、基座与金属栏杆。北侧按立面保留 11 跨透空构造，东端余段按实体基座处理；西侧内返贴合原地形坡面。东南段保留实际双线轮廓和折点，匹配的东侧立面透空段与南侧入口栏杆单独建模，现有门卫和场地不改。
- 东南无对应独立标高处按相邻立面控制点和既有地形取值，作为本轮审阅定位。此文件以目前平立面几何建模，图纸中与原建筑立面重叠的背景线没有作为围墙重复生成。
- 成果按 `AI建模::景观围墙` 分实墙或基座、柱墩、横框、金属竖杆。1442 个新封闭实体通过重读检查，原 7471 个文件对象、原图层及 119 个块定义回归通过。证据位于本地项目工作目录 `artifacts/south-perimeter-20261203`。
'''
p.write_text(text)
print(json.dumps(publication,ensure_ascii=False,indent=2))
