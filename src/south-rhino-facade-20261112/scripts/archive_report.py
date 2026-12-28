from pathlib import Path
import json,hashlib,shutil
from collections import Counter
r=Path('.//artifacts/south-rhino-facade-20261112');p=Path('.//南方某小学');saved=json.load(open(r/'saved-verification.json'));model=Path(saved['path']);saved['sha256']=hashlib.sha256(model.read_bytes()).hexdigest();base=p/'20261105-多层建模-第4次修改.3dm';assert hashlib.sha256(base.read_bytes()).hexdigest()=='b2cca2d2bbed40de30d9e316bd7979da71b5e6e3a2a532d9f59a46f9cf5f618d';saved['baseline_sha256_unchanged']='b2cca2d2bbed40de30d9e316bd7979da71b5e6e3a2a532d9f59a46f9cf5f618d';(r/'saved-verification.json').write_text(json.dumps(saved,ensure_ascii=False,indent=2),encoding='utf-8')
text='''# 南方某小学：多层Rhino补充立面

基准：20261105-多层建模-第4次修改.3dm。沿用其墙柱、楼板、门窗、场地和独立宿舍层高，本次仅追加立面；非从零重建，不以SU主体替换Rhino主体。原基准文件SHA256未变，模型内原110093对象几何CRC及图层保持；原图层颜色、可见与锁定状态不改。

## 适配方法与结果

1. 参考邮箱UID163的SU立面，对应SU主体的柱网，按原尺度映射至Rhino。恢复SU的1.17599453°平面偏转，XY不缩放、不镜像。110个SU去重柱位中94个对应Rhino柱位在100mm内，57个在10mm内；94个匹配点中位残差约0.0525mm，95分位约49.975mm。不能把全部94点称为完全重合，较大残差包含源设计差异。
2. 立面按教学楼/宿舍分别适配楼层，保留水平饰带≤950mm构件的竖向截面厚度并重新定位；较高构件按楼层分段改变高度。XY截面不整体放大。分段映射会调整跨层构件的局部高度，不声称恢复原SU的原始全部尺寸。
3. 教学楼参考SU楼面Z为26924.396/31724.396/35524.396/39324.396/43124.396/46924.396/50424.396，映射至Rhino0/4800/8600/12200/15800/19400/23000mm。宿舍SU参考26924.396/31724.396/36224.396/39824.396/43424.396/47024.396/50624.396，映射至0/3600/7200/10800/14400/18000/21600mm。源楼面依据柱网与主水平楼面面积峰值判读，全部映射写入facade-adapted.json；不反向修改既有Rhino楼层。
4. 1640个新增实例：教学楼712、宿舍928，350份复用几何定义。1492个封闭Brep实例、79个闭合Mesh实例、67个开放Brep实例、2个开放Mesh实例；全部定义有效。开放面沿用参考中的面表达，不把开放面宣称为实体。原网格能可靠转成有效Brep且保留闭合性的才转换；复杂部分保留Mesh。
5. 保留SU分格、竖向细格栅、水平饰带、框板和绿色点缀；层为AI建模::立面::<栋>::<楼层>::<类型>，来源路径/定义/标高适配方法写入UserString。未把SU主体、site周边或辅助点线导入成果层；已有REF::text保持关闭。材质使用参考记录的颜色，不承诺全部纹理贴图复原。

## 与Rhino主体的接合检查

用当前Rhino墙柱板等1430个直接构件的显示网格作为几何参考，对立面实际表面取点求点面距离：984个实例最小采样距≤50mm、428个50–200mm、224个200–1000mm、4个>1000mm。此为有限采样及主体网格近似，不是完整实体净距或施工节点审查。门窗Block未当作主体支承几何。

对4个大间隔构件再次加密采样，并检验与新立面组合的接触：ID6与ID7约0.00004mm，1676与1685、1696与1695、1705与1704有采样接触；相邻件至主体采样距离分别约138.55/152.78/0.0523/0.0523mm。说明它们属于连续立面组合，不能单凭某个直接件距原主体较远就删掉或移位。没有凭空补钢连接件，也未完成工程锚固验证。

立面总包围范围：X18246.72–101047.81、Y28474.23–103816.80、Z−1100–23950mm。新增立面仅按给定SU设计覆盖其对应建筑面；未向源SU未表达的场地边界、运动场和低层附属区域随意添加饰面。高于原屋面的框板按SU相对高度保留，原Rhino屋面和柱高未改。

## 文件核验与审阅

正式3dm共111733场景对象、779个全部组件定义（其中本次新增350）；单位mm、公差0.01mm。另存后File3dm重读：原110093对象无丢失、几何CRC及原层未变；本次1640实例GUID、CRC、来源字段及成果层回读一致。原项目基准SHA256未变。

05/06为选中1640实例后Zoom Selected并ViewCaptureToClipboard的Perspective/Top；07/08为取消高亮的清晰透视/顶视；09反向、10宿舍局部。清晰图使用独立审阅显示模式隐藏网格边，不改源对象或层色。原模型黄墙、蓝栏杆与场地颜色保留，因此呈现与SU灰色主体不同。

建模脚本、原始适配数据和验证记录在工作区artifacts/south-rhino-facade-20261112；本次未使用GH。未自动发送本版邮件，原有已发送分析模型是另一个文件。
'''
(r/'立面适配说明.md').write_text(text,encoding='utf-8');dest=p/'20261112-多层立面建模';dest.mkdir(exist_ok=True)
for name in ['立面适配说明.md','立面适配构件对应表.csv','saved-verification.json','document-check.json','assembly-contact-check.json','outlier-refined.json','registration-candidates.json','facade-definition-checks.json']+[x.name for x in r.glob('0[5-9]-*.png')]+[x.name for x in r.glob('10-*.png')]:
 shutil.copy2(r/name,dest/name)
