import Rhino,System,json
from System import Guid
from pathlib import Path
out=Path('.//artifacts/south-railing-rev1-20261106');old=json.loads((out.parent/'south-railing-20261106/build-state.json').read_text());f=Rhino.FileIO.File3dm.Read(str(Path.home()/'Desktop/rhino建模文件/南方某小学/20261106-栏杆建模-第1次修改.3dm'));saved={str(o.Id):o for o in f.Objects};rows=[]
for id,v in old['source_crc'].items():
 o=doc.Objects.FindId(Guid(id));n=int(o.Geometry.DataCRC(0));b=int(saved[id].Geometry.DataCRC(0))
 if n!=v or n!=b:rows.append({'id':id,'historical':v,'current':n,'baseline_file':b,'type':o.Geometry.GetType().Name})
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.NormalObjects=True;settings.HiddenObjects=True;settings.LockedObjects=True;objs=list(doc.Objects.GetObjectList(settings));made=[o for o in objs if o.Attributes.GetUserString('run_id')=='south-railing-rev1-20261106'];counts={}
for o in made:
 k=o.Attributes.GetUserString('role');counts[k]=counts.get(k,0)+1
result={'differences':rows,'counts':counts,'all_match_current_baseline_file':all(x['current']==x['baseline_file'] for x in rows)};(out/'source-check.json').write_text(json.dumps(result,indent=2))
