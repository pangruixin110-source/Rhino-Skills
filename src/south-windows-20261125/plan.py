from pathlib import Path
import json,importlib.util,collections
from shapely.geometry import Polygon
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;P=json.load(open(W.parent/'south-fourth-correction-20261117/final-plan.json'));S=json.load(open(W/'survey.json'));Z={'B1':-8300,'GF':-4500,'1F':0,'2F':4800,'3F':8600,'4F':12400,'5F':16200,'6F':20000,'RF':23500};floors=list(Z);H={a:Z[b]-Z[a]for a,b in zip(floors,floors[1:])};sp=importlib.util.spec_from_file_location('planner','/.codex/skills/rhino-planar-solids/scripts/plan_stages.py');planner=importlib.util.module_from_spec(sp);sp.loader.exec_module(planner)
def region(lv):return unary_union([Polygon(p['outer'],p.get('holes',[]))for p in lv['polygons']])
components=[];unchanged=[];targets=[]
for fl in floors[:-1]:
 zone=next(z for z in P[fl]['zones']if z['zone']=='Teaching');oldhead=zone['height']-950;oldtop=zone['height']-300;newhead=H[fl]-830;newtop=H[fl]-300
 for ci,c in enumerate(zone['walls']):
  match=[r for r in S if r['role']=='wall_solid'and r['users'].get('AIFloor')==fl and r['users'].get('BuildingZone')=='Teaching'and r['users'].get('WallComponent')==str(ci)];assert match,(fl,ci)
  below=next((lv for lv in c['levels']if lv['z0']<oldhead-.01 and lv['z1']>=oldhead-.01),None);above=next((lv for lv in c['levels']if lv['z0']<=oldhead+.01 and lv['z1']>oldhead+.01),None)
  # A component with unchanged material across the window head has no window to update.
  change=below is not None and above is not None and region(below).symmetric_difference(region(above)).area>1e-5
  if not change:unchanged.extend(r['id']for r in match);continue
  def zmap(z):
   if abs(z-oldhead)<.01:return newhead
   if abs(z-oldtop)<.01:return newtop
   assert z<=2200+.01,(fl,ci,z,oldhead,oldtop);return z
  levels=[{'z0':zmap(lv['z0']),'z1':zmap(lv['z1']),'polygons':lv['polygons']}for lv in c['levels']];component=planner.plan_stages(levels)
  # Keep world XY exact while constructing the Brep near a local origin.
  bounds=unary_union([region(lv)for lv in levels]).bounds;ox,oy=bounds[0],bounds[1]
  for lv in component['levels']+component['caps']:
   for p in lv['polygons']:
    p['outer']=[[x-ox,y-oy]for x,y in p['outer']];p['holes']=[[[x-ox,y-oy]for x,y in h]for h in p.get('holes',[])]
  nodes=[];parents=[]
  for li,lv in enumerate(levels):
   for poly in lv['polygons']:
    nodes.append((li,Polygon(poly['outer'],poly.get('holes',[]))));parents.append(len(parents))
  def find(i):
   while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
   return i
  for i,(li,a) in enumerate(nodes):
   for j,(lj,b) in enumerate(nodes[:i]):
    if abs(li-lj)==1 and a.intersection(b).area>.0001:parents[find(i)]=find(j)
  count=len({find(i)for i in range(len(nodes))})
  components.append({'expected_solid_count':count,'floor':fl,'index':ci,'old_ids':[r['id']for r in match],'origin':[ox,oy,Z[fl]],'component':component,'new_head':Z[fl]+newhead,'source_zone':'Teaching'})
 for r in S:
  if r['role']=='window_plane'and r['users'].get('AIFloor')==fl and r['users'].get('BuildingZone')=='Teaching':
   bottom=Z[fl]+(0 if fl=='1F'else 900);top=Z[fl]+newhead;targets.append({'id':r['id'],'floor':fl,'bottom':bottom,'top':top,'old_bottom':r['bbox'][0][2],'old_top':r['bbox'][1][2]})
plan={'source':str(W/'base.3dm'),'components':components,'unchanged_wall_ids':unchanged,'windows':targets,'floor_z':Z,'heights':H,'exceptions':'1F sill0; dormitory sill1200 height1200 unchanged','teaching_window_heads':{fl:Z[fl]+H[fl]-830 for fl in H}}
(W/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));print(json.dumps({'wall_components':len(components),'old_wall_pieces':sum(len(r['old_ids'])for r in components),'untouched_wall_pieces':len(unchanged),'windows':len(targets),'by_floor':dict(collections.Counter(r['floor']for r in components)),'new_heads':plan['teaching_window_heads']},ensure_ascii=False))
