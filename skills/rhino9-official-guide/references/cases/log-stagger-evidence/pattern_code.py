#! python 3
import Rhino.Geometry as rg
import math,json
R=max(float(MaxRadius),float(MinRadius));small=min(float(MaxRadius),float(MinRadius));D=2*R;d=2*small;k=max(.01,float(Strength));dense=max(0,int(DenseRows))
pitch_x=2*float(XOffset);pitch_y=float(SameColumnOddRowPitch)/2;offset=float(XOffset)
if 2*R>min(pitch_x,2*pitch_y,math.hypot(offset,pitch_y))+0.001:raise ValueError('Radius too large for the given non-overlapping spacing')
samples=[max(0.0,min(1.0,float(v))) for v in Graph]
if len(samples)<2:samples=[0.,1.]
samples[0]=0.;samples[-1]=1.
for i in range(1,len(samples)):samples[i]=max(samples[i],samples[i-1])
def mapped(t):
 v=max(0.,min(1.,t))*(len(samples)-1);i=min(len(samples)-2,int(v));return samples[i]+(samples[i+1]-samples[i])*(v-i)
def weight(t):
 t=mapped(t)
 return 1-math.log(1+k*t)/math.log(1+k)
data=[]
for cv in Boundaries:
 ok,poly=cv.TryGetPolyline();pts=list(poly)[:-1];x0=min(v.X for v in pts);x1=max(v.X for v in pts)
 yl=max(v.Y for v in pts if abs(v.X-x0)<.01);yr=max(v.Y for v in pts if abs(v.X-x1)<.01)
 data.append((cv,x0,x1,yl,yr,min(v.Y for v in pts),pts[0].Z))
short=min(min(q[3],q[4])-q[5] for q in data);stop=min(q[5] for q in data)+(1-float(StopRatio))*short
curves=[];stats=[]
for panel,(boundary,x0,x1,yl,yr,yb,z) in enumerate(data):
 m=(yr-yl)/(x1-x0);norm=math.sqrt(1+m*m);base=stop+d/2;count=0;cut=0
 rows=int(math.ceil((max(yl,yr)+D/2-base)/pitch_y))+1
 cols=int(math.floor((x1-x0-D)/pitch_x))+1
 for row in range(rows+1):
  y=base+row*pitch_y
  odd=((row+1)%2)==1
  shift=offset if odd else 0.0
  rowcols=int(math.floor((x1-x0-D-shift)/pitch_x))+1
  for col in range(max(0,rowcols)):
   x=x0+D/2+shift+col*pitch_x;top=yl+m*(x-x0)
   t=(top-dense*D-y)/max(1.,top-dense*D-base);r=(d+(D-d)*weight(t))/2
   dist=(top-y)/norm
   if dist<=-r+1e-7:continue
   circle=rg.Circle(rg.Plane(rg.Point3d(x,y,z),rg.Vector3d.ZAxis),r).ToNurbsCurve()
   partial=dist<r-1e-7
   if partial:
    # Exact circular arc + chord for this straight upper frame. Avoid thousands of planar Booleans.
    normal=rg.Vector3d(-m/norm,1/norm,0);tangent=rg.Vector3d(1/norm,m/norm,0)
    c=rg.Point3d(x,y,z);foot=c+normal*dist;half=math.sqrt(max(0.,r*r-dist*dist))
    p1=foot+tangent*half;p2=foot-tangent*half;mid=c-normal*r
    arc=rg.Arc(p1,mid,p2).ToNurbsCurve();pc=rg.PolyCurve();pc.Append(arc);pc.Append(rg.LineCurve(p2,p1));result=[pc]
   else:result=[circle]
   for crv in result or []:
    crv.SetUserString('stagger_meta',json.dumps([x,y,r,row,col,panel,partial]))
    curves.append(crv);count+=1;cut+=int(partial)
 stats.append({'panel':panel,'curves':count,'top_trimmed':cut,'pitch_x':pitch_x,'pitch_y':pitch_y,'same_column_odd_row_pitch':2*pitch_y,'bottom_edge_y':stop})
a=curves
print(json.dumps({'mode':'log-stagger','row_numbering':'bottom=1; odd rows shift right','min_radius':small,'max_radius':R,'odd_row_shift':offset,'strength':k,'count':len(a),'panels':stats,'diameters_at_depth_0_25_50_75_100':[d+(D-d)*weight(t) for t in [0,.25,.5,.75,1]]}))
