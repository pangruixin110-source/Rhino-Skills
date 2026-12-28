import sys
sys.path.append('/opt/homebrew/lib/python3.13/site-packages')
import Rhino,System,json,math
from pathlib import Path
from shapely.geometry import Polygon,Point
G=Rhino.Geometry;W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'rail-plan-final.json').read_text());support=json.loads((W/'all-support-surfaces.json').read_text());C=Rhino.FileIO.File3dm.Read(str(W/'cad-native.3dm'));S=json.loads((W/'cad-survey.json').read_text())['leaves'];F=json.loads((W/'cad-plans.json').read_text());cells=json.loads((W/'stair-build-report.json').read_text())['curved_cells'];out=Rhino.FileIO.File3dm()
def source(i):
 r=S[i];c=C.Objects.FindId(System.Guid(r['id'])).Geometry.DuplicateCurve();xf=G.Transform.Identity
 for sid in r['path']:xf=xf*C.Objects.FindId(System.Guid(sid)).Geometry.Xform
 c.Transform(xf);ox,oy=F[5]['origin'];c.Transform(G.Transform.Translation(-ox+.04299509665,-oy,0));return c
selected=[r for r in support if r['key']=='curved-2F'or r['z']==0 or r['key'].startswith('2F-')];polys=[(Polygon(r['outer'],r['holes']),r['z'])for r in selected]
def height(p):
 z=[z for q,z in polys if q.distance(Point(p))<.02];assert z,('No curved support',p);return max(z)
for i,path in enumerate(J['paths']):
 if path.get('native_xy_indices'):
  xy=G.Curve.JoinCurves([source(j)for j in path['native_xy_indices']],.001);assert len(xy)==1;xy=xy[0];arcs=[]
  for c in xy.DuplicateSegments():
   ok,arc=c.TryGetArc()
   if ok:arcs.append(arc)
  xmin,xmax=xy.GetBoundingBox(True).Min.X,xy.GetBoundingBox(True).Max.X
  def y(x):
   if arcs and x<=arcs[0].Center.X:
    a=arcs[0];return a.Center.Y-math.sqrt(max(0,a.Radius*a.Radius-(x-a.Center.X)**2))
   return xy.PointAtEnd.Y
  xx=sorted(set([xmin,xmax]+[c['x1']+10 for c in cells if xmin<c['x1']+10<xmax]));zz=[height([x,y(x)])+1100 for x in xx];parts=[]
  for a,b,za,zb in zip(xx,xx[1:],zz,zz[1:]):
   slope=(zb-za)/(b-a)
   for c in xy.DuplicateSegments():
    bb=c.GetBoundingBox(True);aa=max(a,bb.Min.X);bbx=min(b,bb.Max.X)
    if bbx-aa<1e-7:continue
    ok,t0=c.ClosestPoint(G.Point3d(aa,y(aa),0));ok,t1=c.ClosestPoint(G.Point3d(bbx,y(bbx),0));d=c.Trim(min(t0,t1),max(t0,t1)).ToNurbsCurve();xf=G.Transform.Identity;xf.M20=slope;xf.M23=za-slope*a;assert d.Transform(xf);parts.append(d)
  rail=G.Curve.JoinCurves(parts,.001);assert len(rail)==1;rail=rail[0];assert rail.IsValid
  path['points']=[list(rail.PointAtNormalizedLength(k/200))for k in range(201)]
 else:rail=G.PolylineCurve([G.Point3d(*p)for p in path['points']])
 a=Rhino.DocObjects.ObjectAttributes();a.Name=path['key'];a.SetUserString('AIRole','stair_handrail_path');a.SetUserString('StairAssembly',path['key']);sid=out.Objects.AddCurve(rail,a);path['path_curve_id']=str(sid)
assert out.Write(str(W/'rail-path-curves.3dm'),8);(W/'rail-plan-final.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print('Native15paths saved including exact curved XY2routes')
