import Rhino,System,json
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109');st=json.loads((out/'build-state.json').read_text());o=doc.Objects.FindId(Guid(st['ids'][100]));g=o.Geometry
p=rg.MeshingParameters();p.Tolerance=.6;p.RelativeTolerance=0;p.MinimumEdgeLength=1.;p.MaximumEdgeLength=100.;p.GridAngle=Rhino.RhinoMath.ToRadians(45);p.RefineAngle=Rhino.RhinoMath.ToRadians(20);p.SimplePlanes=True;p.RefineGrid=True
ms=list(rg.Mesh.CreateFromBrep(g,p));default=list(rg.Mesh.CreateFromBrep(g,rg.MeshingParameters.Default))
result={'optimized_faces':sum(m.Faces.Count for m in ms),'default_faces':sum(m.Faces.Count for m in default),'topolyline_api':str(rg.Curve.ToPolyline.__doc__),'params':{n:str(getattr(p,n)) for n in ['GridMinCount','GridMaxCount','GridAspectRatio','GridAmplification','RefineGrid','JaggedSeams','SimplePlanes','Tolerance','RelativeTolerance']}}
(out/'mesh-probe.json').write_text(json.dumps(result,indent=2))
