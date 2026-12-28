from pathlib import Path
import sys,json,math,shutil
W=Path(__file__).resolve().parent;sys.path.insert(0,str(W.parent/'south-cad-preprocess-20261201/python-libs'))
import rhino3dm as R,ezdxf
P=json.load(open(W/'all-processed.json'));model=R.File3dm();model.Settings.ModelUnitSystem=R.UnitSystem.Millimeters;model.Settings.ModelAbsoluteTolerance=.001
cad=ezdxf.new('R2018');cad.units=4;ms=cad.modelspace();stats=[]
# Run only the existing analytic ring reconstruction function, with rhino3dm classes.
s=Path('.//artifacts/south-update-20261125/build_walls.py').read_text();fun=s[s.index('def ringcurve('):s.index('\ndef caps(')];fun=fun.replace('G.ArcCurve(arc)','G.ArcCurve.CreateFromArc(arc)');ns={'G':R,'math':math};exec(fun,ns)
for floor,p in P.items():
 arcs=p['arcs'];source=json.load(open(W.parent/'south-update-20261125'/(floor+'-source.json')));org=source['origin'];count=0
 for role,regions in p['regions'].items():
  color={'wall':(165,165,165,255),'window':(40,130,190,255),'door':(170,75,60,255)}[role];lname=floor+'-'+{'wall':'建-墙-砖','window':'建-窗洞','door':'建-门洞'}[role]
  layer=R.Layer();layer.Name=lname;layer.Color=color;li=model.Layers.Add(layer);cad.layers.new(lname,dxfattribs={'color':7,'true_color':ezdxf.colors.rgb2int(color[:3])})
  for i,region in enumerate(regions):
   for ri,pts in enumerate([region['outer'],*region['holes']]):
    # Arc metadata is part of the input interpretation and not approximated into chord geometry in Rhino export.
    c=ns['ringcurve'](pts,p['z'],arcs)if arcs else R.PolylineCurve([R.Point3d(x,y,p['z'])for x,y in pts]);assert c.IsValid and c.IsClosed
    a=R.ObjectAttributes();a.LayerIndex=li;a.Name=floor+'-'+role+f'-{i+1:03d}-'+('outer'if ri==0 else f'inner-{ri}');a.SetUserString('AIFloor',floor);a.SetUserString('Role',role);a.SetUserString('Region',str(i+1));a.SetUserString('LoopRole','Outer'if ri==0 else 'Inner');a.SetUserString('PreprocessOnly','True');model.Objects.AddCurve(c,a);count+=1
    # DWG-aligned DXF uses original stacked frame XY; z=0 and closed contours, exact arc bulges.
    segs=c.Explode()if isinstance(c,R.PolyCurve)else[];dxfpts=[]
    if segs:
     for seg in segs:
      pt=seg.PointAtStart;bulge=0.
      if isinstance(seg,R.ArcCurve):
       ar=seg.Arc;bulge=math.tan(ar.AngleRadians/4)
       aa=seg.PointAtStart;bb=seg.PointAtEnd;mid=seg.PointAt((seg.Domain.T0+seg.Domain.T1)/2);cross=(mid.X-aa.X)*(bb.Y-aa.Y)-(mid.Y-aa.Y)*(bb.X-aa.X)
       if cross<0:bulge=-bulge
      dxfpts.append((pt.X+org[0],pt.Y+org[1],bulge))
    else:dxfpts=[(x+org[0],y+org[1],0)for x,y in pts[:-1]]
    ms.add_lwpolyline(dxfpts,format='xyb',close=True,dxfattribs={'layer':lname})
 stats.append({'floor':floor,'closed_curves':count,'arcs_metadata':len(arcs)})
mp=W/'20261201-各层墙门窗预处理轮廓.3dm';dp=W/'20261201-各层墙门窗预处理轮廓.dxf';assert model.Write(str(mp),8);cad.saveas(dp)
f=R.File3dm.Read(str(mp));assert all(o.Geometry.IsValid and o.Geometry.IsClosed for o in f.Objects);dx=ezdxf.readfile(dp);assert not dx.audit().has_errors
(W/'line-export-qa.json').write_text(json.dumps({'floors':stats,'3dm_curve_count':len(list(f.Objects)),'all_closed_valid':True,'format':8,'native_reopen':False,'dxf_note':'保留源DWG各层图框位置；3dm采用已对位模型XY与各层楼面Z'},ensure_ascii=False,indent=2));print(stats)
archive=Path('.//南方某小学/测试/20261201-各层CAD预处理');archive.mkdir(parents=True,exist_ok=True)
for pp in [mp,dp,W/'preprocess-summary.json',W/'line-export-qa.json']:shutil.copy2(pp,archive/pp.name)
