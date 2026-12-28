from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
r=Path(__file__).resolve().parent
d=json.loads((r/'cad-survey.json').read_text())['leaves']
palette={'建-墙-砖':'#232a3d','建-门':'#8c98aa','建-窗':'#773da3','建-楼梯':'#838795','建-三维-栏杆':'#e62e3f','Z-SITE-SPRT(体育活动场地)':'#096c61','面积':'#cd4288','FF-FURN':'#9b5a13','A_FLOR_FTMT_MOVE(可移动式家具)':'#0e7eb9','A_EQPM_TACC(洁具)':'#a73393','A_EQPM_SMAL(空调室内外机)':'#e65f03','建-电梯':'#e64453'}
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',18)
for key,(x0,y0,x1,y1) in {'GF':(795000,-1904000,840000,-1853000),'2F':(796000,-2242000,858000,-2147000),'3F':(794800,-2343350,816500,-2324700)}.items():
 scale=1400/(x1-x0); img=Image.new('RGB',(1440,int((y1-y0)*scale)+40),'white'); w=ImageDraw.Draw(img)
 def p(x,y):return (20+(x-x0)*scale,20+(y1-y)*scale)
 for o in d:
  (a,b,_),(c,e,_)=o['bbox']
  if a>x1 or b>y1 or c<x0 or e<y0:continue
  l=o['layer']
  if o.get('text'):w.text(p(a,b),o['text'],font=font,fill='#091530');continue
  if l in palette and len(o.get('points',[]))>1:w.line([p(x,y)for x,y,z in o['points']], fill=palette[l],width=2 if l in {'建-三维-栏杆','建-墙-砖'} else 1)
 img.save(r/f'CAD-{key}.png')
