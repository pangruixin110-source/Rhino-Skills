import ctypes as C
import numpy as np
class Ref(C.Structure):_fields_=[('ptr',C.c_void_p)]
class Pt(C.Structure):_fields_=[('x',C.c_double),('y',C.c_double),('z',C.c_double)]
class BBox(C.Structure):_fields_=[('min',Pt),('max',Pt)]
class Xf(C.Structure):_fields_=[('values',C.c_double*16)]
class Color(C.Structure):_fields_=[('r',C.c_ubyte),('g',C.c_ubyte),('b',C.c_ubyte),('a',C.c_ubyte)]
class API:
 def __init__(self):
  self.lib=C.CDLL('/Applications/Rhino 8.app/Contents/Frameworks/SketchUpAPI.framework/Versions/A/SketchUpAPI');self.f={}
  self.bind('SUInitialize',[],None)();self.bind('SUTerminate',[],None)
 def bind(self,n,args,ret=C.c_int):
  if n not in self.f:
   q=getattr(self.lib,n);q.argtypes=args;q.restype=ret;self.f[n]=q
  return self.f[n]
 def string(self,fn,ref):
  s=Ref();self.bind('SUStringCreate',[C.POINTER(Ref)])(C.byref(s));rc=self.bind(fn,[Ref,C.POINTER(Ref)])(ref,C.byref(s));out=''
  if rc==0:
   n=C.c_size_t();self.bind('SUStringGetUTF8Length',[Ref,C.POINTER(C.c_size_t)])(s,C.byref(n));b=C.create_string_buffer(n.value+1);got=C.c_size_t();self.bind('SUStringGetUTF8',[Ref,C.c_size_t,C.c_char_p,C.POINTER(C.c_size_t)])(s,len(b),b,C.byref(got));out=b.value.decode('utf-8',errors='replace')
  self.bind('SUStringRelease',[C.POINTER(Ref)])(C.byref(s));return out
 def num(self,n,ref):
  q=C.c_size_t();rc=self.bind(n,[Ref,C.POINTER(C.c_size_t)])(ref,C.byref(q));assert rc==0,(n,rc);return q.value
 def refs(self,numfn,getfn,ref):
  n=self.num(numfn,ref)
  if not n:return []
  a=(Ref*n)();got=C.c_size_t();rc=self.bind(getfn,[Ref,C.c_size_t,C.POINTER(Ref),C.POINTER(C.c_size_t)])(ref,n,a,C.byref(got));assert rc==0,(getfn,rc);return list(a[:got.value])
 def outref(self,n,ref):
  a=Ref();rc=self.bind(n,[Ref,C.POINTER(Ref)])(ref,C.byref(a));assert rc==0,(n,rc);return a
 def cast(self,n,ref):return self.bind(n,[Ref],Ref)(ref)
 def boolean(self,n,ref):
  a=C.c_bool();rc=self.bind(n,[Ref,C.POINTER(C.c_bool)])(ref,C.byref(a));return bool(a.value) if rc==0 else None
 def bbox(self,n,ref):
  b=BBox();rc=self.bind(n,[Ref,C.POINTER(BBox)])(ref,C.byref(b));return np.array([[b.min.x,b.min.y,b.min.z],[b.max.x,b.max.y,b.max.z]]) if rc==0 else None
 def xf(self,n,ref):
  a=Xf();rc=self.bind(n,[Ref,C.POINTER(Xf)])(ref,C.byref(a));assert rc==0,(n,rc);return np.array(a.values).reshape(4,4,order='F')
 def pid(self,n,ref):
  ent=self.cast(n,ref);x=C.c_int64();rc=self.bind('SUEntityGetPersistentID',[Ref,C.POINTER(C.c_int64)])(ent,C.byref(x));return x.value if rc==0 else 0
 def load(self,path):
  model=Ref();rc=self.bind('SUModelCreateFromFile',[C.POINTER(Ref),C.c_char_p])(C.byref(model),str(path).encode());assert rc==0,('load',rc);return model
 def release(self,model):self.bind('SUModelRelease',[C.POINTER(Ref)])(C.byref(model))
 def material(self,de):
  mat=Ref();rc=self.bind('SUDrawingElementGetMaterial',[Ref,C.POINTER(Ref)])(de,C.byref(mat))
  if rc:return None
  color=Color();rc2=self.bind('SUMaterialGetColor',[Ref,C.POINTER(Color)])(mat,C.byref(color));return {'name':self.string('SUMaterialGetName',mat),'color':[color.r,color.g,color.b] if not rc2 else None}
 def finish(self):self.f['SUTerminate']()
def transform_bbox(bb,m):
 if bb is None:return None
 corners=np.array([[x,y,z,1.] for x in bb[:,0] for y in bb[:,1] for z in bb[:,2]]);p=([联系信息已移除]).T[:,:3]*25.4;return [p.min(0).tolist(),p.max(0).tolist()]
