import hashlib,json,shutil
from pathlib import Path
import rhino3dm as r
w=Path('rev2')
qa=json.loads((w/'qa.json').read_text())
assert qa['passed'] and qa['archive_version']==80
prior=json.loads(Path('publication.json').read_text())
folder=Path(prior['path']).parent
target=folder/'20261203-南方某小学围墙合并-第2次修改-Rhino8.3dm'
candidate=w/'candidate.3dm'
def sha(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
with candidate.open('rb') as source,target.open('xb') as dest:
    shutil.copyfileobj(source,dest,1024*1024)
digest=sha(target)
assert sha(candidate)==digest
f=r.File3dm.Read(str(target))
assert f.ArchiveVersion==80 and len(f.Objects)==qa['original_objects']+sum(qa['new_curves'].values())
p=folder/'南方某小学-建模清单.md'
s=p.read_text()
(w/'项目清单-修改前.md').write_text(s)
s=s.replace('清单版本：1.28','清单版本：1.29',1).replace('当前完整接续（围墙合并，待审阅）','历史接续（围墙合并第1次）',1)
k='## 1. 接续入口与最新有效版本\n'
summary=f'- 当前完整接续（围墙铝拉网分隔，待审阅）：[{target.name}](<{target}>)。Rhino 8，SHA256 `{digest}`。复用用户白色铝拉网模型，南侧12条及北侧6条分隔线；原8913个文件对象回读比对一致。'
s=s.replace(k,k+'\n'+summary+'\n',1)
s+='\n\n## 20261203 围墙第2次修改：铝拉网分隔\n\n- 复用本人建模::立面::白色铝拉网现有网面。南侧分隔沿原南立面竖线定位，贴近折角的一处分隔直接使用原折边；北侧附件立面未见该网面单独竖向分格，参照南立面约4 m模数，在北面28.49 m主直段等分7格。分隔线贴合网面，全高6000 mm，单列 AI建模::景观围墙::铝拉网分隔线。\n'
p.write_text(s)
(w/'publication.json').write_text(json.dumps(dict(path=str(target),sha256=digest,archive_version=80,objects=len(f.Objects)),ensure_ascii=False,indent=2))
print(target)
