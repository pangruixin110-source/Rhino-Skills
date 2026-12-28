from pathlib import Path
import sys,json,math,csv,hashlib,shutil
W=Path(__file__).parent.resolve();sys.path.insert(0,str(W/'python-libs'))
import rhino3dm as R,ezdxf
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from shapely import set_precision
shutil.copy2(W/'待核线段.csv',W/'斜向线段保留记录.csv')
j=json.load(open(W/'processed-regions.json'));rep=json.load(open(W/'report.json'));reviews=json.load(open(W/'review-edges.json'))
model=R.File3dm();model.Settings.ModelUnitSystem=R.UnitSystem.Millimeters;model.Settings.ModelAbsoluteTolerance=.001
cad=ezdxf.new('R2018');cad.units=4;ms=cad.modelspace()
colors={'wall':(160,160,160),'window':(40,130,190),'door':(170,75,60)};names={'wall':'建-墙-砖-预处理','window':'建-窗洞-预处理','door':'建-门洞-预处理'}
written=[]
for role,ps in j.items():
 layer=R.Layer();layer.Name=names[role];layer.Color=colors[role]+(255,);li=model.Layers.Add(layer)
 cad.layers.new(names[role],dxfattribs={'true_color':ezdxf.colors.rgb2int(colors[role]),'color':7})
 for i,p in enumerate(ps):
  for ri,pts in enumerate([p['outer'],*p['holes']]):
   a=R.ObjectAttributes();a.LayerIndex=li;a.Name=f'{role}-{i+1:03d}-'+('outer'if ri==0 else f'inner-{ri}');a.SetUserString('Floor','1F');a.SetUserString('Region',str(i+1));a.SetUserString('LoopRole','Outer'if ri==0 else 'Inner');a.SetUserString('PreprocessOnly','True');a.SetUserString('SourceSHA256',rep['source_sha256'])
   curve=R.PolylineCurve([R.Point3d(float(x),float(y),0)for x,y in pts]);assert curve.IsClosed and curve.IsValid
   oid=model.Objects.AddCurve(curve,a);ms.add_lwpolyline(pts[:-1],close=True,dxfattribs={'layer':names[role]});written.append(str(oid))
# Reviews are separately selectable and hidden by default; do not mix them with building material outlines.
layer=R.Layer();layer.Name='检查-正常斜向保留';layer.Color=(190,50,75,255);layer.Visible=False;li=model.Layers.Add(layer)
cad.layers.new(layer.Name,dxfattribs={'color':1,'flags':1})
for i,q in enumerate(reviews):
 a=R.ObjectAttributes();a.LayerIndex=li;a.Name=f'REVIEW-{i+1:03d}';a.SetUserString('LengthMM',str(q['length_mm']));a.SetUserString('Status',q['status']);model.Objects.AddLine(R.Point3d(*q['a'],0),R.Point3d(*q['b'],0),a)
 ms.add_line((*q['a'],0),(*q['b'],0),dxfattribs={'layer':layer.Name})
# Coordinates deliberately match the already aligned 1F modeling plane, not original stacked DWG frame placement.
name='20261201-首层墙门窗CAD预处理-审阅版'
mp=W/(name+'.3dm');dp=W/(name+'.dxf');assert model.Write(str(mp),8);cad.saveas(dp)
back=R.File3dm.Read(str(mp));assert back and len(list(back.Objects))==len(written)+len(reviews)
assert all(o.Geometry.IsValid for o in back.Objects)
closed=[o for o in back.Objects if back.Layers[o.Attributes.LayerIndex].Name!='检查-正常斜向保留'];assert len(closed)==len(written)and all(o.Geometry.IsClosed for o in closed)
dx=ezdxf.readfile(dp);aud=dx.audit();assert not aud.has_errors
# Independent round trip: polygon regions from actual DXF coordinates and region order.
loaded={k:[]for k in j}
for role in j:
 rr=list(dx.modelspace().query('LWPOLYLINE[layer=="'+names[role]+'"]'));expected=sum(1+len(p['holes'])for p in j[role]);assert len(rr)==expected and all(e.closed for e in rr)
 n=0
 for p in j[role]:
  outer=list(rr[n].get_points('xy'));n+=1;holes=[]
  for h in p['holes']:holes.append(list(rr[n].get_points('xy')));n+=1
  poly=Polygon(outer,holes);assert poly.is_valid;loaded[role].append(poly)
gs={k:unary_union(ps)for k,ps in loaded.items()}
qa={'3dm_objects':len(list(back.Objects)),'closed_boundary_curves':len(closed),'review_lines_hidden':len(reviews),'3dm_format':8,'3dm_readback':True,'dxf_audit_errors':len(aud.errors),'dxf_regions_valid':True,'native_rhino_reopen':False,'native_note':'Rhino9本次启动未建立控制连接；文件由rhino3dm/ezdxf写入及重读验收，不称原生UI已验收。'}
qa['pair_overlap_mm2']={a+'-'+b:gs[a].intersection(gs[b]).area for a,b in [('wall','window'),('wall','door'),('window','door')]}
assert max(qa['pair_overlap_mm2'].values())<.001
qa['opening_wall_contacts']={}
for role in ['door','window']:
 rows=[]
 for i,p in enumerate(loaded[role]):
  # A tolerance band tests near-coincident oblique joints, separately from exact interior-disjointness.
  length=p.boundary.intersection(gs['wall'].boundary.buffer(.01)).length
  rows.append({'region':i+1,'gap_mm':p.distance(gs['wall']),'wall_boundary_contact_within_0_01mm':length})
 qa['opening_wall_contacts'][role]=rows
