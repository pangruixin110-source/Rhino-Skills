from pathlib import Path
exec(Path(__file__).with_name('check_fit.py').read_text().split('records=[]')[0]+'records=[]')
fit=json.load(open(r/'fit-check.json'));out=[]
for x in data['instances']:
 if x['source_index'] not in [6,1676,1696,1705]:continue
 g=data['geometries'][x['geometry_index']];o=g['offset'];v=np.frombuffer(raw,dtype='<f8',count=g['vertices']*3,offset=o).reshape(-1,3)+x['origin_mm'];f=np.frombuffer(raw,dtype='<i4',count=g['triangles']*3,offset=o+g['vertices']*24).reshape(-1,3);edges=np.unique(np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0);points=list(v)
 for a,b in edges:
  n=max(2,int(np.linalg.norm(v[b]-v[a])/200)+1);points.extend(np.linspace(v[a],v[b],n))
 candidates=[(closest(p),p) for p in points];(dist,k,q,fi),p=min(candidates,key=lambda x:x[0][0]);out.append({'source_index':x['source_index'],'minimum_sample_mm':dist,'point':p.tolist(),'closest':q.tolist(),'target_id':meta[k]['id'],'role':meta[k]['role'],'samples':len(points)})
json.dump(out,open(r/'outlier-refined.json','w'),indent=2);print(out)
