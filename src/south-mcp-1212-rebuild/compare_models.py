from pathlib import Path
import collections
import json
import Rhino
G=Rhino.Geometry
W=Path('.//artifacts')
J=W/'south-mcp-1212-rebuild'
previous=W/'south-cad-20261208/door-head-rebuild'
base=W/'south-sports-20261209/sports-readback.3dm'
parts=('wall_solid','window_plane','door_plane')

def survey(path, selection=None):
    f=Rhino.FileIO.File3dm.Read(str(path))
    counts=collections.Counter()
    wall_crc=collections.Counter()
    wall_volume=0.0
    panels=collections.Counter()
    slabs=[]
    for o in f.Objects:
        a=o.Attributes; g=o.Geometry; role=a.GetUserString('AIRole')
        if role in parts and a.GetUserString('BuildingZone')=='Teaching':
            counts[role]+=1
            if role=='wall_solid':
                wall_crc[g.DataCRC(0)]+=1
                wall_volume+=abs(G.VolumeMassProperties.Compute(g).Volume)
            else:
                xf=g.Xform
                panels[(role,a.GetUserString('AIFloor'),a.GetUserString('Width'),a.GetUserString('Height'),tuple(round(xf[i,j],9) for i in range(4) for j in range(4)))]+=1
        if (selection and str(a.ObjectId) in selection) or a.Name=='2F-运动场承托楼板-150':
            bb=g.GetBoundingBox(True)
            cap=[face for face in g.Faces if abs(face.GetBoundingBox(True).Min.Z-5400)<.001 and abs(face.GetBoundingBox(True).Max.Z-5400)<.001]
            holes=sum(sum(l.LoopType==G.BrepLoopType.Inner for l in face.Loops) for face in cap)
            slabs.append(dict(name=a.Name,holes=holes,bottom=round(bb.Min.Z,6),top=round(bb.Max.Z,6),volume=abs(G.VolumeMassProperties.Compute(g).Volume),crc=g.DataCRC(0)))
    return dict(format=f.ArchiveVersion,counts=counts,wall_volume=wall_volume,slabs=slabs),wall_crc,panels
a,_,_=survey(base,{'8c23fe4e-36cf-4ee0-b518-b1085121bf35'})
b,bwall,bpanel=survey(previous/'coordinated-review-v8.3dm')
c,cwall,cpanel=survey(J/'coordinated-review-v8.3dm')
result=dict(baseline=a,previous=b,mcp=c,wall_crc_changed_entries=sum((bwall-cwall).values()),panel_transform_or_size_changed_entries=sum((bpanel-cpanel).values()),new_panel_entries=sum((cpanel-bpanel).values()))
(J/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False))
