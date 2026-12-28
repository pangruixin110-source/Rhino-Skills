import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-stair-rails-20261120/';f=Rhino.FileIO.File3dm.Read(R+'20261120 楼梯栏杆制作.3dm');rail=next(o.Geometry for o in f.Objects if f.Layers[o.Attributes.LayerIndex].FullPath=='扶手线');profile=next(o.Geometry for o in f.Objects if f.Layers[o.Attributes.LayerIndex].FullPath=='扶手截面线');rows=[]
for mode in ['free','top']:
 for miter in [0,1,2]:
  sw=G.SweepOneRail();sw.SweepTolerance=.01;sw.AngleToleranceRadians=.01;sw.MiterType=miter
  if mode=='top':sw.SetToRoadlikeTop()
  bs=sw.PerformSweep(rail,profile)
  for b in bs or[]:
   cap=b.CapPlanarHoles(.01);edges=cap.DuplicateNakedEdgeCurves(True,True)or[];rows.append({'mode':mode,'miter':miter,'valid':cap.IsValid,'solid':cap.IsSolid,'naked':len(edges),'lengths':[e.GetLength()for e in edges]})
for name in ['CreateFromSweep','CreateFromSweepSegmented']:
 try:
  bs=getattr(G.Brep,name)(rail,profile,False,.01)
  for b in bs or[]:
   c=b.CapPlanarHoles(.01);rows.append({'mode':name,'solid':c.IsSolid,'valid':c.IsValid,'naked':len(c.DuplicateNakedEdgeCurves(True,True)or[])})
 except Exception as e:rows.append({'mode':name,'error':str(e)})
result={'tests':rows,'reference':[{'solid':o.Geometry.IsSolid,'valid':o.Geometry.IsValid,'naked':len(o.Geometry.DuplicateNakedEdgeCurves(True,True)or[])}for o in f.Objects if f.Layers[o.Attributes.LayerIndex].FullPath=='默认值'and isinstance(o.Geometry,G.Brep)]};json.dump(result,open(R+'sweep-tests.json','w'),indent=2)
