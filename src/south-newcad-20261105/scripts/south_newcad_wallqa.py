import Rhino,json,importlib.util
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';p=json.load(open(r+'6F-plan.json'));d=json.load(open(r+'dorm-delta.json'))['6F'];s=importlib.util.spec_from_file_location('shells','/.codex/skills/rhino-operation/scripts/wall_shells.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);rows=[]
for i in d['component_indices']:
 for b in m.build_wall_shell_with_staged_fallback(p['components'][i]):
  before={'valid':b.IsValid,'solid':b.IsSolid,'naked':len(b.DuplicateNakedEdgeCurves(True,True) or [])};b.Transform(G.Transform.Translation(0,0,p['z']));rows.append({'comp':i,'before':before,'after':{'valid':b.IsValid,'solid':b.IsSolid,'naked':len(b.DuplicateNakedEdgeCurves(True,True) or []),'log':b.IsValidWithLog()}})
result=rows
