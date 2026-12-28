import Rhino,System,json,math
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-20261106');st=json.loads((out/'build-state.json').read_text());path=doc.Objects.FindId(Guid('0d490f10-960e-4f5e-8f9b-ae25183e40d6')).Geometry;ok,poly=path.TryGetPolyline();a=list(poly)[-1];end=list(poly)[0];ex=rg.Vector3d(end.X-a.X,end.Y-a.Y,0);ex.Unitize();ey=rg.Vector3d(-ex.Y,ex.X,0)
t=rg.Transform.Identity;t.M00=ex.X;t.M01=ex.Y;t.M03=-a.X*ex.X-a.Y*ex.Y;t.M10=ey.X;t.M11=ey.Y;t.M13=-a.X*ey.X-a.Y*ey.Y
lo=1e99;hi=-1e99;bad=[];rads=[]
for id in st['ids']:
 o=doc.Objects.FindId(Guid(id));g=o.Geometry.DuplicateBrep();g.Transform(t);box=g.GetBoundingBox(True);lo=min(lo,box.Min.X);hi=max(hi,box.Max.X)
 if box.Min.X<-.01 or box.Max.X>st['target_plan_length']+.01:bad.append({'id':id,'min':box.Min.X,'max':box.Max.X})
 if not o.Geometry.IsValid or not o.Geometry.IsSolid:raise Exception('Invalid solid')
spacing=[]
for id in st['ids']:
 o=doc.Objects.FindId(Guid(id))
 if o.Attributes.GetUserString('role')=='Contour-Pipe-R5':spacing.append(json.loads(o.Attributes.GetUserString('station_data'))['station'])
spacing.sort();gaps=[b-a for a,b in zip(spacing,spacing[1:])]
result={'count':len(st['ids']),'all_valid_solid':True,'end_station_min':lo,'end_station_max':hi,'target_end':st['target_plan_length'],'end_exceedance_objects':bad,'contour_spacing_min':min(gaps),'contour_spacing_max':max(gaps),'source_geometry_unchanged':st['source_crc_equal'],'maximum_baseline_z_error':st['max_bottom_height_error'],'views':[v.ActiveViewport.Name for v in doc.Views]}
(out/'geometry-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
if bad:raise Exception('End clip exceeds '+str(len(bad)))
