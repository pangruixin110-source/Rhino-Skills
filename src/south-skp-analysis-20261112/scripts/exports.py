import json,csv,numpy as np,ast
from pathlib import Path
from collections import Counter
from scipy.spatial import cKDTree
r=Path('.//artifacts/south-skp-analysis-20261112');records=json.load(open(r/'relationships.json'));m=json.load(open(r/'main-meshes.json',encoding='utf-8'))['instances'];f=json.load(open(r/'facade-meshes.json',encoding='utf-8'))['instances'];md={x['path']:x for x in m}
# Numeric primitive checks independent of hierarchy/selection.
tree=ast.parse((r/'scripts/analyze.py').read_text());func=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='trinearest');ns={'np':np};exec(compile(ast.Module(body=[func],type_ignores=[]),'<triangle-distance-check>','exec'),ns);v=np.array([[0.,0,0],[1,0,0],[0,1,0]]);faces=np.array([[0,1,2]])
for point,want in [(np.array([.2,.2,2]),4.),(np.array([2.,0,0]),1.),(np.array([.2,.2,0]),0.)]:assert abs(ns['trinearest'](point,v,faces)[0]-want)<1e-12
# Every actual sample is within 3m of selected geometry, so an omitted instance whose bbox is farther than 3m cannot improve its nearest result.
assert max(x['max_sample_surface_distance_mm'] for x in records)<3000
with (r/'立面构件清单.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 w=csv.writer(stream);w.writerow(['索引','实例路径','定义/名称','材料继承值','世界X最小_mm','Y最小_mm','Z最小_mm','X最大_mm','Y最大_mm','Z最大_mm','三角形','直接几何焊接后闭合','边界边','非流形边'])
 for x in records:w.writerow([x['facade_inventory_index'],x['facade_path'],x['definition'],(x['material'] or {}).get('name',''),*x['bbox_mm'][0],*x['bbox_mm'][1],x['topology_direct']['triangles'],x['topology_direct']['welded_closed_direct_geometry'],x['topology_direct']['boundary_edges'],x['topology_direct']['nonmanifold_edges']])
with (r/'立面与主体对应表.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 w=csv.writer(stream);w.writerow(['立面索引','立面路径','最近主体路径','主体原标签','主体定义','采样数','最小采样点面距_mm','中位采样点面距_mm','最大采样点面距_mm','1mm内采样比例','组别','最近点对dx_mm','dy_mm','dz_mm'])
 for x in records:
  a=x['nearest_pair'];delta=np.array(a['closest_point_mm'])-a['point_mm'];mrow=md[x['nearest_main_path']];w.writerow([x['facade_inventory_index'],x['facade_path'],x['nearest_main_path'],mrow['layer'],mrow['definition'],x['sample_count'],x['min_sample_surface_distance_mm'],x['median_sample_surface_distance_mm'],x['max_sample_surface_distance_mm'],x['fraction_samples_within_1mm'],x['distance_category'],*delta])
# Actual meshes local axes give component dimensions, uninflated by world-axis bounding boxes.
z=np.load(r/'facade-geometries.npz');extra=[]
for x,item in zip(records,f):
 vv=z['v'+str(item['geometry_index'])]*25.4;dim=np.ptp(vv,axis=0);xf=np.array(item['world_transform_inches']);scale=np.linalg.norm(xf[:3,:3],axis=0);extra.append({'inventory_index':item['index'],'local_axis_extents_scaled_mm':(dim*scale).tolist(),'name':item['name'],'definition':item['definition'],'source_path':item['path'],'inference':'Dimensions in source local axes; extent is not a semantic window/beam classification.'})
(r/'local-dimensions.json').write_text(json.dumps(extra,ensure_ascii=False),encoding='utf-8')
# Widely separated coincident vertices provide spatial anchors without modifying transforms.
def points(label):
 z=np.load(r/(label+'-geometries.npz'));items=f if label=='facade' else m;ls=[]
 for x in items:
  p=z['v'+str(x['geometry_index'])];xf=np.array(x['world_transform_inches']);ls.append((p@xf[:3,:3].T+xf[:3,3])*25.4)
 return np.unique(np.round(np.vstack(ls),4),axis=0)
fv=points('facade');mv=points('main');dist,inds=cKDTree(mv).query(fv,workers=-1);ids=np.flatnonzero(dist<=.01);p=fv[ids];i0=0;i1=np.linalg.norm(p-p[i0],axis=1).argmax();d=p[i1]-p[i0];i2=np.linalg.norm(np.cross(p-p[i0],d),axis=1).argmax();sel=[i0,int(i1),int(i2)];anchors=[]
for label,j in zip(['A','B','C'],sel):ii=ids[j];anchors.append({'label':label,'facade_point_mm':fv[ii].tolist(),'main_point_mm':mv[inds[ii]].tolist(),'difference_mm':float(dist[ii])})
report={'coincident_points_within_0_01mm':len(ids),'anchors':anchors,'anchors_noncollinear_area_mm2':float(np.linalg.norm(np.cross(p[i1]-p[0],p[i2]-p[0]))/2),'additional_check_points':len(ids)-3,'identity_transform_kept':True,'distance_primitive_checks':3,'max_sampling_distance_mm':max(x['max_sample_surface_distance_mm'] for x in records),'outside_selection_bbox_lower_bound_mm':3000};(r/'coordinate-check.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,ensure_ascii=True))