check=p/'南方某小学-建模清单.md';old=check.read_text();old=old.replace('清单版本：1.1 · 更新日期：2026-11-09','清单版本：1.2 · 更新日期：2026-11-12');old=old.replace('- 当前接续基准：[20261105-多层建模-第4次修改.3dm]', '- 原建筑主体基准（补立面前）：[20261105-多层建模-第4次修改.3dm]',1)
entry='- 当前带立面接续基准：[20261112-多层立面建模-第1次修改.3dm](<'+str(model)+'>)。在建筑第四版上仅追加1640个立面实例；SHA256 `'+saved['sha256']+'`。墙柱板及门窗标高继续按下文第四版，新增立面按栋映射，不能将SU分析文件误作主体基准。\n'
old=old.replace('## 1. 接续入口与最新有效版本\n','## 1. 接续入口与最新有效版本\n\n'+entry,1)
old+='''

## 2026-11-12 多层Rhino补充立面（第四版增量分支）

- 用户要求复刻“SU主体/SU立面＝Rhino主体/Rhino立面”的对应关系；选择在第四版增量补充，不替换主体、不从零重建。
- 柱网保原尺度映射，94/110柱位在100mm内，57在10mm内；教学楼/宿舍分别适配标高。水平薄饰带保持竖向截面厚度，高件按层分段适配。实际参数与限制见20261112-多层立面建模/立面适配说明.md和工作区原始数据，不能将本案例源Z用于其它项目。
- 新增1640实例（教学楼712/宿舍928），350定义；1492封闭Brep、79闭合Mesh、67开放Brep及2开放Mesh，均有效。分层AI建模::立面::<栋>::<层>::<类型>，留SU来源路径；未改变原墙柱板门窗和原层属性。
- 对4个距主体采样>1000mm构件加密复核，找到与相邻立面采样接触，连续组合保留；没有假设其独立悬空而错误移动。未做锚固工程验证，不能把采样接触说成施工节点通过。
- 文件20261112-多层立面建模-第1次修改.3dm另存重读111733场景对象、779总定义、mm/0.01；原110093对象CRC/层及原基准SHA保持。本次未使用GH，未发送新邮件。
- 05/06选中1640实例Perspective/Top，07/08清晰整体，09反向、10宿舍；默认REF::text关闭。后续柱/板或层高修改，需要同步评估立面层映射，不能盲目整组统一Z缩放。
'''
check.write_text(old,encoding='utf-8');print(json.dumps({'model':str(model),'bytes':model.stat().st_size,'sha256':saved['sha256'],'report':str(dest/'立面适配说明.md')},ensure_ascii=True))
