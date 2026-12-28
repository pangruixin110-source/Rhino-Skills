import Rhino,json,System
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';rows=[]
for f in ['1F','2F','3F','4F','5F','6F','RF','GF']:
 d=json.load(open(r+f+'-source.json'));items=[i for i in d['items'] if i['role']=='slab'];cs=[doc.Objects.FindId(System.Guid(i['source'])).Geometry for i in items if i['closed']];bs=G.Brep.CreatePlanarBreps(cs,.01);rows.append({'floor':f,'closed_curves':[{'area':G.AreaMassProperties.Compute(c).Area,'length':c.GetLength()} for c in cs],'exact_faces':len(bs or []),'exact_area':sum(G.AreaMassProperties.Compute(b).Area for b in bs or []),'holes':[b.Loops.Count-1 for b in bs or []]})
result=rows
