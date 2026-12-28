from pathlib import Path
import json
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
w=Path.cwd()
prod=w.parent/'south-mcp-production-20261209'
b=json.loads((w.parent/'south-cad-20261208/wall-candidate/new-plan.json').read_text())
s=json.loads((w/'new-plan.json').read_text())
a=json.loads((w/'readback-axes.json').read_text())
p=json.loads((w/'old-window-axes.json').read_text())
def line(rows):return unary_union([LineString(l) for l in rows])
def area(rows):return unary_union([Polygon(q['outer'],q['holes']) for q in rows])
result={}
for fl,r in s.items():
 src=line([k['axis'] for k in r['window_sources']])
 old=line([[k['a'],k['b']] for k in p[fl]])
 new=line([k['points'] for k in a[fl] if k['role']=='window_plane'])
 oldw=area(b[fl]['wall_material'])
 neww=area(r['wall_material'])
 result[fl]={'cad_window_spans':len(r['window_sources']),
             'old_window_off_source_mm':old.difference(src.buffer(1)).length,
             'new_window_off_source_mm':new.difference(src.buffer(1)).length,
             'cad_missing_old_mm':src.difference(old.buffer(1)).length,
             'cad_missing_new_mm':src.difference(new.buffer(1)).length,
             'wall_new_area_m2':neww.difference(oldw).area/1e6,'wall_removed_area_m2':oldw.difference(neww).area/1e6,
             'door_spans':len(r['doors']),'unpaired_doors':len(r['rejected_doors'])}
 (w/(fl+'-window-overlay-input.json')).write_text(json.dumps(dict(tolerance_mm=1,
   source=[dict(id=k['path'],role='window_plane',points=k['axis']) for k in r['window_sources']],
   model=[k for k in a[fl] if k['role']=='window_plane'])))
(w/'axis-comparison.json').write_text(json.dumps(result,indent=2))
for fl,r in result.items():print(fl,{k:round(v,3) for k,v in r.items()})
