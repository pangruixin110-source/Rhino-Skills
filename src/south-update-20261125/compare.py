import json,csv,collections
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).parent;old=json.load(open(W.parent/'south-fourth-correction-20261117/final-plan.json'));new=json.load(open(W/'new-plan.json'));B=json.load(open(W/'baseline-objects.json'));BR=json.load(open(W/'building-report.json'));rows=[];fig,axes=plt.subplots(2,4,figsize=(26,13))
def polys(g):
 if g.is_empty:return[]
 if g.geom_type=='Polygon':return[g]
 return[p for q in getattr(g,'geoms',[])for p in polys(q)]
for (fl,p),ax in zip(new.items(),axes.flat):
 z=next(q for q in old[fl]['zones']if q['zone']=='Teaching');a=unary_union([Polygon(q['outer'],q['holes'])for c in z['walls']for q in c['levels'][-1]['polygons']]);b=unary_union([Polygon(q['outer'],q['holes'])for q in p['full_material']]);add=b.difference(a);remove=a.difference(b)
 for region,color in[(a.intersection(b),'#999999'),(remove,'#dc4a4a'),(add,'#00a386')]:
  for q in polys(region):
   ax.fill(*q.exterior.xy,color=color)
   for h in q.interiors:ax.fill(*h.xy,color='white')
 ax.set_aspect('equal');ax.set_title(fl+' | red: removed | green: added',fontsize=10);ax.set_xlim(0,168200);ax.set_ylim(0,118800)
 count=lambda role:sum(r['users'].get('AIFloor')==fl and r['users'].get('BuildingZone')=='Teaching'and r['users'].get('AIRole')==role for r in B)
 rows.append({'楼层':fl,'本层楼面Z_mm':p['z'],'上层楼面Z_mm':p['z']+p['height'],'本层墙顶Z_mm':p['wall_top'],'新窗底Z_mm':p['window_sill'],'新窗顶Z_mm':p['window_head'],'窗净高_mm':p['window_head']-p['window_sill'],'门净高_mm':2200,'旧门平面数':count('door_plane'),'新门洞基线组数':len(p['doors']),'旧窗符号实例数':count('window_plane'),'新连续窗轴段数':len(p['window_axes']),'新窗块数_600及余量':sum(r['floor']==fl and r['role']=='window_plane'for r in BR['panels']),'旧墙顶材料投影面积_m2_近似':round(a.area/1e6,3),'新墙顶材料投影面积_m2_近似':round(b.area/1e6,3),'投影新增面积_m2':round(add.area/1e6,3),'投影移除面积_m2':round(remove.area/1e6,3)})
with open(W/'教学楼逐层参数与前后变化.csv','w',encoding='utf-8-sig',newline='')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
fig.tight_layout();fig.savefig(W/'最终截图/08-墙线前后对比-红删绿增.png',dpi=160);json.dump(rows,open(W/'comparison.json','w'),ensure_ascii=False,indent=2);print([(r['楼层'],r['投影新增面积_m2'],r['投影移除面积_m2'])for r in rows])
