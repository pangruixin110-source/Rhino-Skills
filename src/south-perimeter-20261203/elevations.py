from plot import *
import numpy as np
from collections import Counter
R=groups['B']
for k,b in {'N':(2006500,-1964500,2145000,-1957500),'W':(1985000,-2064000,1991000,-1978000),'E':(2204000,-2072000,2220500,-1965500),'S':(2004000,-2109500,2140200,-2093800)}.items():
 x0,y0,x1,y1=b
 use=[(l,xy) for l,xy in R if all(x0<=x<=x1 and y0<=y<=y1 for x,y in xy)]
 fig,ax=plt.subplots(figsize=(17,5))
 sign={'W':-1,'E':1}.get(k,0)
 cv=lambda p: (p[1],sign*p[0]) if sign else p
 ax.add_collection(LineCollection([[cv(p) for p in xy] for l,xy in use],colors=['#d33' if l==27 else '#172334' for l,xy in use],linewidths=.47))
 ax.autoscale();ax.grid(alpha=.3);ax.ticklabel_format(style='plain',useOffset=False);fig.savefig(k+'.png',dpi=120)
 print(k,len(use), Counter(l for l,xy in use))
 outer=[xy for l,xy in use if l!=27 and len(xy)==2]
 arr=Counter(round(cv(p)[1],1) for xy in outer for p in xy)
 print(arr.most_common(28))
