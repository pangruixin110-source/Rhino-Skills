from pathlib import Path
import Rhino,System,json,os
G=Rhino.Geometry
w=Path('.//artifacts/south-mcp-production-20261209')
src=w/'production-optimized-v8.3dm'
f=Rhino.FileIO.File3dm.Read(str(src))
j=json.loads((w/'extra-optimized-report.json').read_text())
matched=json.loads((w/'stair-match.json').read_text())
ids=[next(x['id'] for x in matched['matched'] if x['name']=='2301-整段台阶'),matched['unmatched'][0]['id']]
for oid in ids:
 o=f.Objects.FindId(System.Guid(oid))
 a=o.Attributes.Duplicate();g=o.Geometry
 assert a.Name in ('2301-整段台阶','LOCAL-1F-8-1')
 assert f.Layers[a.LayerIndex].FullPath=='AI建模::建-楼梯'
 if isinstance(g,G.Extrusion):g=g.ToBrep()
 a0=G.AreaMassProperties.Compute(g).Area
 gs=list(G.Brep.JoinBreps([x.DuplicateFace(False) for x in g.Faces],.01) or [])
 assert len(gs)==1 and gs[0].IsValid and gs[0].IsSolid
 b=gs[0]
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 a1=G.AreaMassProperties.Compute(b).Area
 assert abs(a0-a1)<max(1,a0*1e-7)
 a.ObjectId=System.Guid.NewGuid()
 a.SetUserString('MCPRebuildRun','south-mcp-production-20261209')
 a.SetUserString('SourceCADMailUID','189')
 a.SetUserString('LevelBasis','existing measured risers; CAD footprint')
 new=f.Objects.AddBrep(b,a)
 assert f.Objects.Delete(System.Guid(oid))
 j['removed'].append(oid)
 j['new'].append(dict(id=str(new),category='已配准景观台阶',name=a.Name,layer='AI建模::建-楼梯'))
j['failed']=[]
dst=w/'production-final-v8.3dm'
assert not dst.exists() and f.Write(str(dst),8)
(w/'extra-final-report.json').write_text(json.dumps(j,ensure_ascii=False,indent=2))
print(json.dumps(dict(stairs_done=len(ids),failed=len(j['failed']))))
