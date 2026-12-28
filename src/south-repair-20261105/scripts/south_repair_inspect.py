import Rhino,System,json,re
from collections import Counter,defaultdict
G=Rhino.Geometry;old='.//artifacts/south-multifloor-20261105/';root='.//artifacts/south-repair-20261105/';fr=json.load(open(old+'frames-texts.json'))['frames'];mapping={'B1':8,'GF':6,'1F':11,'2F':5,'3F':4,'4F':10,'5F':9,'6F':12};counts=defaultdict(Counter);curves=defaultdict(list);texts=[];baseline=[]
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
for o in doc.Objects.GetObjectList(settings):
 g=o.Geometry;baseline.append({'id':str(o.Id),'crc':g.DataCRC(0),'layer':o.Attributes.LayerIndex,'hidden':o.IsHidden,'role':o.Attributes.GetUserString('AIRole')})
 if o.Attributes.GetUserString('AIRun'):continue
 name=dec(doc.Layers[o.Attributes.LayerIndex].Name);bb=g.GetBoundingBox(True);cp=bb.Center
 if isinstance(g,(G.TextEntity,G.TextDot)):
  text=dec(g.PlainText if isinstance(g,G.TextEntity) else g.Text)
  if any(w in text for w in ['宿舍','公寓','值班','RF','5F','2F']):texts.append({'text':text,'p':[cp.X,cp.Y]})
 targets=[]
 for f,j in mapping.items():
  a,b=fr[j]['bbox']
  if a[0]<=cp.X<=b[0] and a[1]<=cp.Y<=b[1]:targets.append((f,a))
 for f,a in targets:
  counts[f][name+':'+g.GetType().Name]+=1
  # Include all architecture lines, avoiding furniture, annotations and cars.
  relevant=name in ['建-墙-砖','A_WALL_BRIK(砌块墙)','PUB_WALL','建-墙-填充','建-门','建-窗','0-楼板线','建-三维-栏杆','建-柱-砼','A_FLOR(边缘)','0','_0','REF','建筑','场地-道路','Z-SITE-SPRT(体育活动场地)']
  if not relevant:continue
  cs=[g] if isinstance(g,G.Curve) else (list(g.Get3dCurves(True))+list(g.Get3dCurves(False)) if isinstance(g,G.Hatch) else [])
  for c in cs:
   ok,ps=c.TryGetPolyline()
   if not ok:
    pc=c.ToPolyline(.1,.01,0,0)
    if pc is None:continue
    ok,ps=pc.TryGetPolyline()
   if not ok:continue
   curves[f].append({'id':str(o.Id),'layer':name,'type':g.GetType().Name,'closed':c.IsClosed,'points':[[p.X-a[0],p.Y-a[1]] for p in ps]})
json.dump(baseline,open(root+'baseline.json','w'));json.dump({f:dict(c) for f,c in counts.items()},open(root+'source-counts.json','w'),ensure_ascii=False,indent=2)
for f,c in curves.items():json.dump(c,open(root+f+'-all-source.json','w'),ensure_ascii=False)
json.dump(texts,open(root+'dorm-texts.json','w'),ensure_ascii=False,indent=2)
result={'doc':doc.RuntimeSerialNumber,'path':doc.Path,'baseline':len(baseline),'counts':{f:{k:v for k,v in c.items() if 'WALL' in k or '墙' in k or '建筑' in k or '楼板' in k} for f,c in counts.items()},'texts':texts}
