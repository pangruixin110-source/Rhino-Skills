import Rhino, System
types=[Rhino.DocObjects.ViewInfo, Rhino.DocObjects.ViewportInfo, Rhino.FileIO.File3dmViewTable]
out={}
for t in types:
 typ=System.Type.GetType(t.__module__+'.'+t.__name__+', RhinoCommon')
 out[t.__name__]={'ctors':[str(x) for x in typ.GetConstructors()],'methods':[str(x) for x in typ.GetMethods() if any(y in str(x) for y in ['Camera','Viewport','Frustum','Item','Add','Remove','Clear','Target'])]}
result=out
