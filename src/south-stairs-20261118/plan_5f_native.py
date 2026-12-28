import json
from pathlib import Path
r=Path(__file__).resolve().parent
# Surveyed against paired 4F/5F/6F CAD frames. x/y values are local frame coordinates.
cores=[
 {'key':'S01','cluster':0,'type':'U_horizontal_east','x0':74950.709175,'x1':77810.709175,'outer':79310.709175,'y0':46916.772927,'y1':48306.772927,'y2':48526.772927,'y3':49916.772927,'n1':12,'n2':12,'step':260,'start4_shift_x':-303.0,'up6':False},
 {'key':'N01','cluster':1,'type':'U_vertical_north','x0':76347.834868,'x1':78337.834868,'x2':78557.834868,'x3':80547.834868,'y0':95436.772927,'y1':98516.772927,'outer':100576.772927,'n1':12,'n2':12,'step':280,'up6':True},
 {'key':'NW01','cluster':2,'type':'U_horizontal_west','x0':23597.834867,'x1':26677.834867,'outer':21497.834867,'y0':72616.772927,'y1':74506.772927,'y2':74726.772927,'y3':76616.772927,'n1':12,'n2':12,'step':280,'up6':True},
 {'key':'W01','cluster':3,'type':'U_vertical_south','x0':21647.877863,'x1':23037.877863,'x2':23257.877863,'x3':24647.877863,'y0':41800.022621,'y1':44660.022621,'y2':42060.022621,'outer':40499.999999,'n1':12,'n2':11,'step':260,'up6':True},
 {'key':'NE01','cluster':4,'type':'U_vertical_north','x0':97847.834868,'x1':99087.834868,'x2':99307.834868,'x3':100547.834868,'y0':98616.772920,'y1':101216.772920,'outer':102516.772920,'n1':11,'n2':11,'step':260,'up6':True},
 {'key':'N02','cluster':1,'type':'square_four_flights','x0':80747.834868,'x1':81987.834868,'x2':82077.834868,'x3':83117.834868,'x4':83207.834868,'x5':84447.834868,'y0':98616.772920,'y1':99856.772920,'y2':99916.772920,'y3':101216.772920,'y4':101276.772920,'y5':102516.772920,'counts':[5,6,5,6],'step':260,'up6':True}
]
p={'blue_frame_size':[168200,118800],'frame_mapping_top_to_bottom':['B1','GF','1F','2F','3F','4F','5F','6F','RF'],'floor_z':{'4F':12200,'5F':15800,'6F':19400},'cores':cores,'local_only_5f_stairs':[],'source':'STAIR.dwg UID166','scope':'5F all 5 CAD groups (6 cores), adjoining flights 4F->5F and 5F->6F; no single-level-only stair in this frame'}
(r/'5f-native-plan.json').write_text(json.dumps(p,ensure_ascii=False,indent=2))
