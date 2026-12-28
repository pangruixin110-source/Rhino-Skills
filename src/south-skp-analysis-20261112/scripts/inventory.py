from skp_api import *
import json,time,sys
from pathlib import Path
from collections import Counter
r=Path('.//artifacts/south-skp-analysis-20261112');api=API()
for path in Path('/Desktop/inputs/20261112/163-20261110 小学修改-新修改-p').glob('*.skp'):
 label='facade' if '立面' in path.name else 'main';t=time.time();model=api.load(path);rows=[];cache={};layers={};maxdepth=0
 for layer in api.refs('SUModelGetNumLayers','SUModelGetLayers',model):layers[layer.ptr]={'name':api.string('SULayerGetName',layer),'visible':api.boolean('SULayerGetVisibility',layer)}
 def scan(ents,parent,pathid,parentvis,parentmaterial,ancestors):
  if len(ancestors)>40:raise Exception('too deep')
  key=ents.ptr
  if key not in cache:
   cache[key]={'groups':api.refs('SUEntitiesGetNumGroups','SUEntitiesGetGroups',ents),'instances':api.refs('SUEntitiesGetNumInstances','SUEntitiesGetInstances',ents),'faces':api.num('SUEntitiesGetNumFaces',ents)}
  data=cache[key]
  for kind,objs in [('group',data['groups']),('instance',data['instances'])]:
   pre='SUGroup' if kind=='group' else 'SUComponentInstance'
   for i,obj in enumerate(objs):
    de=api.cast(pre+'ToDrawingElement',obj);layer=api.outref('SUDrawingElementGetLayer',de);lay=layers.get(layer.ptr,{'name':'?','visible':True});hidden=api.boolean('SUDrawingElementGetHidden',de);name=api.string(pre+'GetName',obj);pid=api.pid(pre+'ToEntity',obj);xf=api.xf(pre+'GetTransform',obj);world=parent@xf;bb=api.bbox('SUDrawingElementGetBoundingBox',de);visible=bool(parentvis and lay['visible'] and not hidden);site=label=='main' and lay['name'].casefold()=='site';mat=api.material(de) or parentmaterial;definition=''
    if kind=='group':child=api.outref('SUGroupGetEntities',obj)
    else:
     definitionref=api.outref('SUComponentInstanceGetDefinition',obj);definition=api.string('SUComponentDefinitionGetName',definitionref);child=api.outref('SUComponentDefinitionGetEntities',definitionref)
    row={'index':len(rows),'path':pathid+'/'+kind[0]+str(i)+'@'+str(pid),'parent':pathid,'pid':pid,'kind':kind,'name':name,'definition':definition,'layer':lay['name'],'hidden':hidden,'layer_visible':lay['visible'],'source_visible':visible,'analysis_visible':visible and not site,'site_excluded':site,'bbox_mm':transform_bbox(bb,parent),'world_transform_inches':world.tolist(),'material':mat,'depth':len(ancestors),'direct_faces':api.num('SUEntitiesGetNumFaces',child)};rows.append(row)
    if site:continue
    if child.ptr in ancestors:raise Exception('cycle')
    scan(child,world,row['path'],visible,mat,ancestors+[child.ptr])
 root=api.outref('SUModelGetEntities',model);scan(root,np.eye(4),'root',True,None,[root.ptr]);result={'file':str(path),'label':label,'units':'mm normalized from inches','layers':list(layers.values()),'rows':rows,'definitions_traversed':len(cache),'seconds':time.time()-t};(r/(label+'-inventory.json')).write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8');summary={'label':label,'rows':len(rows),'layers':len(layers),'depth':max([a['depth'] for a in rows] or [0]),'visible':sum(a['analysis_visible'] for a in rows),'site_excluded':sum(a['site_excluded'] for a in rows),'direct_face_sum_instances':sum(a['direct_faces'] for a in rows),'seconds':round(time.time()-t,2),'top':[{'name':a['name'],'layer':a['layer'],'bbox':a['bbox_mm'],'faces':a['direct_faces']} for a in rows if a['depth']<2]};print(json.dumps(summary,ensure_ascii=True)[:8500],flush=True);api.release(model)
api.finish()
