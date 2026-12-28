import Rhino,System,json,os,math
from System.Drawing import Color
G=Rhino.Geometry;R='.//artifacts/south-curved-stair-direction-20261127/';J=json.load(open(R+'rail-plan-final.json'));src=Rhino.FileIO.File3dm.Read('/.codex/skills/rhino-stair-railings/assets/handrail-reference.3dm');profile=next(o.Geometry for o in src.Objects if src.Layers[o.Attributes.LayerIndex].FullPath=='扶手截面线');rb=profile.GetBoundingBox(True);center=rb.Center;ref=G.Plane(center,G.Vector3d.XAxis,G.Vector3d.ZAxis)
f=Rhino.FileIO.File3dm();f.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;f.Settings.ModelAbsoluteTolerance=.01
parent=Rhino.DocObjects.Layer();parent.Id=System.Guid.NewGuid();parent.Name='AI建模';f.Layers.Add(parent);layer=Rhino.DocObjects.Layer();layer.Id=System.Guid.NewGuid();layer.Name='扶手';layer.ParentLayerId=parent.Id;layer.Color=Color.FromArgb(170,170,180);f.Layers.Add(layer);li=next(l.Index for l in f.Layers if l.Id==layer.Id);records=[];fail=[];native=Rhino.FileIO.File3dm.Read(R+'rail-path-curves.3dm')

def cap(bs):
 if not bs:return None
 if len(bs)>1:bs=G.Brep.JoinBreps(bs,.01)or bs
 out=[]
 for b in bs:
  g=b.CapPlanarHoles(.01)
  if not g.IsValid or not g.IsSolid:return None
  if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
  if len(g.DuplicateNakedEdgeCurves(True,True)or[]):return None
  out.append(g)
 return out
for i,a in enumerate(J['paths']):
 ps=[G.Point3d(*p)for p in a['points']]
 # Remove numerical slivers from generated perimeter traces, preserving the user's two reference paths exactly.
 if False:
  changed=True
  while changed:
   changed=False
   for j in range(1,len(ps)-1):
    if ps[j].DistanceTo(ps[j-1])<35 or ps[j].DistanceTo(ps[j+1])<35:ps.pop(j);changed=True;break
 rail=native.Objects.FindId(System.Guid(a['path_curve_id'])).Geometry.DuplicateCurve();v=rail.TangentAtStart
 if not v:fail.append({'i':i,'reason':'vertical only'});continue
 side=G.Vector3d(v.Y,-v.X,0);side.Unitize();pl=G.Plane(ps[0],side,G.Vector3d.ZAxis);pr=profile.DuplicateCurve();pr.Transform(G.Transform.PlaneToPlane(ref,pl));bs=None;method=None
 try:
  sw=G.SweepOneRail();sw.SweepTolerance=.01;sw.AngleToleranceRadians=.01;sw.MiterType=2;sw.SetToRoadlikeTop();bs=cap(sw.PerformSweep(rail,pr));method='Sweep1-roadlike-miter2+Cap'
  if not bs:
   sw=G.SweepOneRail();sw.SweepTolerance=.01;sw.AngleToleranceRadians=.01;sw.MiterType=2;sw.SetToRoadlikeTop();bs=cap(sw.PerformSweep(rail,pr));method='Sweep1-miter2+Cap'
  if not bs:bs=cap(G.Brep.CreateFromSweepSegmented(rail,pr,False,.01));method='Sweep1-segmented+Cap'
 except Exception as e:fail.append({'i':i,'reason':str(e)});continue
 if not bs:fail.append({'i':i,'key':a['key'],'reason':'sweep not closed'});continue
 attrs=Rhino.DocObjects.ObjectAttributes();attrs.LayerIndex=li;attrs.WireDensity=-1;attrs.Name=a['key']+'-扶手-'+str(i)
 for k,vv in {'AIRun':'south-gf-2f-curved-stairs-20261127','AIRole':'stair_handrail','AIFloor':a['floor'],'StairUpperFloor':a['upper'],'StairCore':a['core'],'StairAssembly':a['key'],'RailTrace':str(i),'MailUID':'180','Method':method,'Profile':'original-80x40-rounded-top'}.items():attrs.SetUserString(k,vv)
 ids=[]
 for g in bs:
  at=attrs.Duplicate();at.ObjectId=System.Guid.NewGuid();f.Objects.Add(g,at);ids.append(str(at.ObjectId))
 at=attrs.Duplicate();at.ObjectId=System.Guid.NewGuid();at.Name=a['key']+'-扶手轨道-'+str(i);at.SetUserString('AIRole','stair_handrail_path');at.Mode=Rhino.DocObjects.ObjectMode.Hidden;f.Objects.AddCurve(rail,at)
 records.append({'index':i,'key':a['key'],'curve_id':str(at.ObjectId),'ids':ids,'points':[[p.X,p.Y,p.Z]for p in ps],'method':method,'length':rail.GetLength()})
 json.dump({'processed':i+1,'of':len(J['paths']),'failures':len(fail)},open(R+'handrail-progress.json','w'))
p=R+'扶手扫略-最终连贯件.3dm';assert not os.path.exists(p);assert f.Write(p,8);r={'path':p,'records':records,'failures':fail,'handrail_count':sum(len(r['ids'])for r in records),'paths':len(records)};json.dump(r,open(R+'handrail-final-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in r.items()if k not in ['records']}