(W/'export-qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
report=f'''# 首层墙、门洞、窗洞 CAD 预处理审阅版

仅处理1F（±0.000）的二维材料区域，未修改任何建筑模型。源图为既有最新墙门窗CAD（UID174），SHA256：{rep['source_sha256']}。使用此前已核对的图框和完整1F提取结果，包含后来补回的宿舍下部教学楼部分；不是从当前3D墙反推CAD，也不是重新收取了新邮件。

## 已处理

- 按用户确认的5mm位移、5°角度、5%尺寸变化阈值，正交线网共用端点按1mm格网协调取整，修改{rep['moved_unique_vertices']}个唯一节点，最大位移{rep['max_axis_grid_displacement_mm']:.6f}mm。坐标仍含图框定位小数，不能把坐标小数等同于长度小数；采用原定位格网相位，未整栋平移。
- 超过5°的真实斜向保留斜向关系，接口允许在阈值内微调；未将斜墙强制改成世界XY方向。未处理门开启弧；交付的是门窗洞口区域，不是门扇/窗分格符号清图。
- 墙/窗原重叠约{rep['raw_overlaps_mm2']['wall-window']/1e6:.6f}㎡、墙/门原重叠{rep['raw_overlaps_mm2']['wall-door']:.6f}mm²；按洞口语义分区后，三类内部交集面积在计算精度下为0；DXF回读数值残差按0.001mm²阈值检查。墙与洞口必须共享边界，因此闭集意义的“交集完全为空”不适用于接缝。
- 输出墙{len(j['wall'])}区、窗洞{len(j['window'])}区、门洞{len(j['door'])}区，共{len(closed)}条有效闭合外/内环。内环不能当实墙填充。
- 材料分区与调整后总包络的未覆盖面积{rep['partition_gap_area_mm2']:.8f}mm²（数值残差）；新旧材料域双向缓冲覆盖偏差约{rep['material_coverage_deviation_mm']:.6f}mm。边界顶点Hausdorff指标会受被消除的极细内缝影响，不用于代替材料域偏差。

## 待核与适用限制

剩余{len(reviews)}条非整数边全部偏离世界正交方向超过5°，符合本次“按正常线条处理”的保留例外；不是未修复的近正交误差。逐边坐标、长度、角度见CSV和隐藏“检查-正常斜向保留”图层。近世界正交方向的边已无超过0.01mm的非整数残项。1mm以下的源图尾边单列于report.json，不因相对误差比例而把零长尾巴保留为建模边。

实际源边修正上限：长度变化{rep['correction_maxima']['length_change_mm']:.6f}mm、相对变化{rep['correction_maxima']['relative_change']*100:.4f}%、角度变化{rep['correction_maxima']['angle_change_deg']:.6f}°，均在用户上限内。微小原有裂缝在联合校正中闭合，因此不宣称全部内环拓扑完全不变。

总并集由{rep['union_components_before']}个面域变为{rep['union_components_after']}个，一处微缝在阈值校正中连通；其余保留真实独立墙系或点接触分区，未跨门厅/庭院等真实空间补墙强连。0.01mm带宽的逐门窗接缝检查见export-qa.json；接缝贴合不等于已经审定整栋结构连成一个实体。

本次没有把原始符号所有辅助线强制闭合；只将建模所需墙材料域与门窗洞口域闭合，避免把门扇开启弧或窗分格误当墙。本版已采用用户后续答复的5mm、5°、5%规则；超过阈值的斜交按正常线条处理。

## 文件与回读

- {name}.dxf：R2018，毫米，可在CAD/Rhino打开，二维闭合轮廓。
- {name}.3dm：Rhino8文件格式，毫米；已用rhino3dm读取检查有效性及闭合。Rhino9启动控制连接超时，本次没有原生UI打开回执，不冒称原生验收。
- 首层预处理前后.png：概览对比，灰墙/蓝窗洞/红门洞。
- 斜向线段保留记录.csv：按规则保留的正常斜向线端点、长度、角度。

坐标采用此前已对齐的1F局部建模XY，Z=0；若回写原DWG堆叠图框需加回原图框原点{rep['source_frame_origin']}。本版仅预处理审阅，正式模型接续指针不变。未发送邮件。
'''
(W/'首层CAD预处理说明.md').write_text(report)
archive=Path('.//南方某小学/测试/20261201-首层CAD预处理');archive.mkdir(parents=True,exist_ok=True)
for p in [mp,dp,W/'首层CAD预处理说明.md',W/'斜向线段保留记录.csv',W/'首层预处理前后.png',W/'export-qa.json',W/'report.json']:
 shutil.copy2(p,archive/p.name)
(W/'archive.json').write_text(json.dumps({'directory':str(archive),'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in [mp,dp]},'formal_model_changed':False},ensure_ascii=False,indent=2))
print(json.dumps({'archive':str(archive),'qa':{k:v for k,v in qa.items()if k!='opening_wall_contacts'}},ensure_ascii=False,indent=2))
