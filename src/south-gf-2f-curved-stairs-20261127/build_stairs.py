import sys
sys.path.append('/opt/homebrew/lib/python3.13/site-packages')
import Rhino,System,json,math
from pathlib import Path
from System.Collections.Generic import List
G=Rhino.Geometry;W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');A=W.parent/'south-stairs-source-rebuild-20261126';System.Reflection.Assembly.LoadFrom(str(A/'south.FinalStairs.Source.dll'));import south.FinalStairs.Core as C
J=json.loads((W/'stairs-plan.json').read_text());CAD=Rhino.FileIO.File3dm.Read(str(W/'cad-native.3dm'));Survey=json.loads((W/'cad-survey.json').read_text())['leaves'];Frames=json.loads((W/'cad-plans.json').read_text());O=Rhino.FileIO.File3dm();O.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;R=[];tol=.001
ar=lambda b:G.AreaMassProperties.Compute(b).Area

def polyline(ps):return G.PolylineCurve([G.Point3d(*p)for p in ps])
def face(row):
 cs=[polyline(row['outer'])]+[polyline(p)for p in row.get('holes',[])];bs=G.Brep.CreatePlanarBreps(System.Array[G.Curve](cs),tol);assert bs and len(bs)==1 and bs[0].IsValid,('face',row, 'count',len(bs)if bs else None);return bs[0]
def add(b,key,floor,role,**data):
 assert b.IsValid,(key,role,'invalid');a=Rhino.DocObjects.ObjectAttributes();a.Name=key+'-'+role+'-'+str(len(R))
 for k,v in {'AIRun':'south-gf-2f-curved-20261127','AIRole':role,'AIFloor':floor,'StairAssembly':key,'StairCore':key,'SourceCADMailUID':'180','SourceMethod':'StairsGen1.4.0 adapted CadPrism / native exact CAD open-shell and curved adaptation',**data}.items():a.SetUserString(k,str(v))
 sid=O.Objects.Add(b,a);R.append({'id':str(sid),'key':key,'floor':floor,'role':role,'name':a.Name,'solid':bool(getattr(b,'IsSolid',False))});return sid

def join_exact(bs,key,role):
 area=sum(ar(b)for b in bs);ans=G.Brep.JoinBreps(bs,tol);assert ans,(key,role,'join');assert abs(sum(ar(b)for b in ans)-area)<max(.1,area*1e-8),(key,role,'area');return ans

def finish_poly(p,flags):
 from shapely.geometry import Polygon
 from shapely.geometry.polygon import orient
 import numpy as np
 q=orient(Polygon(p).simplify(.00001,preserve_topology=True),1);ps=list(q.exterior.coords)[:-1];edges=[]
 for a,b in zip(ps,ps[1:]+ps[:1]):
  a=np.array(a);b=np.array(b);d=b-a;d/=np.linalg.norm(d);n=np.array([d[1],-d[0]]);off=10 if flags((a+b)/2,n,a,b) else 0;edges.append((a+n*off,d,off))
 pts=[]
 for i in range(len(ps)):
  a,d,_=edges[i-1];b,e,_=edges[i];cross=d[0]*e[1]-d[1]*e[0]
  if abs(cross)<1e-9:pts.append((b if edges[i][2]else a+(np.array(ps[i])-a)@d*d).tolist())
  else:pts.append((a+d*(((b-a)[0]*e[1]-(b-a)[1]*e[0])/cross)).tolist())
 pts.append(pts[0]);assert Polygon(pts).is_valid;return pts

