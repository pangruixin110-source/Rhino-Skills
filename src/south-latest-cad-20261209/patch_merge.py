from pathlib import Path
p=Path('merge.py');s=p.read_text()
a=s.index('old=[o for');b=s.index('layerpaths=',a)
s=s[:a]+'''diff=json.load(open(R+'component-diff.json'))
targets=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Teaching' and o.Attributes.GetUserString('AIFloor') in P and f.Layers[o.Attributes.LayerIndex].FullPath==roles.get(o.Attributes.GetUserString('AIRole'))]
removed=[]
def remove(o):
 oid=o.Attributes.ObjectId
 assert f.Objects.Delete(oid)
 removed.append(str(oid))
def pan_key(role,fl,a,b,h):
 return role,fl,tuple(sorted(tuple(round(v,2) for v in p) for p in (a,b))),round(h,2)
old_panels=collections.defaultdict(list)
retained_panels=set()
retained_walls=[]
for o in targets:
 a=o.Attributes
 role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor')
 if role=='wall_solid':
  if int(a.GetUserString('WallComponent')) in diff[fl]['old_remove']:remove(o)
  else:retained_walls.append(str(a.ObjectId))
 else:
  old_panels[pan_key(role,fl,json.loads(a.GetUserString('BlockStart')),json.loads(a.GetUserString('BlockEnd')),float(a.GetUserString('Height')))].append(o)
fail=json.loads((W/'fallback-report.json').read_text())
assert all('ids' in a for a in fail),[a for a in fail if 'ids' not in a]
'''+s[b:]
i=s.index(' if name not in blocks:')
s=s[:i]+''' key=pan_key(role,fl,[start.X,start.Y,start.Z],[end.X,end.Y,end.Z],height)
 prior=old_panels.get(key)
 if prior:
  old=prior.pop()
  a=old.Attributes
  original_a=json.loads(a.GetUserString('BlockStart'))
  original_b=json.loads(a.GetUserString('BlockEnd'))
  oid=str(a.ObjectId)
  retained_panels.add(oid)
  panels.append({'id':oid,'floor':fl,'role':role,'width':width,'height':height,'bottom':z,'top':z+height,'name':a.Name,'span':span,'module':module,'points':[original_a,original_b],'retained':True})
  return
'''+s[i:]
s=s.replace("# The dormitory standard-floor material", "for oo in old_panels.values():\n for o in oo:remove(o)\n# The dormitory standard-floor material")
i=s.index("dp=json.loads"); j=s.index("dormroles=",i)
s=s[:i]+"dp=json.loads((W/'dorm-coordinated-plan.json').read_text())\n"+s[j:]
s=s.replace("in dp['walls']]","in dp]")
s=s.replace("dormids=[]","""dormids=[]
dorm_keep=set()
def dorm_key(g,fl,role):
 bb=g.GetBoundingBox(True)
 return fl,role,tuple(round(v,2) for pt in (bb.Min,bb.Max) for v in (pt.X,pt.Y,pt.Z))
dorm_pool=collections.defaultdict(list)
for o in dormold:
 a=o.Attributes
 if a.GetUserString('AIRole')!='wall_solid':dorm_pool[dorm_key(o.Geometry,a.GetUserString('AIFloor'),a.GetUserString('AIRole'))].append(o)
""")
s=s.replace(" a=templates[(fl,role)].Duplicate()",""" prev=dorm_pool.get(dorm_key(b,fl,role))
 if prev:
  o=prev.pop()
  if abs(volume(o.Geometry)-volume(b))<1:
   oid=str(o.Attributes.ObjectId)
   dorm_keep.add(oid)
   dormids.append(dict(id=oid,floor=fl,role=role,retained=True))
   return
 a=templates[(fl,role)].Duplicate()""")
s=s.replace("for fl,row in dp['walls'].items():","for fl,row in dp.items():").replace("for q in win:","for q in row['windows']:").replace("for q in dp['doors']:","for q in row['doors']:")
s=s.replace(" assert f.Objects.Delete(oid)\n removed.append(str(oid))\npath=W/", " if str(oid) not in dorm_keep:remove(o)\npath=W/")
s=s.replace("walls=walls,panels=panels,dorm=dormids,counts=counts","walls=walls,retained_walls=retained_walls,panels=panels,dorm=dormids,counts=counts")
p.write_text(s)
