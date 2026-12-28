from pathlib import Path
exec((Path('.//artifacts/south-wall-block-tests-20261201/test.py').read_text()).split('# Test A:')[0])
o=next(o for o in F.Objects if F.AllLayers.FindIndex(o.Attributes.LayerIndex).FullPath=='AI建模::宿舍::墙体');old=o.Geometry;parts=[];replanned=0;failed=[]
for i,f in enumerate(old.Faces):
 if not f.IsPlanar(.000001):parts.append(f.DuplicateFace(False));continue
 try:
  outer=f.OuterLoop.To3dCurve();simp=outer.Simplify(G.CurveSimplifyOptions.All,.000001,.00000001);outer=simp or outer
  bs=G.Brep.CreatePlanarBreps(outer,.000001);assert bs and len(bs)==1;b=bs[0]
  for loop in f.Loops:
   if loop.LoopType==G.BrepLoopType.Inner:
    c=loop.To3dCurve();c=c.Simplify(G.CurveSimplifyOptions.All,.000001,.00000001)or c;assert b.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,System.Array[G.Curve]([c]))
  assert b.IsValid and b.Faces.Count==1 and b.Loops.Count==f.Loops.Count
  af,ab=area(f),area(b);assert math.isfinite(af)and math.isfinite(ab)and abs(af-ab)<max(.001,af*1e-8)
  n=f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid);m=b.Faces[0].NormalAt(b.Faces[0].Domain(0).Mid,b.Faces[0].Domain(1).Mid)
  if n*m<0:b.Flip()
  parts.append(b);replanned+=1
 except Exception as e:failed.append({'face':i,'error':str(e)});parts.append(f.DuplicateFace(False))
joined=G.Brep.JoinBreps(parts,.001);result={'source_id':str(o.Attributes.ObjectId),'source_name':o.Attributes.Name,'source_faces':old.Faces.Count,'replanned':replanned,'fallback_faces':failed,'joined_count':len(joined)if joined else 0,'before_bytes':size(old),'accepted':False}
if joined and len(joined)==1:
 b=joined[0];b.Compact()
 if b.SolidOrientation!=old.SolidOrientation:b.Flip()
 result.update(after_bytes=size(b),after_faces=b.Faces.Count,valid=bool(b.IsValid),solid=bool(b.IsSolid))
 if invariants(old,b):
  ok,d,n=surface_checks(old,b);result.update(accepted=ok,max_deviation=d,sample_checks=n)
  if ok:
   out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;out.Objects.AddBrep(b);result['prototype']=write(out,'宿舍墙体平面重表达-独立试件.3dm')
(W/'planar-probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(result)
