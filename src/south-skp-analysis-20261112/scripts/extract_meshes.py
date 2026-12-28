from skp_api import *
from pathlib import Path
import json,time
from collections import Counter
r=Path('.//artifacts/south-skp-analysis-20261112');sel=json.load(open(r/'selection.json',encoding='utf-8'));api=API()
for path in Path('/Desktop/inputs/20261112/163-20261110 小学修改-新修改-p').glob('*.skp'):
 label='facade' if '立面' in path.name else 'main';wanted=set(sel[label+'_paths']);meta={x['path']:x for x in json.load(open(r/(label+'-inventory.json'),encoding='utf-8'))['rows']};ancestors={'root'}
 for q in wanted:
  ps=q.split('/')
  ancestors.update('/'.join(ps[:i]) for i in range(1,len(ps)+1))
 model=api.load(path);cache={};geos=[];instances=[];errors=[];materials=Counter();t=time.time()
 def direct_mesh(ent):
  key=ent.ptr
  if key in cache:return cache[key]
  vertices=[];triangles=[];face_info=[];face_mats=Counter();actual_faces=0
  for face in api.refs('SUEntitiesGetNumFaces','SUEntitiesGetFaces',ent):
   de=api.cast('SUFaceToDrawingElement',face)
   if api.boolean('SUDrawingElementGetHidden',de):continue
   lay=api.outref('SUDrawingElementGetLayer',de)
   if api.boolean('SULayerGetVisibility',lay) is False:continue
   helper=Ref();rc=api.bind('SUMeshHelperCreate',[C.POINTER(Ref),Ref])(C.byref(helper),face)
   if rc:errors.append({'kind':'tessellation','rc':rc});continue
   nv=api.num('SUMeshHelperGetNumVertices',helper);nt=api.num('SUMeshHelperGetNumTriangles',helper)
   if nv and nt:
    pts=(Pt*nv)();got=C.c_size_t();rc=api.bind('SUMeshHelperGetVertices',[Ref,C.c_size_t,C.POINTER(Pt),C.POINTER(C.c_size_t)])(helper,nv,pts,C.byref(got));assert rc==0
    ids=(C.c_size_t*(nt*3))();used=C.c_size_t();rc=api.bind('SUMeshHelperGetVertexIndices',[Ref,C.c_size_t,C.POINTER(C.c_size_t),C.POINTER(C.c_size_t)])(helper,nt*3,ids,C.byref(used));assert rc==0
    off=len(vertices);vertices.extend([p.x,p.y,p.z] for p in pts);triangles.extend([ids[k]+off,ids[k+1]+off,ids[k+2]+off] for k in range(0,used.value,3));face_info.append((len(triangles)-used.value//3,len(triangles),api.pid('SUFaceToEntity',face)));actual_faces+=1
    mat=Ref();rr=api.bind('SUFaceGetFrontMaterial',[Ref,C.POINTER(Ref)])(face,C.byref(mat))
    if rr==0:face_mats[api.string('SUMaterialGetName',mat)]+=1
   api.bind('SUMeshHelperRelease',[C.POINTER(Ref)])(C.byref(helper))
  idx=len(geos);v=np.array(vertices,dtype=np.float64).reshape(-1,3);f=np.array(triangles,dtype=np.int32).reshape(-1,3);geos.append((v,f));cache[key]=idx;materials.update(face_mats);return idx
 def walk(ent,parentid):
  for kind,ns,gs in [('group','SUEntitiesGetNumGroups','SUEntitiesGetGroups'),('instance','SUEntitiesGetNumInstances','SUEntitiesGetInstances')]:
   pre='SUGroup' if kind=='group' else 'SUComponentInstance'
   for i,o in enumerate(api.refs(ns,gs,ent)):
    pid=api.pid(pre+'ToEntity',o);q=parentid+'/'+kind[0]+str(i)+'@'+str(pid)
    if q not in ancestors:continue
    child=api.outref('SUGroupGetEntities',o) if kind=='group' else api.outref('SUComponentDefinitionGetEntities',api.outref('SUComponentInstanceGetDefinition',o))
    if q in wanted:
     idx=direct_mesh(child);row=dict(meta[q]);row['geometry_index']=idx;instances.append(row)
    walk(child,q)
 walk(api.outref('SUModelGetEntities',model),'root');arrays={}
 for i,(v,f) in enumerate(geos):arrays['v'+str(i)]=v;arrays['f'+str(i)]=f
 np.savez_compressed(r/(label+'-geometries.npz'),**arrays);(r/(label+'-meshes.json')).write_text(json.dumps({'instances':instances,'errors':errors,'face_material_counts':dict(materials)},ensure_ascii=False),encoding='utf-8');summary={'label':label,'instances':len(instances),'unique_direct_geometries':len(geos),'unique_triangles':sum(len(f) for v,f in geos),'instanced_triangles':sum(len(geos[x['geometry_index']][1]) for x in instances),'errors':len(errors),'seconds':round(time.time()-t,2)};print(json.dumps(summary,ensure_ascii=True),flush=True);api.release(model)
api.finish()
