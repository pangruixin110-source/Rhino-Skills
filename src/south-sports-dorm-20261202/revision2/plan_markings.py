from pathlib import Path
import json
from shapely import set_precision
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union
r=Path(__file__).resolve().parent
source=json.loads((r.parent/'cad-survey.json').read_text())['leaves']
slabs=json.loads((r.parent/'slab-top-faces.json').read_text())
def polys(g):return [g] if g.geom_type=='Polygon' else [p for q in getattr(g,'geoms',[]) for p in polys(q)]
def serialize(p):return dict(outer=list(p.exterior.coords),holes=[list(h.coords) for h in p.interiors],hole_probes=[list(Polygon(h).representative_point().coords[0]) for h in p.interiors],area=p.area)
def deck(id):
    row=next(q for q in slabs if q['id']==id)
    return unary_union([Polygon(next(l['points'] for l in face if l['type']=='Outer'),
                         [l['points'] for l in face if l['type']=='Inner']).buffer(0)
                         for face in row['faces'] if any(l['type']=='Outer' for l in face)])
out={}
for floor,ylo,yhi,id in [('GF',-1930000,-1809000,'09b6f861-8ba2-4ec6-a514-d8de4fedf659'),
                         ('2F',-2260000,-2139000,'33c4b8ed-5e91-4de9-8e03-2385e6ea0b4c')]:
    frame=next(o for o in source if o['layer']=='建-图框' and ylo<=o['bbox'][0][1]<yhi)
    x,y,_=frame['bbox'][0]
    jobs=[(i,o) for i,o in enumerate(source) if
           o['layer'].startswith('Z-SITE-SPRT') and ylo<=o['bbox'][0][1]<yhi and len(o.get('points',[]))>1]
    # These five closed CAD centre lines are already represented by 50 mm strips in the model.
    inherited=[i for i,o in jobs if i in range(178,183)]
    jobs=[(i,o) for i,o in jobs if i not in inherited]
    if floor=='GF':
        jobs.extend((i,source[i]) for i in (308,310))
    lines={i:set_precision(LineString([(a-x,b-y) for a,b,_ in o['points']]),.05) for i,o in jobs}
    boundaries=unary_union(list(lines.values()))
    # Thin rings and cells bounded by the source double lines take precedence over offsets.
    paired=unary_union([q for q in polygonize(boundaries) if q.area>400 and q.buffer(-60).is_empty])
    center=boundaries.difference(paired.buffer(.5))
    # For single strokes create 50 mm ribbons with flat ends. A small overlap joins the
    # ends to existing double-line regions without turning paired boundaries into stripes.
    join=unary_union([paired,center.buffer(25,quad_segs=12,cap_style='flat',join_style='mitre',mitre_limit=2)])
    floor_support=deck(id)
    existing=unary_union([LineString([(a-x,b-y) for a,b,_ in source[i]['points']]).buffer(25,quad_segs=12) for i in inherited])
    paint=join.intersection(floor_support).difference(existing).simplify(.16,preserve_topology=True)
    paint=set_precision(paint,.05)
    parts=[Polygon(q.exterior,[h for h in q.interiors if Polygon(h).area>.1]) for q in polys(paint) if q.is_valid and q.area>15]
    final=unary_union(parts)
    covered=[]; outside=[]
    for i,line in lines.items():
        inside=line.intersection(floor_support)
        missing=inside.difference(unary_union([final,existing]).buffer(1)).length
        if missing>1:covered.append((i,round(missing,3),round(inside.length,3)))
        if line.length-inside.length>1:outside.append((i,round(line.length-inside.length,3)))
    out[floor]=dict(polygons=[serialize(q) for q in parts],included=len(jobs),already_on_model=inherited,
                    area_mm2=final.area,missing=covered,outside=outside,paired_mm2=paired.area)
    print(floor,len(jobs),len(parts),round(final.area/1e6,3),'missing',covered,'outside',outside)
(r/'markings-plan.json').write_text(json.dumps(out,ensure_ascii=False))
