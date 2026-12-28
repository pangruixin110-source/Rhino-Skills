from pathlib import Path
import json,hashlib,shutil,zipfile
r=Path('.//artifacts/south-rev4-20261105');src=Path(json.load(open(r/'saved.json'))['path']);dst=r/src.name;assert not dst.exists();shutil.copy2(src,dst)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
a,b=sha(src),sha(dst);assert a==b
note='''南方某小学 第四次修改（第三版原模型上局部修订）
1. 柱高按所在层层高挤出，638根均校核；替代此前固定4800mm规则。
2. 宿舍六层各3600mm，本次按首层±0，楼面0/3600/7200/10800/14400/18000，屋面21600mm；教学楼原标高保持。此起点已在对话中说明，未得到另一个起点的补充。
3. 宿舍与教学楼楼板分区控制标高，同标高宿舍补板先融合为连续板；面层200、结构100mm，内洞保留。连接处按不同标高分开；没有增设CAD未示的转换楼梯。
4. 按CAD补建3F–6F共36樘1400mm双扇推拉门，72个封闭门扇，净高2200；门洞净空和门上墙已核验。宿舍窗台900，窗高1750，窗顶在梁下。
5. 2112个模型物件，898个封闭有效实体，142墙体内部采样通过；1122个未修改模型物件及全部原CAD参考、原图层属性通过回读比较。REF::text默认关闭。
6. 所附宿舍局部图为检查内部临时隐藏屋面，最终3dm已恢复屋面。
本次评估采用局部修改，并将柱高、推拉门、分区楼板、布尔实体朝向/体积校验经验写入rhino-operation及更新日志，旧成功代码保留。
'''
(r/'第四版修改说明.txt').write_text(note+'\nSHA256: '+a+'\n',encoding='utf-8')
z=r/(dst.stem+'.zip');assert not z.exists()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as f:
 f.write(dst,dst.name);f.write(r/'第四版修改说明.txt','第四版修改说明.txt')
rec={'desktop':str(src),'artifact':str(dst),'bytes':src.stat().st_size,'sha256':a,'zip':str(z),'zip_bytes':z.stat().st_size};(r/'archive.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2));print(json.dumps(rec,ensure_ascii=False))
