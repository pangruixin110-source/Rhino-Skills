import json,numpy as np,struct
from pathlib import Path
from shapely.geometry import Polygon,LineString,shape
from shapely import constrained_delaunay_triangles
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');src=r.parent/'south-rhino-facade-20261112';data=json.load(open(src/'facade-adapted.json'));raw=(src/'facade-adapted.bin').read_bytes();plans=json.load(open(r/'edge-plan.json'));audit=json.load(open(r/'footprint-summary.json'))['failed'];sources={int(x['source_index']) for x in audit};state={'failures':[{'instance_index':x['instance_index']} for x in plans if x['source_index'] in sources]};out=[];stream=open(r/'audit-fallback.bin','wb')
def clip(poly,axis,bound,keepgreater):
 if len(poly)<3:return []
 result=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  da=float(a@axis-bound);db=float(b@axis-bound);ina=da>=-1e-8 if keepgreater else da<=1e-8;inb=db>=-1e-8 if keepgreater else db<=1e-8
  if ina:result.append(a)
  if ina!=inb:result.append(a+(b-a)*da/(da-db))
 return result
for failure in state['failures']:
 row=plans[failure['instance_index']];item=data['instances'][row['instance_index']];g=data['geometries'][item['geometry_index']];o=g['offset'];v=np.frombuffer(raw,dtype='<f8',count=g['vertices']*3,offset=o).reshape(-1,3)+item['origin_mm'];f=np.frombuffer(raw,dtype='<i4',count=g['triangles']*3,offset=o+g['vertices']*24).reshape(-1,3)
 for pi,piece in enumerate(row['pieces']):
  P=shape(piece['allowed_local']);triangles=[]
  for tt in v[f]:
   t=tt.copy();t[:,:2]+=piece['shift_xy'];poly=clip(list(t),np.array([0,0,1.]),piece['zmin'],True);poly=clip(poly,np.array([0,0,1.]),piece['zmax'],False)
   if len(poly)<3:continue
   n=np.cross(t[1]-t[0],t[2]-t[0]);nn=np.linalg.norm(n)
   if nn<1e-9:continue
   if abs(n[2])<nn*1e-5:
    xy=np.array(poly)[:,:2];d=xy[np.linalg.norm(xy-xy[0],axis=1).argmax()]-xy[0];length=np.linalg.norm(d)
    if length<1e-8:continue
    d/=length;u=np.r_[d,0.];us=np.array(poly)@u;origin=np.array([0.,0.]);off=xy[0]-d*(xy[0]@d);line=LineString([off+d*us.min(),off+d*us.max()]);intersection=line.intersection(P);lines=[intersection] if intersection.geom_type=='LineString' else list(intersection.geoms) if hasattr(intersection,'geoms') else []
    for line in lines:
     if line.geom_type!='LineString' or line.length<1e-8:continue
     vals=np.array(line.coords)@d;part=clip(poly,u,float(vals.min()),True);part=clip(part,u,float(vals.max()),False)
     for j in range(1,len(part)-1):triangles.append([part[0],part[j],part[j+1]])
   else:
    poly2=Polygon(np.array(poly)[:,:2]);inter=poly2.intersection(P)
    if inter.is_empty:continue
    for tri in constrained_delaunay_triangles(inter).geoms:
     xy=np.array(tri.exterior.coords)[:3];zs=t[0,2]-(xy-t[0,:2])@n[:2]/n[2];triangles.append(np.column_stack([xy,zs]))
  if triangles:
   pts=np.round(np.array(triangles).reshape(-1,3),5);unique,ids=np.unique(pts,axis=0,return_inverse=True);faces=ids.reshape(-1,3);keep=np.linalg.norm(np.cross(unique[faces[:,1]]-unique[faces[:,0]],unique[faces[:,2]]-unique[faces[:,0]]),axis=1)>1e-6;faces=faces[keep];off=stream.tell();stream.write(unique.astype('<f8').tobytes());stream.write(faces.astype('<i4').tobytes());out.append({'instance_index':row['instance_index'],'source_index':row['source_index'],'piece_index':pi,'vertices':len(unique),'triangles':len(faces),'offset':off,'piece':piece})
stream.close();json.dump(out,open(r/'audit-fallback.json','w'),indent=2);print('fallback pieces',len(out),'sources',len(state['failures']))
