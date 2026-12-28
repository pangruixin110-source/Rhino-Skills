import Rhino,System,json,math
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109');st=json.loads((out/'build-state.json').read_text());reports=[]
if len(st['paths'])!=1 or not st['all_valid_solid']:raise Exception('Incomplete paths')
for p in st['paths']:
 path=doc.Objects.FindId(Guid(p['path_id'])).Geometry;ok,poly=path.TryGetPolyline();pts=list(poly)
 if p['label'].startswith('A'):pts.reverse()
 start=pts[0];end=pts[-1];ex0=rg.Vector3d(pts[1].X-start.X,pts[1].Y-start.Y,0);ex0.Unitize();ex1=rg.Vector3d(end.X-pts[-2].X,end.Y-pts[-2].Y,0);ex1.Unitize()
 def matrix(o,ex):
  t=rg.Transform.Identity;t.M00=ex.X;t.M01=ex.Y;t.M03=-o.X*ex.X-o.Y*ex.Y;t.M10=-ex.Y;t.M11=ex.X;t.M13=o.X*ex.Y-o.Y*ex.X;return t
 t0=matrix(start,ex0);t1=matrix(end,ex1);bad=[];minstart=1e99;maxend=-1e99;ss=[]
 for id in p['ids']:
  o=doc.Objects.FindId(Guid(id));g=o.Geometry
  if not g.IsValid or not g.IsSolid:raise Exception('Invalid pipe')
  b=g.DuplicateBrep();b.Transform(t0);lo=b.GetBoundingBox(True).Min.X;b=g.DuplicateBrep();b.Transform(t1);hi=b.GetBoundingBox(True).Max.X;minstart=min(minstart,lo);maxend=max(maxend,hi)
  if lo<-.01 or hi>.01:bad.append({'id':id,'start':lo,'end':hi})
  if o.Attributes.GetUserString('role')=='Contour-Pipe-R5':ss.append(json.loads(o.Attributes.GetUserString('station_data'))['station'])
 if bad:raise Exception('End limits failed '+p['label']+' '+str(bad[:2]))
 ss.sort();gaps=[b-a for a,b in zip(ss,ss[1:])]
 reports.append({'path':p['label'],'pipe_count':len(ss),'handrail_count':p['handrail_count'],'plan_length':p['plan_length'],'3d_length':p['length3d'],'min_start_station':minstart,'max_end_exceedance':maxend,'contour_station_step_min':min(gaps),'contour_station_step_max':max(gaps),'max_bottom_z_error':p['max_bottom_z_error'],'ribbon_joined':p['ribbon_joined'],'toprail_joined':p['toprail_joined'],'turn_gap':p['turn_gap']})
old_remaining=[]
for id in st['replaced_old_ids']:
 if doc.Objects.FindId(Guid(id)) is not None:old_remaining.append(id)
unchanged=all(int(doc.Objects.FindId(Guid(i)).Geometry.DataCRC(0))==v for i,v in st['source_crc'].items())
if old_remaining or not unchanged:raise Exception('Old leftovers or source mutation')
result={'count':st['count'],'paths':reports,'period':4600,'long_length':2000,'short_length':300,'sequence':['long','short','long','short'],'all_valid_solid':True,'old_generated_remaining':len(old_remaining),'source_geometry_unchanged':unchanged,'source_count':len(st['source_crc']),'pipe_radius':5,'handrail_radius':10};(out/'geometry-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