from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
import numpy as np
support=[]
for key,a in J['assemblies'].items():
 cs=a['cells'];floor=a['floor'];body=[];term=[]
 if a['kind']=='filled':
  prisms=[]
  for c in cs:
   pts=List[G.Point3d]([G.Point3d(x,y,0)for x,y in c['outer'][:-1]]);b=C.StairGeometry.CadPrism(pts,0,float(c['z']),tol);assert b and b.IsSolid;prisms.append(b)
  joined=G.Brep.CreateBooleanUnion(prisms,tol);assert joined and len(joined)==1;b=joined[0];b.MergeCoplanarFaces(tol);assert b.IsValid and b.IsSolid;expected=sum(Polygon(c['outer']).area*c['z']for c in cs);assert abs(abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume)-expected)<max(1,expected*1e-8);add(b,key,floor,'stair_solid',LowerElevation=0,UpperElevation=1500)
  for c in cs:support.append({'key':key,'outer':c['outer'],'holes':c['holes'],'z':c['z']})
  continue
 for f in a['faces']:body.append(face(f))
 # Terminal vertical faces are graded by real adjacent floor, not copied from the old CAD.
 if key=='GF-wide':
  xmin=min(p[0]for c in cs for p in c['outer'])
  for c in cs:
   for p,q in zip(c['outer'],c['outer'][1:]):
    if abs(p[0]-xmin)<.001 and abs(q[0]-xmin)<.001 and math.dist(p,q)>.01:term.append({'outer':[[*p,c['z']],[*q,c['z']],[*q,-4500],[*p,-4500],[*p,c['z']]],'holes':[]})
 elif key=='GF-L':
  raw=next(r for r in Frames[4]['objects']if r['index']==43)['points']
  high=LineString(raw)
  for c in cs:
   if c['z']!=-3250:continue
   for p,q in zip(c['outer'],c['outer'][1:]):
    if high.distance(Point((np.array(p)+q)/2))<.001 and high.distance(Point(p))<.001 and high.distance(Point(q))<.001:term.append({'outer':[[*p,c['z']],[*q,c['z']],[*q,-3100],[*p,-3100],[*p,c['z']]],'holes':[]})
 elif key=='grand-3F':
  polys=[__import__('shapely').set_precision(Polygon(c['outer'],c['holes']),.00001)for c in cs];foot=unary_union(polys)
  for c,p in zip(cs,polys):
   if c['id']not in a['terminal_cells']:continue
   for v,w in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
    edge=LineString([v,w])
    if edge.length>500 and abs(edge.intersection(foot.boundary).length-edge.length)<.001:term.append({'outer':[[*v,c['z']],[*w,c['z']],[*w,5400],[*v,5400],[*v,c['z']]],'holes':[]})
 for f in term:body.append(face(f))
 for b in join_exact(body,key,'body'):add(b,key,floor,'stair_body',OpenBottom=True)
 side=[]
 for f in a['side_faces']:
  # Skip a side coincident with the already included terminal riser.
  p,q=f['outer'][:2];mid=Point((np.array(p[:2])+q[:2])/2)
  if key in ['GF-wide','grand-3F']and any(LineString([t['outer'][0][:2],t['outer'][1][:2]]).distance(mid)<.001 for t in term):continue
  side.append(face(f))
 for b in join_exact(side,key,'side'):
  before=ar(b);candidate=b.DuplicateBrep();candidate.MergeCoplanarFaces(tol)
  if candidate.IsValid and abs(ar(candidate)-before)<max(1,before*1e-7):b=candidate
  else:print('Merge skipped',key,before,ar(candidate))
  add(b,key,floor,'stair_side_panel',OpenBottom=True,BeamEnvelope=120)
 for c in cs:support.append({'key':key,'outer':c['outer'],'holes':c['holes'],'z':c['z']})
 if key=='grand-3F':
  pp={c['id']:Polygon(c['outer'],c['holes'])for c in cs};zz={c['id']:c['z']for c in cs};B=a['basis'];oo=np.array(B['O']);uu=np.array(B['U']);vv=np.array(B['V']);main=set([3,1,6,9,12,14,0,15,5,16,8,17,11,19,18,25,4,26,7,27,10,28,13,30,29])
  for c in cs:
   lower=unary_union([q.boundary for n,q in pp.items()if zz[n]<c['z']]);terminal=[LineString([t['outer'][0][:2],t['outer'][1][:2]])for t in term]
   def front(m,n,p,q):
    if lower.distance(Point(m))<.001:return (n@vv)>.9 if c['id']in main else True
    return c['id']in a['terminal_cells']and any(l.distance(Point(m))<.001 for l in terminal)
   finish=finish_poly(c['outer'],front);pts=List[G.Point3d]([G.Point3d(x,y,0)for x,y in finish[:-1]]);b=C.StairGeometry.CadPrism(pts,float(c['z']),float(c['z']+10),tol);assert b.IsSolid;add(b,key,floor,'stair_tread_finish',FinishThickness=10,NoseProjection=10,Cell=c['id']);support=[s for s in support if not(s['key']==key and s['outer']==c['outer'])];support.append({'key':key,'outer':finish,'holes':[],'z':c['z']+10})

# Exact curved2F stair; native arcs retained, with 270mmCAD treads and1800 landing.
def worldcurve(i,fi=5):
 r=Survey[i];c=CAD.Objects.FindId(System.Guid(r['id'])).Geometry.DuplicateCurve();xf=G.Transform.Identity
 for sid in r['path']:xf=xf*CAD.Objects.FindId(System.Guid(sid)).Geometry.Xform
 c.Transform(xf);ox,oy=Frames[fi]['origin'];c.Transform(G.Transform.Translation(-ox+J['dx'],-oy,0));return c
left=worldcurve(138);right=worldcurve(136);x0=left.PointAtStart.X;x1=right.PointAtStart.X;y0=min(left.PointAtStart.Y,left.PointAtEnd.Y);allcurves=[left,worldcurve(175),worldcurve(173),worldcurve(174),right,G.LineCurve(G.Point3d(x0,y0,0),G.Point3d(x1,y0,0))];foots=G.Curve.JoinCurves(allcurves,tol);assert len(foots)==1 and foots[0].IsClosed;foot=foots[0];stations=sorted(set(round(worldcurve(i).PointAtStart.X,6)for i in list(range(138,155))+list(range(156,173))));assert len(stations)==34
curved=[];cb=[];sb=[];cutcurves=[]
def flatpts(c):
 ok,pl=c.TryGetPolyline()
 if not ok:pl=c.ToPolyline(.01,.01,0,0).ToPolyline()
 return [[p.X,p.Y]for p in pl]
