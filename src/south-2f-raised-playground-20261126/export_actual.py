import Rhino,System,json
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-2f-raised-playground-20261126');J=json.loads((W/'final-report.json').read_text());F=Rhino.FileIO.File3dm.Read(J['path']);rows=[];checks=[]
for r in J['added']:
 o=F.Objects.FindId(System.Guid(r['id']));g=o.Geometry;assert g.IsValid
 if r['role']in ['slab_solid_120','landscape_ramp','raised_slab_closure']:assert g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True)
 if r['role']=='landscape_stair_surface':assert not g.IsSolid
 for f in g.Faces:
  ok,pl=f.TryGetPlane(.001)
  if not ok or abs(pl.Normal.Z)<.001:continue
  rings=[]
  for l in f.Loops:
   c=l.To3dCurve();ok,ps=c.TryGetPolyline()
   if not ok:c=c.ToPolyline(.02,.002,0,0);ok,ps=c.TryGetPolyline()
   assert ok;rings.append({'type':str(l.LoopType),'points':[[p.X,p.Y,p.Z]for p in ps]})
  rows.append({'id':r['id'],'name':r['name'],'role':r['role'],'floor':r['floor'],'normal_z':pl.Normal.Z,'z':pl.OriginZ,'area':G.AreaMassProperties.Compute(f).Area,'loops':rings})
# Seven approved translations: exact original geometry + translation, not rescaling/rewriting.
O=Rhino.FileIO.File3dm.Read(J['source'])
for sid in J['translated_playground']:
 a=O.Objects.FindId(System.Guid(sid));b=F.Objects.FindId(System.Guid(sid));g=a.Geometry.Duplicate();g.Transform(G.Transform.Translation(0,0,600));assert g.DataCRC(0)==b.Geometry.DataCRC(0);checks.append(sid)
(W/'actual-faces.json').write_text(json.dumps(rows,ensure_ascii=False));print('faces',len(rows),'translations',len(checks))
