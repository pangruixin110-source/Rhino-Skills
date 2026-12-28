import Rhino,json,importlib.util
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-lower-teaching-walls-20261126');F=Rhino.FileIO.File3dm.Read(str(W/'wall-parts.3dm'));P=json.loads((W/'qa-plan.json').read_text());s=importlib.util.spec_from_file_location('kernel','/.codex/skills/rhino-planar-solids/scripts/planar_solids.py');K=importlib.util.module_from_spec(s);s.loader.exec_module(K);report={}
for fl,p in P.items():
 bs=[o.Geometry for o in F.Objects if o.Attributes.GetUserString('AIFloor')==fl];assert bs;air=K.audit_air_columns(bs,p['rooms'],.001);passed=[]
 for t in p['tests']:
  pt=G.Point3d(*t['point']);inside=any(b.IsPointInside(pt,.001,True)for b in bs);assert inside==t['solid'],(fl,t,inside);passed.append(t['id'])
 report[fl]={'air':air,'opening_probes_passed':passed,'solid_count':len(bs)}
(W/'native-qa.json').write_text(json.dumps({'passed':True,'floors':report},ensure_ascii=False,indent=2));print({fl:{'rooms':len(P[fl]['rooms']),'opening_probes':len(v['opening_probes_passed']),'solid_count':v['solid_count']}for fl,v in report.items()})
