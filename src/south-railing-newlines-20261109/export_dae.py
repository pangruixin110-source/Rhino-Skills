from pathlib import Path
import rhino3dm as r,json,xml.etree.ElementTree as E
out=Path(__file__).resolve().parent;opt=json.loads((out/'optimization.json').read_text());f=r.File3dm.Read(opt['final_local_mesh_path']);pos=[];norm=[];tri=[];offset=0
for obj in f.Objects:
 m=obj.Geometry
 for i in range(len(m.Vertices)):
  v=m.Vertices[i];pos.extend([format(v.X,'.9g'),format(v.Y,'.9g'),format(v.Z,'.9g')]);n=m.Normals[i];norm.extend([format(n.X,'.8g'),format(n.Y,'.8g'),format(n.Z,'.8g')])
 for face in m.Faces:
  a,b,c,d=face;tri.extend([a+offset,b+offset,c+offset])
  if c!=d:tri.extend([a+offset,c+offset,d+offset])
 offset+=len(m.Vertices)
ns='http://www.collada.org/2005/11/COLLADASchema';E.register_namespace('',ns)
def node(parent,tag,attr={},text=None):
 x=E.SubElement(parent,'{'+ns+'}'+tag,attr)
 if text is not None:x.text=text
 return x
root=E.Element('{'+ns+'}COLLADA',{'version':'1.4.1'});asset=node(root,'asset');node(asset,'created',text='2026-11-09T00:00:00Z');node(asset,'modified',text='2026-11-09T00:00:00Z');node(asset,'unit',{'name':'millimeter','meter':'0.001'});node(asset,'up_axis',text='Z_UP');lib=node(root,'library_geometries');g=node(lib,'geometry',{'id':'railing','name':'OptimizedRailing'});mesh=node(g,'mesh')
for name,values in [('positions',pos),('normals',norm)]:
 s=node(mesh,'source',{'id':name});node(s,'float_array',{'id':name+'-array','count':str(len(values))},' '.join(values));tc=node(s,'technique_common');ac=node(tc,'accessor',{'source':'#'+name+'-array','count':str(offset),'stride':'3'})
 for label in ['X','Y','Z']:node(ac,'param',{'name':label,'type':'float'})
v=node(mesh,'vertices',{'id':'vertices'});node(v,'input',{'semantic':'POSITION','source':'#positions'});ts=node(mesh,'triangles',{'count':str(len(tri)//3)});node(ts,'input',{'semantic':'VERTEX','source':'#vertices','offset':'0'});node(ts,'input',{'semantic':'NORMAL','source':'#normals','offset':'1'});node(ts,'p',text=' '.join(str(i) for x in tri for i in (x,x)))
ls=node(root,'library_visual_scenes');vs=node(ls,'visual_scene',{'id':'Scene','name':'Scene'});nd=node(vs,'node',{'id':'RailingNode','name':'OptimizedRailing','type':'NODE'});node(nd,'instance_geometry',{'url':'#railing'});scene=node(root,'scene');node(scene,'instance_visual_scene',{'url':'#Scene'})
path=out/'20261109-栏杆-SU轻量-局部坐标.dae';E.ElementTree(root).write(path,encoding='utf-8',xml_declaration=True);doc=E.parse(path);assert len(tri)//3==opt['final_triangles'];opt.update(dae_path=str(path),dae_triangles=len(tri)//3,dae_vertices=offset,dae_xml_valid=True,dae_bytes=path.stat().st_size);(out/'optimization.json').write_text(json.dumps(opt,ensure_ascii=False,indent=2));print({'dae_bytes':path.stat().st_size,'triangles':len(tri)//3,'vertices':offset})
