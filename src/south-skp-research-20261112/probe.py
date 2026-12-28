import ctypes as C,json,time
from pathlib import Path
class Ref(C.Structure):_fields_=[('ptr',C.c_void_p)]
lib=C.CDLL('/Applications/Rhino 8.app/Contents/Frameworks/SketchUpAPI.framework/Versions/A/SketchUpAPI')
def fn(n,args,ret=C.c_int):
 f=getattr(lib,n);f.argtypes=args;f.restype=ret;return f
init=fn('SUInitialize',[],None);term=fn('SUTerminate',[],None);version=fn('SUGetAPIVersion',[C.POINTER(C.c_size_t),C.POINTER(C.c_size_t)],None);load=fn('SUModelCreateFromFile',[C.POINTER(Ref),C.c_char_p]);release=fn('SUModelRelease',[C.POINTER(Ref)]);nlay=fn('SUModelGetNumLayers',[Ref,C.POINTER(C.c_size_t)]);layers=fn('SUModelGetLayers',[Ref,C.c_size_t,C.POINTER(Ref),C.POINTER(C.c_size_t)]);lname=fn('SULayerGetName',[Ref,C.POINTER(Ref)]);vis=fn('SULayerGetVisibility',[Ref,C.POINTER(C.c_bool)]);screate=fn('SUStringCreate',[C.POINTER(Ref)]);slen=fn('SUStringGetUTF8Length',[Ref,C.POINTER(C.c_size_t)]);sget=fn('SUStringGetUTF8',[Ref,C.c_size_t,C.c_char_p,C.POINTER(C.c_size_t)]);srelease=fn('SUStringRelease',[C.POINTER(Ref)]);entities=fn('SUModelGetEntities',[Ref,C.POINTER(Ref)])
counts={key:fn('SUEntitiesGetNum'+name,[Ref,C.POINTER(C.c_size_t)]) for key,name in [('groups','Groups'),('instances','Instances'),('faces','Faces')]}
init();v1=C.c_size_t();v2=C.c_size_t();version(C.byref(v1),C.byref(v2));report={'api_version':[v1.value,v2.value],'models':[]}
for p in Path('/Desktop/inputs/20261112/163-20261110 小学修改-新修改-p').glob('*.skp'):
 model=Ref();t=time.time();code=load(C.byref(model),str(p).encode());row={'file':p.name,'load_return':code,'seconds':round(time.time()-t,3)}
 if model.ptr:
  n=C.c_size_t();assert nlay(model,C.byref(n))==0;arr=(Ref*n.value)();got=C.c_size_t();assert layers(model,n.value,arr,C.byref(got))==0;ls=[]
  for layer in arr[:got.value]:
   st=Ref();screate(C.byref(st));lname(layer,C.byref(st));length=C.c_size_t();slen(st,C.byref(length));buf=C.create_string_buffer(length.value+1);written=C.c_size_t();sget(st,len(buf),buf,C.byref(written));visible=C.c_bool();vis(layer,C.byref(visible));ls.append({'name':buf.value.decode(),'visible':visible.value});srelease(C.byref(st))
  row['layers']=ls;ent=Ref();entities(model,C.byref(ent));row['root_counts']={}
  for k,f in counts.items():n=C.c_size_t();rc=f(ent,C.byref(n));row['root_counts'][k]={'rc':rc,'count':n.value}
  release(C.byref(model))
 report['models'].append(row)
term();Path('artifacts/south-skp-research-20261112/probe-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=True,indent=2))
