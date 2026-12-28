import Rhino,System,json,os
G=Rhino.Geometry;r='.//artifacts/south-skp-analysis-20261112/';bb=G.BoundingBox.Empty
for label in ['facade','main']:
 for sid in json.load(open(r+label+'-rhino-ids.json')):
  o=doc.Objects.FindId(System.Guid(sid));doc.Objects.Show(o.Id,True)
  if label=='facade':bb.Union(o.Geometry.GetBoundingBox(True))
doc.Objects.UnselectAll();v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.ZoomBoundingBox(bb);doc.Views.Redraw();doc.ModelUnitSystem=Rhino.UnitSystem.Millimeters
folder='.//南方某小学';n=1
while os.path.exists(folder+'/20261112-SKP立面关联分析-第'+str(n)+'次修改.3dm'):n+=1
path=folder+'/20261112-SKP立面关联分析-第'+str(n)+'次修改.3dm';opts=Rhino.FileIO.FileWriteOptions();ok=doc.WriteFile(path,opts);assert ok
f=Rhino.FileIO.File3dm.Read(path);count=sum(isinstance(o.Geometry,Rhino.Geometry.InstanceReferenceGeometry) for o in f.Objects);idefs=len(list(f.InstanceDefinitions));assert count==31661;assert idefs==2846
result={'path':path,'saved':ok,'objects':count,'instance_definitions':idefs,'units':str(f.Settings.ModelUnitSystem),'bytes':os.path.getsize(path),'active_doc':doc.RuntimeSerialNumber}
json.dump(result,open(r+'saved-model.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
