import Rhino,json
G=Rhino.Geometry;result={'Brep':[n for n in dir(G.Brep)if'Mesh'in n or'Duplicate'in n or'Epsilon'in n],'Face':[n for n in dir(G.BrepFace)if'Mesh'in n],'doc':str(getattr(G.BrepFace,'SetMesh',None).__doc__)}
