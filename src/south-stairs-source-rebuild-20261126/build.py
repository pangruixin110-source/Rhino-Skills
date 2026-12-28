import Rhino,System,json,math,bisect
from pathlib import Path
from System.Collections.Generic import List
from System import Double,Func
import south.FinalStairs.Core as C
G=Rhino.Geometry;W=Path('.//artifacts/south-stairs-source-rebuild-20261126');J=json.loads((W/'plans.json').read_text());out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;diag=Rhino.FileIO.File3dm();diag.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;records=[];native=[]
def pts(raw):return List[G.Point3d]([G.Point3d(*p)for p in raw])
def add(g,key,role,floor,**us):
 assert g.IsValid,(key,role);a=Rhino.DocObjects.ObjectAttributes();a.ObjectId=System.Guid.NewGuid();a.Name=key+'-'+role;a.WireDensity=-1
 for k,v in {'AIRun':'south-stairs-source-rebuild-20261126','AIRole':role,'AIFloor':floor,'StairAssembly':key,'SourceEngine':'StairsGen1.4.0 original Core + exact CAD adapter',**us}.items():a.SetUserString(k,str(v))
 sid=out.Objects.Add(g,a);records.append({'id':str(sid),'key':key,'role':role,'floor':floor,'solid':getattr(g,'IsSolid',False),'faces':g.Faces.Count if isinstance(g,G.Brep)else 0});return sid
callbacks=[]
for key,row in J['assemblies'].items():
 sec=row['sections'];width=row['width'];ss=[p['s']for p in sec];base=row['base'];upper=row['upper'];o=C.StairOptions();o.Width=width;o.SlabThickness=120;o.AbsoluteTolerance=.001;o.TotalHeight=upper-base;o.DesiredStepHeight=150;o.ShowNumbers=False;o.RestInterval=0;o.Railing=C.RailSide.Both;o.RailType=C.RailType.Metal;o.RailHeight=1100;o.RailInset=50;o.MetalTubeDiameter=40;o.MetalBarDiameter=10;o.PostDiameter=10;o.PostSpacing=110;o.Curve=G.LineCurve(G.Point3d(0,0,base),G.Point3d(ss[-1],0,base))
 l=C.StairLayout();l.WalkCurve=o.Curve;l.BaseZ=base;l.A=0;l.B=width;l.RiserHeight=150;l.UsedLength=ss[-1];l.AvailableLength=ss[-1];l.TreadDepth=270;l.InnerDir=G.Vector3d.YAxis;l.InnerDirIsLeft=True
 def make_cb(sec,ss,width):
  def cb(t,offset,z):
   i=max(0,min(len(ss)-2,bisect.bisect_right(ss,t)-1));f=max(0,min(1,(t-ss[i])/(ss[i+1]-ss[i])));a=[sec[i]['a'][j]*(1-f)+sec[i+1]['a'][j]*f for j in [0,1]];b=[sec[i]['b'][j]*(1-f)+sec[i+1]['b'][j]*f for j in [0,1]];u=offset/width;return G.Point3d(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),z)
  return cb
 cb=make_cb(sec,ss,width);callbacks.append(cb);l.ExactSidePoint=Func[Double,Double,Double,G.Point3d](cb)
 for n,st in enumerate(row['cells'],1):
  q=C.StepInfo();q.Number=n;q.S0=st['s0'];q.S1=st['s1'];q.Depth=q.S1-q.S0;q.TopZ=st['z'];q.A=0;q.B=width;q.IsRest=st['rest'];q.Samples=List[Double]([q.S0,q.S1]);l.Steps.Add(q)
 r=C.StairGeometry.BuildFromLayout(o,l);assert r.Steps.Count>0 and all(b.IsValid and b.IsSolid for b in r.Steps),(key,list(r.Warnings));assert r.RailingLeft.Count>0 and r.RailingRight.Count>0
 for b in list(r.Steps)+list(r.RailingLeft)+list(r.RailingRight):diag.Objects.AddBrep(b,Rhino.DocObjects.ObjectAttributes())
 # Keep original source side faces and risers, omit broad soffit facets. No fill to ground.
 raw=C.StairGeometry.CadSlabFaces(o,l);polys=List[List[G.Point3d]]();areas=0;soffit=0
 for ps in raw:
  if len(ps)<3:continue
  cv=G.PolylineCurve(list(ps)+[ps[0]]);amp=G.AreaMassProperties.Compute(cv)
  if amp is None or amp.Area<.0001:continue
  ok,pl=cv.TryGetPlane(.0001);assert ok
  horizontal=max(p.Z for p in ps)-min(p.Z for p in ps)<.0001
  if row['terminal_riser']:
   end=G.Line(G.Point3d(*sec[-1]['a'],0),G.Point3d(*sec[-1]['b'],0))
   if all(end.DistanceTo(G.Point3d(p.X,p.Y,0),False)<.001 for p in ps):continue
  if not horizontal and abs(pl.Normal.Z)>.001:soffit+=1;continue
  polys.Add(ps);areas+=amp.Area
 if row['terminal_riser']:
  a,b=sec[-1]['a'],sec[-1]['b'];z=row['cells'][-1]['z'];ps=pts([[*a,z],[*b,z],[*b,upper],[*a,upper]]);polys.Add(ps);areas+=G.AreaMassProperties.Compute(G.PolylineCurve(list(ps)+[ps[0]])).Area
 body=C.StairGeometry.CadOpenShell(polys,.001);assert body and body.IsValid and not body.IsSolid,(key,'source open join failed');after=G.AreaMassProperties.Compute(body).Area;assert abs(after-areas)<max(.1,areas*1e-8),(key,after,areas);add(body,key,'stair_body_with_side_panels','2F',BeamEnvelope=120,OpenBottom=True,TerminalElevation=upper)
 native.append({'key':key,'native_closed_bodies':r.Steps.Count,'native_left_rail_parts':r.RailingLeft.Count,'native_right_rail_parts':r.RailingRight.Count,'warnings':list(r.Warnings),'kept_source_faces':body.Faces.Count,'omitted_soffit_facets':soffit,'body_area':after})
