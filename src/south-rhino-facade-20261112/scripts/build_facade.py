import Rhino,System,json,struct
from System.Drawing import Color
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-20261112/';data=json.load(open(r+'facade-adapted.json',encoding='utf-8'));run='south-facade-20261112';existing=[o for o in doc.Objects if o.Attributes.GetUserString('AIRun')==run];assert not existing,'Already built; inspect before retry'
def layer(path,color):
 parent=System.Guid.Empty;idx=-1
 for name in path.split('::'):
  old=next((l for l in doc.Layers if l.ParentLayerId==parent and l.Name==name),None)
  if old is None:
   l=Rhino.DocObjects.Layer();l.Name=name;l.ParentLayerId=parent;l.Color=color;idx=doc.Layers.Add(l);old=doc.Layers[idx]
  idx=old.Index;parent=old.Id
 return idx
root=layer('AI建模::立面',Color.White);defs=[];stats=[];b=open(r+'facade-adapted.bin','rb')
for i,x in enumerate(data['geometries']):
 b.seek(x['offset']);v=struct.unpack('<'+'d'*(x['vertices']*3),b.read(x['vertices']*24));faces=struct.unpack('<'+'i'*(x['triangles']*3),b.read(x['triangles']*12));m=G.Mesh();m.Vertices.UseDoublePrecisionVertices=True
 for j in range(0,len(v),3):m.Vertices.Add(v[j],v[j+1],v[j+2])
 for j in range(0,len(faces),3):m.Faces.AddFace(faces[j],faces[j+1],faces[j+2])
 m.Vertices.CombineIdentical(True,True);m.Faces.CullDegenerateFaces();m.Vertices.CullUnused();m.UnifyNormals();m.Normals.ComputeNormals();m.Compact();assert m.IsValid
 geometry=m;kind='Mesh';closed=m.IsClosed
 try:
  brep=G.Brep.CreateFromMesh(m,True)
  if brep:
   brep.MergeCoplanarFaces(.01,.001)
   if brep.IsValid and (not closed or brep.IsSolid):
    if brep.IsSolid and brep.SolidOrientation==G.BrepSolidOrientation.Inward:brep.Flip()
    geometry=brep;kind='Brep'
 except:pass
 at=Rhino.DocObjects.ObjectAttributes();at.LayerIndex=root;at.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;at.MaterialSource=Rhino.DocObjects.ObjectMaterialSource.MaterialFromParent
 di=doc.InstanceDefinitions.Add('XF_FACADE_'+str(i).zfill(4),'SU reference adapted to existing Rhino floor levels; '+x['hash'],G.Point3d.Origin,[geometry],[at]);assert di>=0;defs.append(di);stats.append({'geometry_index':i,'type':kind,'valid':geometry.IsValid,'closed':geometry.IsSolid if kind=='Brep' else geometry.IsClosed,'source_mesh_closed':closed,'faces':geometry.Faces.Count})
b.close();ids=[]
for x in data['instances']:
 dims=[x['bbox_mm'][1][j]-x['bbox_mm'][0][j] for j in range(3)];role='竖向格栅' if dims[2]>1000 and max(dims[:2])<450 else '水平饰带' if dims[2]<=950 and max(dims[:2])>2000 else '立面框与板';zone='宿舍' if x['zone']=='Dormitory' else '教学楼';c=x['color'] or [235,235,230];color=Color.FromArgb(int(c[0]),int(c[1]),int(c[2]));li=layer('AI建模::立面::'+zone+'::'+x['floor']+'::'+role,color);at=Rhino.DocObjects.ObjectAttributes();at.LayerIndex=li;at.ObjectColor=color;at.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromObject;at.Name=x['source_definition'] or role
 for k,val in {'AIRun':run,'AIRole':'facade_reference_adapted','AIFloor':x['floor'],'BuildingZone':x['zone'],'SourceSUPath':x['source_path'],'SourceSUIndex':str(x['source_index']),'ZAdaptation':x['z_method'],'SourceMaterial':str((x['source_material'] or {}).get('name',''))}.items():at.SetUserString(k,val)
 sid=doc.Objects.AddInstanceObject(defs[x['geometry_index']],G.Transform.Translation(*x['origin_mm']),at);assert sid!=System.Guid.Empty;ids.append(str(sid))
json.dump(ids,open(r+'facade-created-ids.json','w'));json.dump(stats,open(r+'facade-definition-checks.json','w'),indent=2);doc.Views.Redraw();result={'instances':len(ids),'defs':len(defs),'brep_definitions':sum(x['type']=='Brep' for x in stats),'closed_definitions':sum(x['closed'] for x in stats),'invalid':sum(not x['valid'] for x in stats)}
