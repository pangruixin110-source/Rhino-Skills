import Rhino,System,json,math
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'final-report.json').read_text());F=Rhino.FileIO.File3dm.Read(J['path']);S=[]
for o in F.Objects:
 if o.Attributes.GetUserString('AIRole')!='slab_solid_120':continue
 for f in o.Geometry.Faces:
  b=f.GetBoundingBox(True)
  if abs(b.Max.Z-b.Min.Z)<.001:S.append((f,b,b.Min.Z))
def present(x,y,z):
 for f,b,zz in S:
  if abs(zz-z)>.01 or not(b.Min.X-.02<=x<=b.Max.X+.02 and b.Min.Y-.02<=y<=b.Max.Y+.02):continue
  p=G.Point3d(x,y,z);ok,u,v=f.ClosestPoint(p)
  if ok and f.PointAt(u,v).DistanceTo(p)<.02 and f.IsPointOnFace(u,v)!=G.PointFaceRelation.Exterior:return True
 return False
R=[]
def check(name,candidates,z):
 good=[p for p in candidates if present(*p,z)];assert good,(name,z,candidates);R.append({'name':name,'z':z,'point':good[0]})
for y in[39000,50700,68000]:
 check('GF-wide-low-'+str(y),[[120952.79,y]],-4500);check('GF-wide-high-'+str(y),[[123692.84,y]],-3100)
C=json.loads((W/'cad-plans.json').read_text())
for i,z in[(43,-3100),(44,-4500)]:
 ps=next(r['points']for r in C[4]['objects']if r['index']==i)
 for k,(a,b)in enumerate(zip(ps[:2],ps[1:3])):
  x,y=(a[0]+b[0])/2,(a[1]+b[1])/2;dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy);check('GF-L-'+str(i)+'-'+str(k),[[x-dy/n*20,y+dx/n*20],[x+dy/n*20,y-dx/n*20]],z)
for key,i in[('ramp-new',181),('ramp-kept',80)]:
 ps=next(r['points']for r in C[5]['objects']if r['index']==i);xmin,xmax=min(p[0]for p in ps)+.04299509665,max(p[0]for p in ps)+.04299509665;mid=(min(p[1]for p in ps)+max(p[1]for p in ps))/2;check(key+'-low',[[xmin-20,mid]],4800);check(key+'-high',[[xmax+20,mid]],5400)
for key,indices in[('south',[77,78,79]),('north',[81,82,83])]:
 pp=[p for r in C[5]['objects']if r['index']in indices for p in r['points']];xmin,xmax=min(p[0]for p in pp)+.04299509665,max(p[0]for p in pp)+.04299509665;y=(min(p[1]for p in pp)+max(p[1]for p in pp))/2;check(key+'-low',[[xmin-20,y]],4800);check(key+'-high',[[xmax+20,y]],5400)
check('curved2F-upper-side-entry',[[54750,49996.77]],4800);check('curved2F-lower1F',[[65120,51016.77]],0)
for k,t in enumerate(json.loads((W/'grand-terminal-qa.json').read_text())['terminal_faces']):
 a,b=t['outer'][:2];x,y=(a[0]+b[0])/2,(a[1]+b[1])/2;dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy);check('grand-last350-'+str(k),[[x-dy/n*20,y+dx/n*20],[x+dy/n*20,y-dx/n*20]],5400)
(W/'connection-qa.json').write_text(json.dumps({'passed':True,'count':len(R),'probes':R},ensure_ascii=False,indent=2));print('Actual slab-interface probes',len(R),'passed')