# Grand adapter preserves CAD branching / seating polygons and uses the original source welding/open joining.
B=J['grand']['basis'];O=B['O'];U=B['U'];V=B['V'];dx=J['dx'];polys=List[List[G.Point3d]]();areas=0
for f in J['grand']['base_faces']:
 assert not f.get('holes');p=[[O[0]+U[0]*a+V[0]*b+dx,O[1]+U[1]*a+V[1]*b,z]for a,b,z in f['outer']];p=p[:-1]if p[0]==p[-1]else p;polys.Add(pts(p));areas+=G.AreaMassProperties.Compute(G.PolylineCurve([G.Point3d(*q)for q in p+[p[0]]])).Area
for f in J['grand']['side_faces']:
 if f['region']in [22,32]:
  stations=[(q[0]-dx-O[0])*V[0]+(q[1]-O[1])*V[1]for q in f['outer'][:2]]
  if all(abs(t-8550.0378)<.01 for t in stations):continue
 p=f['outer'][:-1];polys.Add(pts(p));areas+=G.AreaMassProperties.Compute(G.PolylineCurve([G.Point3d(*q)for q in p+[p[0]]])).Area
body=C.StairGeometry.CadOpenShell(polys,.001);source_area=G.AreaMassProperties.Compute(body).Area if body else None
if body is None or abs(source_area-areas)>max(.1,areas*1e-8):
 # The author's global point welding/T-junction pass drops faces for this branched CAD.
 # Preserve exact per-face CAD loops and use native planar joining, rejecting any area loss.
 pieces=[]
 for ps in polys:
  b=G.Brep.CreatePlanarBreps(G.PolylineCurve(list(ps)+[ps[0]]),.00001);assert b and len(b)==1;pieces.extend(b)
 joined=G.Brep.JoinBreps(pieces,.00001);assert joined and len(joined)==1;body=joined[0]
after=G.AreaMassProperties.Compute(body).Area;assert body.IsValid and not body.IsSolid and abs(after-areas)<max(.1,areas*1e-8)
(W/'grand-source-adaptation.json').write_text(json.dumps({'source_join_area':source_area,'expected_area':areas,'exact_join_area':after,'faces':body.Faces.Count,'reason':'original global welding/T-junction pass changes this branched CAD; exact-loop join used'},indent=2))
add(body,'grand','stair_body_with_side_panels','3F',BeamEnvelope=120,OpenBottom=True,CADAdapter='exact native planar join after source join fails area guard',UpperElevation=8600,LowerElevation=5400)
for r in J['finish']:
 p=pts([[x,y,r['base_z']]for x,y in r['outer'][:-1]]);b=C.StairGeometry.CadPrism(p,r['base_z'],r['top_z'],.001);assert b and b.IsValid and b.IsSolid;vol=abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume);assert abs(vol-r['area']*10)<max(.5,vol*1e-8);add(b,r['assembly'],'stair_tread_finish','3F'if r['assembly']=='grand'else'2F',Cell=r['cell'],FinishThickness=10,NoseProjection=10,BaseZ=r['base_z'],FinishTop=r['top_z'],SourceMethod='original StairGeometry.Prism')
assert out.Write(str(W/'stairs-source-parts.3dm'),8);assert diag.Write(str(W/'source-native-comparison.3dm'),8);(W/'source-build-report.json').write_text(json.dumps({'records':records,'native_runs':native,'grand_side_faces':len(J['grand']['side_faces']),'finish_count':len(J['finish']),'source_compiled':True,'source_structural_output_used':True,'native_rail_generated_for_comparison':True,'final_rail_style':'original project 80x40 + vertical pickets; adapted independently'},ensure_ascii=False,indent=2));print({'native_runs':native,'objects':len(records),'finish':len(J['finish']),'grand_faces':body.Faces.Count})