arcsource=worldcurve(173);ok,arc=arcsource.TryGetArc();assert ok
cx,cy,rr=arc.Center.X,arc.Center.Y,arc.Radius
amin,amax=arcsource.PointAtStart.X,arcsource.PointAtEnd.X
assert amin<amax
def topy(x):return cy if x<amin else(cy-math.sqrt(max(0,rr*rr-(x-cx)**2))if x<amax else cy-rr)
def slice_curve(a,b,nose=0):
 top=[]
 if a<amin:top.append(G.LineCurve(G.Point3d(a,topy(a),0),G.Point3d(min(b,amin),topy(min(b,amin)),0)))
 aa=max(a,amin);bb=min(b,amax)
 if bb-aa>1e-7:
  ok,t0=arcsource.ClosestPoint(G.Point3d(aa,topy(aa),0));ok,t1=arcsource.ClosestPoint(G.Point3d(bb,topy(bb),0));part=arcsource.Trim(min(t0,t1),max(t0,t1));assert part;top.append(part)
 if b>amax:top.append(G.LineCurve(G.Point3d(max(a,amax),topy(max(a,amax)),0),G.Point3d(b,topy(b),0)))
 pc=G.PolyCurve();pc.Append(G.LineCurve(G.Point3d(a,y0,0),G.Point3d(b+nose,y0,0)));pc.Append(G.LineCurve(G.Point3d(b+nose,y0,0),G.Point3d(b+nose,topy(b),0)))
 if nose:pc.Append(G.LineCurve(G.Point3d(b+nose,topy(b),0),G.Point3d(b,topy(b),0)))
 for c in reversed(top):c.Reverse();assert pc.Append(c)
 pc.Append(G.LineCurve(G.Point3d(a,topy(a),0),G.Point3d(a,y0,0)));assert pc.IsClosed;return pc
for i,(a,b)in enumerate(zip(stations,stations[1:])):
 cr=slice_curve(a,b);z=4800-150*i;f=G.Brep.CreatePlanarBreps(cr,tol)[0];f.Transform(G.Transform.Translation(0,0,z));cb.append(f);segments=list(cr.DuplicateSegments());yb=y0;yt=topy(b);finishcr=slice_curve(a,b,10)
 top=G.Brep.CreatePlanarBreps(finishcr,tol)[0];top.Transform(G.Transform.Translation(0,0,z));skin=top.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,10)),True);assert skin.IsValid and skin.IsSolid;add(skin,'curved-2F','2F','stair_tread_finish',Cell=i,FinishThickness=10,NoseProjection=10,BaseZ=z);support.append({'key':'curved-2F','outer':flatpts(finishcr),'holes':[],'z':z+10});curved.append({'id':i,'x0':a,'x1':b,'z':z,'curve_area':ar(cr),'base_outer':flatpts(cr)})
 if i<32:
  cb.append(face({'outer':[[b,yb,z],[b,yt,z],[b,yt,z-150],[b,yb,z-150],[b,yb,z]],'holes':[]}))
 # Cylindrical/straight outer side strips; no broad bottom face.
 for c in segments:
  mid=c.PointAtNormalizedLength(.5);ok,t=foot.ClosestPoint(mid)
  if not ok or foot.PointAt(t).DistanceTo(mid)>.001 or abs(c.GetBoundingBox(True).Max.X-c.GetBoundingBox(True).Min.X)<.001:continue
  lo=c.DuplicateCurve();xf=G.Transform.Identity;xf.M20=-150/(b-a)if i<32 else 0;xf.M23=(z-120)-xf.M20*a;lo.Transform(xf);hi=c.DuplicateCurve();hi.Transform(G.Transform.Translation(0,0,z));surface=G.NurbsSurface.CreateRuledSurface(hi,lo);assert surface;sb.append(surface.ToBrep())
for b in join_exact(cb,'curved-2F','body'):add(b,'curved-2F','2F','stair_body',OpenBottom=True)
for b in join_exact(sb,'curved-2F','side'):
 area=ar(b);b.MergeCoplanarFaces(tol);assert abs(ar(b)-area)<max(.1,area*1e-8);add(b,'curved-2F','2F','stair_side_panel',OpenBottom=True,BeamEnvelope=120)
assert O.Write(str(W/'new-stairs.3dm'),8);(W/'stair-build-report.json').write_text(json.dumps({'objects':R,'curved_cells':curved,'curved_exact_arc_preserved':True,'curved_risers':32,'curved_lower':0,'curved_upper':4800,'GF_regular_riser':150,'GF_terminal_small':200,'GF_wide_riser':450,'GF_terminal_wide':500,'grand_regular_riser':150,'grand_wide_riser':450,'grand_stage':6350,'grand_terminal_riser':350},ensure_ascii=False,indent=2));(W/'support-surfaces.json').write_text(json.dumps(support,ensure_ascii=False));print('Built',len(R),'objects; exactcurved33cells; grand34finishes')
