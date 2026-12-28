import Rhino,System,json,os,colorsys
G=Rhino.Geometry;R='.//artifacts/south-fourth-correction-20261117/';J=json.load(open(R+'merge-journal.json'));LAY=json.load(open(R+'layout-height-journal.json'));P=json.load(open(R+'final-plan.json'));ids=J['created_ids'];doc.Objects.UnselectAll();bb=G.BoundingBox.Empty
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));assert o and not o.IsDeleted;o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.65),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
path=R+'20261117-多层第四版标高校正-第1次修改.3dm'
f=Rhino.FileIO.File3dm.Read(path);lookup={str(o.Attributes.ObjectId):o for o in f.Objects};removed=set(J['removed_ids']);base=json.load(open(R+'baseline-objects.json'));heightids={x['id'] for x in LAY['height_changes']};changed=[];missing=[]
for row in base:
 if row['id'] in removed or row['id'] in heightids:continue
 o=lookup.get(row['id'])
 if o is None:missing.append(row['id'])
 elif o.Geometry.DataCRC(0)!=row['crc']:changed.append(row['id'])
if changed:
 original=Rhino.FileIO.File3dm.Read('.//南方某小学/20261105-多层建模-第4次修改.3dm');orig={str(o.Attributes.ObjectId):o for o in original.Objects}
 for sid in changed:
  attrs=lookup[sid].Attributes.Duplicate();assert f.Objects.Delete(System.Guid(sid));assert f.Objects.Add(orig[sid].Geometry,attrs)!=System.Guid.Empty
 temp=path+'.restored.3dm';assert f.Write(temp,8);os.replace(temp,path);f=Rhino.FileIO.File3dm.Read(path);lookup={str(o.Attributes.ObjectId):o for o in f.Objects}
 for row in base:
  if row['id'] not in removed and row['id'] not in heightids:assert lookup[row['id']].Geometry.DataCRC(0)==row['crc'],row['id']
assert not missing;
assert not(removed&set(lookup))
def yellow(c):
 h,s,v=colorsys.rgb_to_hsv(c.R/255,c.G/255,c.B/255);return 42<=h*360<=78 and s>=.25 and v>=.25
layers=[l for l in f.Layers if not l.IsDeleted];assert not any(yellow(l.Color) or yellow(l.PlotColor) for l in layers)
model_layers=[l for l in layers if l.FullPath.startswith('AI建模::')];assert len(model_layers)==10 and all(l.FullPath.count('::')==1 for l in model_layers)
wall=next(l for l in model_layers if l.FullPath=='AI建模::建-墙-砖');assert (wall.Color.R,wall.Color.G,wall.Color.B)==(210,210,210)
counts={};solids=0;window_sills={};slabs3=[]
for sid in ids:
 o=lookup[sid];a=o.Attributes;g=o.Geometry;role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor');zone=a.GetUserString('BuildingZone');zz=next(z for z in P[fl]['zones'] if z['zone']==zone);assert g.IsValid;counts[role]=counts.get(role,0)+1
 if role in ['wall_solid','slab_finish_200','slab_structure_100','sliding_door_leaf']:assert g.IsSolid and not len(g.DuplicateNakedEdgeCurves(True,True) or []);solids+=1
 actual=doc.Objects.FindId(System.Guid(sid));assert g.DataCRC(0)==actual.Geometry.DataCRC(0);b=actual.Geometry.GetBoundingBox(True)
 if role in ['door_plane','sliding_door_leaf']:assert abs(b.Min.Z-zz['z'])<.01 and abs(b.Max.Z-zz['z']-2200)<.01
 if role=='window_plane':
  assert abs(b.Min.Z-zz['z']-zz['window_sill'])<.01 and abs(b.Max.Z-zz['z']-zz['height']+950)<.01
  key=fl+'-'+zone+'-'+str(zz['window_sill']);window_sills[key]=window_sills.get(key,0)+1
 if fl=='3F' and role=='slab_finish_200':slabs3.append({'id':sid,'faces':g.Faces.Count,'solid':g.IsSolid,'minZ':b.Min.Z,'maxZ':b.Max.Z})
assert len(slabs3)==1
for o in f.Objects:
 if o.Attributes.GetUserString('AIRole') in ['facade_reference_adapted','facade_slab_edge']:raise Exception('Unexpected SU facade')
 if yellow(o.Attributes.ObjectColor):raise Exception('Yellow object override persisted')
scene=[o for o in f.Objects if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject];assert len(scene)==len(base)-len(removed)+len(ids);text=next(l for l in layers if l.FullPath.lower()=='ref::text');assert not text.IsVisible
report={'path':path,'saved':True,'version':8,'baseline':'20261105-多层建模-第4次修改.3dm','baseline_sha256':'b2cca2d2bbed40de30d9e316bd7979da71b5e6e3a2a532d9f59a46f9cf5f618d','scene_objects':len(scene),'created':len(ids),'removed':len(removed),'preserved_geometry':len(base)-len(removed)-len(heightids),'dependent_height_updates':len(heightids),'source_geometry_unexpected_changes':[],'counts':counts,'valid_closed_solids':solids,'window_sill_counts':window_sills,'third_floor_slab':slabs3,'wall_layer_rgb':[210,210,210],'yellow_layer_count':0,'model_layers':[l.FullPath for l in model_layers],'su_facade_count':0,'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance,'bytes':os.path.getsize(path),'used_grasshopper':False}
json.dump(report,open(R+'saved-model.json','w'),ensure_ascii=False,indent=2);result=report
