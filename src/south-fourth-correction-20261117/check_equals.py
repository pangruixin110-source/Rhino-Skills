import Rhino,json,System
R='.//artifacts/south-fourth-correction-20261117/'
b=Rhino.FileIO.File3dm.Read('.//南方某小学/20261105-多层建模-第4次修改.3dm');f=Rhino.FileIO.File3dm.Read(R+'20261117-多层第四版标高校正-第1次修改.3dm');base=json.load(open(R+'baseline-objects.json'));removed=set(json.load(open(R+'merge-journal.json'))['removed_ids']);bl={str(o.Attributes.ObjectId):o for o in b.Objects};fl={str(o.Attributes.ObjectId):o for o in f.Objects};changes=[];live=[]
for x in base:
 if x['id'] in removed:continue
 a=bl[x['id']];z=fl[x['id']];d=doc.Objects.FindId(System.Guid(x['id']))
 if a.Geometry.DataCRC(0)!=z.Geometry.DataCRC(0):changes.append({'id':x['id'],'type':str(a.Geometry.GetType()),'old':a.Geometry.DataCRC(0),'new':z.Geometry.DataCRC(0),'snapshot':x['crc'],'live':d.Geometry.DataCRC(0)})
 if d.Geometry.DataCRC(0)!=x['crc']:live.append(x['id'])
result={'equal_tests':[(x['id'],Rhino.Geometry.GeometryBase.GeometryEquals(bl[x['id']].Geometry,fl[x['id']].Geometry)) for x in changes], 'file_changes':len(changes),'examples':changes[:10],'live_changes':len(live)}
json.dump(result,open(R+'crc-check.json','w'),indent=2)
