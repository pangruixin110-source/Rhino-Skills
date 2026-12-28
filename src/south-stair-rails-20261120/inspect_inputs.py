import Rhino,System,json,os,hashlib,shutil
G=Rhino.Geometry;R='.//artifacts/south-stair-rails-20261120/';p='.//artifacts/south-height-20261119/20261119-地上层高23500及楼梯修正-第1次修改.3dm';assert hashlib.sha256(open(p,'rb').read()).hexdigest()=='4b155af2f5b328376ecaee9005908a2b856fcc0c23d10f40f232e055a2240835';shutil.copy2(p,R+'建筑基准.3dm')
f=Rhino.FileIO.File3dm.Read(R+'20261120 楼梯栏杆制作.3dm');rows=[]
for o in f.Objects:
 g=o.Geometry;b=g.GetBoundingBox(True);row={'id':str(o.Attributes.ObjectId),'layer':f.Layers[o.Attributes.LayerIndex].FullPath,'type':g.GetType().FullName,'name':o.Attributes.Name,'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]]}
 if isinstance(g,G.Curve):
  segs=g.DuplicateSegments()or[g];row['closed']=g.IsClosed;row['length']=g.GetLength();row['segments']=[{'start':[s.PointAtStart.X,s.PointAtStart.Y,s.PointAtStart.Z],'end':[s.PointAtEnd.X,s.PointAtEnd.Y,s.PointAtEnd.Z],'length':s.GetLength(),'linear':s.IsLinear(.01)}for s in segs]
 rows.append(row)
r={'layers':[{'name':l.FullPath,'color':[l.Color.R,l.Color.G,l.Color.B],'visible':l.IsVisible}for l in f.Layers],'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance,'objects':rows};json.dump(r,open(R+'sample-survey.json','w'),ensure_ascii=False,indent=2)
Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Grasshopper',False)
import clr;clr.AddReference('Grasshopper');import Grasshopper as GH
io=GH.Kernel.GH_DocumentIO();assert io.Open(R+'20261120 扶梯栏杆制作.gh');gd=io.Document;gd.Enabled=False
objs=[]
for o in gd.Objects:
 row={'id':str(o.InstanceGuid),'type':o.GetType().FullName,'name':o.Name,'nick':o.NickName}
 if hasattr(o,'Params'):
  row['inputs']=[{'name':p.Name,'nick':p.NickName,'access':str(p.Access),'sources':[str(s.InstanceGuid)for s in p.Sources]}for p in o.Params.Input];row['outputs']=[{'id':str(p.InstanceGuid),'name':p.Name,'nick':p.NickName}for p in o.Params.Output]
 if hasattr(o,'Slider'):row['value']=str(o.Slider.Value)
 if hasattr(o,'PersistentData'):row['data']=[str(v)for v in o.PersistentData.AllData(True)]
 if hasattr(o,'ObjectIDs'):row['members']=[str(i)for i in o.ObjectIDs]
 objs.append(row)
json.dump(objs,open(R+'gh-graph.json','w'),ensure_ascii=False,indent=2);result={'sample_layers':r['layers'],'sample_objects':len(rows),'gh_objects':len(objs),'gh_enabled':gd.Enabled}
