import Rhino,json
R='.//artifacts/south-update-20261125/';J=json.load(open(R+'final-report.json'));f=Rhino.FileIO.File3dm.Read(J['path']);B=json.load(open(R+'building-report.json'));out=[]
for sid in B['walls'][:10]:
 o=next(o for o in f.Objects if str(o.Attributes.ObjectId)==sid);u=o.Attributes.GetUserStrings();ob=doc.Objects.FindId(o.Attributes.ObjectId);uu=ob.Attributes.GetUserStrings();out.append({'id':sid,'file':{k:u[k]for k in u.AllKeys},'doc':{k:uu[k]for k in uu.AllKeys}})
result=out
