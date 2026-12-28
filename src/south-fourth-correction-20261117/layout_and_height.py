import Rhino,System,json,colorsys
from System.Drawing import Color
G=Rhino.Geometry;R='.//artifacts/south-fourth-correction-20261117/';P=json.load(open(R+'final-plan.json'));S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True
objs=[o for o in doc.Objects.GetObjectList(S) if not o.IsInstanceDefinitionGeometry];height_changes=[];layer_changes=[];color_changes=[]
# Adjust support columns and railings that depended on obsolete dormitory elevations.
for o in objs:
 a=o.Attributes;role=a.GetUserString('AIRole');f=a.GetUserString('AIFloor')
 if role not in ['column_solid','railing_plane'] or f not in P or f=='RF':continue
 b=o.Geometry.GetBoundingBox(True);c=b.Center
 if not (80000<=c.X<=101200 and 87500<=c.Y<=104000):continue
 z=P[f]['z'];h=P[f]['height'];xf=G.Transform.Identity
 if role=='column_solid':
  oldh=b.Max.Z-b.Min.Z
  if abs(b.Min.Z-z)<.01 and abs(oldh-h)<.01:continue
  xf.M22=h/oldh;xf.M23=z-xf.M22*b.Min.Z
 else:
  if abs(b.Min.Z-z)<.01:continue
  xf=G.Transform.Translation(0,0,z-b.Min.Z)
 g=o.Geometry.Duplicate();assert g.Transform(xf) and g.IsValid
 if role=='column_solid':assert g.IsSolid
 assert doc.Objects.Replace(o.Id,g);aa=a.Duplicate();aa.SetUserString('BuildingZone','Dormitory' if f in ['3F','4F','5F','6F'] else 'Teaching');aa.SetUserString('FloorBase',str(z));aa.SetUserString('FloorHeight',str(h));aa.SetUserString('HeightRevision','20261117-user-corrected');assert doc.Objects.ModifyAttributes(o.Id,aa,True)
 height_changes.append({'id':str(o.Id),'role':role,'floor':f,'old_z':[b.Min.Z,b.Max.Z],'new_z':[g.GetBoundingBox(True).Min.Z,g.GetBoundingBox(True).Max.Z]})
parent=next(l for l in doc.Layers if not l.IsDeleted and l.ParentLayerId==System.Guid.Empty and l.Name=='AI建模')
# Category-only modeling layers. Floor/zone metadata stays on each object.
C={'建-墙-砖':(210,210,210),'建-窗':(120,185,215),'建-门':(140,105,85),'0-楼板线':(195,200,205),'建-柱-砼':(170,175,180),'建-三维-栏杆':(130,150,165),'场地':(145,158,145),'跑道':(135,65,60),'运动场草坪':(65,120,90),'跑道线':(245,245,245)}
roles={'wall_solid':'建-墙-砖','window_plane':'建-窗','door_plane':'建-门','sliding_door_leaf':'建-门','slab_finish_200':'0-楼板线','slab_structure_100':'0-楼板线','column_solid':'建-柱-砼','railing_plane':'建-三维-栏杆','site_infill':'场地','running_track_finish':'跑道','sports_field_finish':'运动场草坪','sports_lane_paint':'跑道线'}
newlayers={}
for name,rgb in C.items():
 l=next((x for x in doc.Layers if not x.IsDeleted and x.ParentLayerId==parent.Id and x.Name==name),None)
 if l is None:
  l=Rhino.DocObjects.Layer();l.Name=name;l.ParentLayerId=parent.Id;l.Color=Color.FromArgb(*rgb);idx=doc.Layers.Add(l);assert idx>=0;l=doc.Layers[idx]
 else:l.Color=Color.FromArgb(*rgb);assert l.CommitChanges()
 newlayers[name]=l.Index
for o in objs:
 old=doc.Layers[o.Attributes.LayerIndex].FullPath
 if not old.startswith('AI建模::'):continue
 aa=o.Attributes.Duplicate();role=aa.GetUserString('AIRole');name=roles.get(role)
 if name is None:raise Exception('Unclassified modeling object '+str(o.Id)+' '+str(role))
 aa.LayerIndex=newlayers[name];aa.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer;aa.SetUserString('PreviousModelLayer',old);assert doc.Objects.ModifyAttributes(o.Id,aa,True);layer_changes.append({'id':str(o.Id),'from':old,'to':'AI建模::'+name})
# Empty former floor folders are removed only after all objects have been reassigned.
targetids={doc.Layers[i].Id for i in newlayers.values()}
oldlayers=[l for l in doc.Layers if not l.IsDeleted and l.FullPath.startswith('AI建模::') and l.Id not in targetids]
for l in sorted(oldlayers,key=lambda l:-l.FullPath.count('::')):assert doc.Layers.Delete(l.Index,True),'Layer not empty '+l.FullPath

def yellow(c):
 h,s,v=colorsys.rgb_to_hsv(c.R/255,c.G/255,c.B/255);return 42<=h*360<=78 and s>=.25 and v>=.25
for l in doc.Layers:
 if l.IsDeleted:continue
 changed=False
 if yellow(l.Color):l.Color=Color.FromArgb(210,210,210);changed=True
 if yellow(l.PlotColor):l.PlotColor=Color.FromArgb(210,210,210);changed=True
 if changed:assert l.CommitChanges();color_changes.append(l.FullPath)
# Explicit yellow object colors (including block definition members) must not override layers.
allobjects=list(doc.Objects.GetObjectList(S))
for idef in doc.InstanceDefinitions:
 if not idef.IsDeleted:allobjects.extend(list(idef.GetObjects() or []))
seen=set();override_count=0
for o in allobjects:
 if str(o.Id) in seen:continue
 seen.add(str(o.Id));aa=o.Attributes
 if yellow(aa.ObjectColor):
  aa=aa.Duplicate();aa.ObjectColor=Color.FromArgb(210,210,210)
  if o.IsInstanceDefinitionGeometry:aa.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent
  else:aa.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer
  assert doc.Objects.ModifyAttributes(o.Id,aa,True);override_count+=1
report={'height_changes':height_changes,'category_reassigned':layer_changes,'yellow_layers_recolored':color_changes,'yellow_object_overrides':override_count,'model_layers':list(C)};json.dump(report,open(R+'layout-height-journal.json','w'),ensure_ascii=False,indent=2)
assert not any(yellow(l.Color) or yellow(l.PlotColor) for l in doc.Layers if not l.IsDeleted)
assert all(l.FullPath.count('::')==1 for l in doc.Layers if not l.IsDeleted and l.FullPath.startswith('AI建模::'))
doc.Views.Redraw();result={'dependent_heights_corrected':len(height_changes),'objects_relayered':len(layer_changes),'yellow_layers_recolored':len(color_changes),'object_overrides':override_count,'category_layers':len(C)}
