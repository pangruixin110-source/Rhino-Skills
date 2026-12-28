import Rhino,json
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.NormalObjects=True;settings.LockedObjects=True;ids=[]
for o in list(doc.Objects.GetObjectList(settings)):
 role=o.Attributes.GetUserString('AIRole')
 if role not in ['running_track_finish','sports_field_finish','sports_lane_paint']:continue
 offset=15 if role=='sports_lane_paint' else 10;g=o.Geometry.DuplicateBrep();z=g.GetBoundingBox(True).Min.Z;g.Transform(G.Transform.Translation(0,0,4800+offset-z))
 if not g.IsValid or not doc.Objects.Replace(o.Id,g):raise Exception('Paint display correction failed')
 a=o.Attributes.Duplicate();a.SetUserString('PaintDisplayOffsetMM',str(offset));doc.Objects.ModifyAttributes(o.Id,a,True);ids.append(str(o.Id))
if len(ids)!=7:raise Exception('Unexpected paint surfaces')
merge=json.load(open(r+'merge-report.json'));merge['modified_display_ids']=ids;merge['display_change']='Sports paint surfaces offset 10/15mm from slab top only to prevent distant-view depth fighting; structural slab elevations unchanged';json.dump(merge,open(r+'merge-report.json','w'),ensure_ascii=False,indent=2);result={'display_surfaces':len(ids),'slab_geometry_changed':False};doc.Views.Redraw()
