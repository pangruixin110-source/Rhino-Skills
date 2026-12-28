import Rhino,json,importlib.util
G=Rhino.Geometry;W='.//artifacts/south-windows-20261125/';p=json.load(open(W+'plan.json'));r=p['components'][72];s=importlib.util.spec_from_file_location('solid','/.codex/skills/rhino-planar-solids/scripts/planar_solids.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);bs,qa=m.build_staged_shell(r['component'],r['origin'],.0001);f=Rhino.FileIO.File3dm.Read(W+'base.3dm');old=next(o.Geometry for o in f.Objects if str(o.Attributes.ObjectId)==r['old_ids'][0]);parts=[]
for b in bs:
 bb=b.GetBoundingBox(True);parts.append({'bbox':[list(bb.Min),list(bb.Max)],'volume':G.VolumeMassProperties.Compute(b,True,False,False,False).Volume,'faces':b.Faces.Count})
result={'new_parts':parts,'old_connected_components':len(old.GetConnectedComponents())if hasattr(old,'GetConnectedComponents')else None,'qa':qa};json.dump(result,open(W+'fragment-check.json','w'),indent=2)
cf=Rhino.FileIO.File3dm()
for b in bs:cf.Objects.AddBrep(b,Rhino.DocObjects.ObjectAttributes())
assert cf.Write(W+'fragment-inspection.3dm',8)
