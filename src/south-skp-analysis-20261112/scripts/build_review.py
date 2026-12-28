import Rhino,System,json,struct,scriptcontext as sc
from System.Drawing import Color
G=Rhino.Geometry;r='.//artifacts/south-skp-analysis-20261112/';label=LABEL;d=json.load(open(r+label+'-review.json',encoding='utf-8'));run='south-skp-analysis-20261112';layers={}
colors={'context':(185,190,195),'sample_contact_<=1mm':(45,150,105),'sample_near_1_to_50mm':(55,135,210),'sample_gap_50_to_200mm':(245,170,50),'sample_gap_over_200mm':(215,70,80)}
parentname='主体_局部_site已排除' if label=='main' else '立面_采样距离分组';l=Rhino.DocObjects.Layer();l.Name=parentname;pi=doc.Layers.Add(l);assert pi>=0
for key,rgb in colors.items():
 if (label=='main')!=(key=='context'):continue
 l=Rhino.DocObjects.Layer();l.Name={'context':'原主体参考','sample_contact_<=1mm':'01_采样贴合_1mm内','sample_near_1_to_50mm':'02_采样邻近_1至50mm','sample_gap_50_to_200mm':'03_采样间隔_50至200mm','sample_gap_over_200mm':'04_采样间隔_大于200mm'}[key];l.ParentLayerId=doc.Layers[pi].Id;l.Color=Color.FromArgb(*rgb);idx=doc.Layers.Add(l);assert idx>=0;layers[key]=idx
idxs={};invalid=[]
with open(r+label+'-geometry.bin','rb') as stream:
 for key,data in d['geometries'].items():
  stream.seek(data['offset']);b=stream.read(data['vertices']*24);f=stream.read(data['triangles']*12);mesh=G.Mesh()
  if hasattr(mesh.Vertices,'UseDoublePrecisionVertices'):mesh.Vertices.UseDoublePrecisionVertices=True
  mesh.Vertices.AddVertices([G.Point3d(x,y,z) for x,y,z in struct.iter_unpack('<ddd',b)]);mesh.Faces.AddFaces([G.MeshFace(a,bb,c) for a,bb,c in struct.iter_unpack('<iii',f)]);mesh.Normals.ComputeNormals();mesh.Compact()
  if not mesh.IsValid:invalid.append(key);continue
  a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;idx=doc.InstanceDefinitions.Add('SKP_'+label+'_'+key,'Read-only source mesh; inches normalized to mm',G.Point3d.Origin,[mesh],[a]);assert idx>=0;idxs[key]=idx
if invalid:raise Exception('Invalid source mesh definitions '+str(invalid))
created=[]
for item in d['instances']:
 xf=G.Transform.Identity
 for row in range(4):
  for col in range(4):xf[row,col]=item['world_transform_inches'][row][col]*(25.4 if col==3 and row<3 else 1)
 a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=layers[item['color_class']];a.Name=(item['name'] or item['definition'] or '匿名构件')+' ['+str(item['index'])+']';a.SetUserString('AIRun',run);a.SetUserString('SourceModel',label);a.SetUserString('SourcePath',item['path']);a.SetUserString('SourceInventoryIndex',str(item['index']));a.SetUserString('SourceLayer',item['layer']);a.SetUserString('SourceMaterial',json.dumps(item['material'],ensure_ascii=True));a.SetUserString('DistanceClass',item['color_class']);oid=doc.Objects.AddInstanceObject(idxs[str(item['geometry_index'])],xf,a)
 if oid==System.Guid.Empty:raise Exception('Add instance failed')
 created.append(str(oid))
json.dump(created,open(r+label+'-rhino-ids.json','w'));doc.Strings.SetString('分析说明','两份SKP原坐标对照；不改原件；主体site分支已排除。立面颜色为采样点到主体表面距离分组，不表示已证明构造连接或净空。');doc.Views.Redraw();result={'label':label,'definitions':len(idxs),'instances':len(created),'invalid':invalid}
