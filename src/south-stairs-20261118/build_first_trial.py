import Rhino,json,os
from System.Drawing import Color
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';d=Rhino.RhinoDoc.CreateHeadless(None);layer=Rhino.DocObjects.Layer();layer.Name='楼梯试建-待级数复核';layer.Color=Color.FromArgb(210,210,210);li=d.Layers.Add(layer);ids=[]
x=21647.9;y=41800.;h=4500./23.;z=-4500.
def box(x0,y0,x1,y1,z0,z1,role):
 b=G.BoundingBox(G.Point3d(x0,y0,z0),G.Point3d(x1,y1,z1)).ToBrep();assert b.IsValid and b.IsSolid;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=li;a.SetUserString('AIRole',role);a.SetUserString('Status','Trial_NotFinal');a.SetUserString('AIRun','stairs-20261118-first-trial');ids.append(str(d.Objects.AddBrep(b,a)))
# First trial establishes Rhino8 native solids; step count remains subject to landing/riser review.
for i in range(11):
 yy=y+(10-i)*260;top=z+(i+1)*h;box(x,yy,x+1390,yy+260,top-200,top,'stair_tread_trial')
mid=z+12*h;box(x,40500,x+3000,y,mid-200,mid,'stair_landing_trial')
for i in range(10):
 yy=y+i*260;top=mid+(i+1)*h;box(x+1610,yy,x+3000,yy+260,top-200,top,'stair_tread_trial')
p=R+'首座楼梯-试建非交付.3dm';assert not os.path.exists(p);o=Rhino.FileIO.FileWriteOptions();o.FileVersion=8;assert d.WriteFile(p,o);f=Rhino.FileIO.File3dm.Read(p);assert all(o.Geometry.IsValid and o.Geometry.IsSolid for o in f.Objects);result={'path':p,'valid_closed_solids':len(ids),'status':'trial_pending_riser_review','original_model_modified':False};json.dump(result,open(R+'first-trial.json','w'),ensure_ascii=False,indent=2)
