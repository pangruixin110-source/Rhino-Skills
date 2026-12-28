import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from build_offline import root, wood_boxes, post_boxes, stringer_boxes, posts, ribs, axis, radial

faces = []
steel_color = (48,55,61)
wood_color = (166,99,53)

def add(points, color):
    points=np.array(points,dtype=float)
    normal=np.cross(points[1]-points[0],points[2]-points[0])
    normal /= np.linalg.norm(normal)
    faces.append((points,normal,np.array(color)))

def sections(loops,color):
    for a,b in zip(loops,loops[1:]):
        for j in range(len(a)):
            k=(j+1)%len(a)
            add([a[j],a[k],b[k],b[j]],color)
    add(loops[0][::-1],color)
    add(loops[-1],color)

def cuboid(bounds,color,offset=0):
    x0,x1,y0,y1,z0,z1=bounds
    count=max(1,math.ceil((x1-x0)/55))
    sections([[(x+offset,y0,z0),(x+offset,y1,z0),(x+offset,y1,z1),(x+offset,y0,z1)]
              for x in np.linspace(x0,x1,count+1)],color)

for b in wood_boxes:
    cuboid(b,wood_color)
for x in posts:
    for b in post_boxes:
        cuboid(b,steel_color,x)
for b in stringer_boxes:
    cuboid(b,steel_color)
for x in ribs:
    loops=[]
    for a in np.linspace(0,axis.AngleRadians,33):
        center=axis.PointAt(float(a))
        inner,outer=radial(center,-13),radial(center,13)
        loops.append([(x-13,inner.Y,inner.Z),(x-13,outer.Y,outer.Z),
                      (x+13,outer.Y,outer.Z),(x+13,inner.Y,inner.Z)])
    sections(loops,steel_color)
sections([[(x,216+29*math.cos(a),825+29*math.sin(a))
          for a in np.linspace(0,2*math.pi,32,endpoint=False)]
          for x in np.linspace(0,4800,97)],steel_color)

def unit(v):
    return v/np.linalg.norm(v)

def preview(name,camera,perspective):
    target=np.array([2400,-70,415])
    camera=np.array(camera)
    forward=unit(target-camera)
    right=unit(np.cross(forward,[0,0,1])) if perspective else np.array([1,0,0])
    up=np.cross(right,forward)
    light=unit(np.array([-0.35,-0.55,1.0]))
    polygons=[]
    for points,normal,color in faces:
        delta=points-camera
        z=delta@forward
        xy=np.column_stack((delta@right,-delta@up))
        if perspective:
            xy/=z[:,None]
        intensity=0.67+0.29*abs(normal@light)
        if normal[2]>0.7:
            intensity+=0.09
        polygons.append((z.mean(),xy,tuple(np.minimum(color*intensity+9,255).astype(int))))
    bounds=np.concatenate([q for _,q,_ in polygons])
    low,high=bounds.min(0),bounds.max(0)
    width=1600
    scale=(width-164)/(high[0]-low[0])
    height=max(395,math.ceil((high[1]-low[1])*scale)+165)
    shift=np.array([width/2,(height+48)/2])-(low+high)*scale/2
    aa=2
    img=Image.new('RGB',(width*aa,height*aa),(246,245,242))
    draw=ImageDraw.Draw(img)
    for _,xy,color in sorted(polygons,key=lambda p:-p[0]):
        coords=[tuple(point) for point in np.rint((xy*scale+shift)*aa)]
        draw.polygon(coords,fill=color)
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',24*aa)
    draw.text((82*aa,35*aa),name+'  /  Model preview',fill=(58,61,64),font=font)
    img.resize((width,height),Image.Resampling.LANCZOS).save(root/(name.lower()+'.png'))

preview('Perspective',[-1250,-5750,2850],True)
preview('Top',[2400,-70,6000],False)
