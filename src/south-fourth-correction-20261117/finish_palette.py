import Rhino,System,json,colorsys
from System.Drawing import Color
R='.//artifacts/south-fourth-correction-20261117/';S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True
base={x['id']:x for x in json.load(open(R+'baseline-objects.json'))};height_changes=[];layer_changes=[];color_changes=[]
objs=[o for o in doc.Objects.GetObjectList(S) if not o.IsInstanceDefinitionGeometry]
for o in objs:
 a=o.Attributes;sid=str(o.Id);previous=a.GetUserString('PreviousModelLayer')
 if previous:layer_changes.append({'id':sid,'from':previous,'to':doc.Layers[a.LayerIndex].FullPath})
 if a.GetUserString('HeightRevision')=='20261117-user-corrected':
  b=o.Geometry.GetBoundingBox(True);height_changes.append({'id':sid,'role':a.GetUserString('AIRole'),'floor':a.GetUserString('AIFloor'),'old_z':[base[sid]['bbox'][0][2],base[sid]['bbox'][1][2]],'new_z':[b.Min.Z,b.Max.Z]})
def yellow(c):
 h,s,v=colorsys.rgb_to_hsv(c.R/255,c.G/255,c.B/255);return 42<=h*360<=78 and s>=.25 and v>=.25
for l in list(doc.Layers):
 if l.IsDeleted or not (yellow(l.Color) or yellow(l.PlotColor)):continue
 name=l.FullPath;copy=l
 if yellow(copy.Color):copy.Color=Color.FromArgb(210,210,210)
 if yellow(copy.PlotColor):copy.PlotColor=Color.FromArgb(210,210,210)
 ok=doc.Layers.Modify(copy,l.Index,True)
 actual=doc.Layers[l.Index]
 if yellow(actual.Color) or yellow(actual.PlotColor):raise Exception('Could not recolor '+name+' modify='+str(ok))
 color_changes.append(name)
allobjects=list(doc.Objects.GetObjectList(S))
for idef in doc.InstanceDefinitions:
 if not idef.IsDeleted:allobjects.extend(list(idef.GetObjects() or []))
seen=set();override_count=0
for o in allobjects:
 sid=str(o.Id)
 if sid in seen:continue
 seen.add(sid);aa=o.Attributes
 if yellow(aa.ObjectColor):
  aa=aa.Duplicate();aa.ObjectColor=Color.FromArgb(210,210,210);aa.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent if o.IsInstanceDefinitionGeometry else Rhino.DocObjects.ObjectColorSource.ColorFromLayer
  assert doc.Objects.ModifyAttributes(o.Id,aa,True);override_count+=1
report={'height_changes':height_changes,'category_reassigned':layer_changes,'yellow_layers_recolored':color_changes,'yellow_object_overrides':override_count,'model_layers':[l.FullPath for l in doc.Layers if not l.IsDeleted and l.FullPath.startswith('AI建模::')]};json.dump(report,open(R+'layout-height-journal.json','w'),ensure_ascii=False,indent=2)
assert not any(yellow(l.Color) or yellow(l.PlotColor) for l in doc.Layers if not l.IsDeleted)
assert all(l.FullPath.count('::')==1 for l in doc.Layers if not l.IsDeleted and l.FullPath.startswith('AI建模::'))
assert next(l for l in doc.Layers if l.FullPath=='AI建模::建-墙-砖').Color==Color.FromArgb(210,210,210)
doc.Views.Redraw();result={'dependent_heights_corrected':len(height_changes),'objects_relayered':len(layer_changes),'yellow_layers_recolored':len(color_changes),'object_overrides':override_count,'model_layers':report['model_layers']}
