"""Render the presentation mesh with Mitsuba 3.10 and NumPy."""
import struct, json
from pathlib import Path
import numpy as np
import mitsuba as mi

mi.set_variant('scalar_rgb')
T = mi.ScalarTransform4f
folder = Path(__file__).parent
data = (folder/'campus.bin').read_bytes()
length = struct.unpack_from('<I', data)[0]
header = json.loads(data[4:4+length])
offset = (length+7) & ~3
def material(color):
    values = (np.array(list(bytes.fromhex(color[1:]))) / 255) ** 2.2
    return {'type':'twosided','material':{'type':'diffuse','reflectance':{'type':'rgb','value':values.tolist()}}}

scene = {'type':'scene',
    'integrator':{'type':'path','max_depth':3},
    'sensor':{'type':'orthographic',
              'to_world':T.look_at(origin=[126,129,165],target=[0,6,1],up=[0,1,0]) @ T.scale([93,93,93]),
              'film':{'type':'hdrfilm','width':1800,'height':1260,'filter':{'type':'gaussian'}}},
    'sky':{'type':'constant','radiance':{'type':'rgb','value':[.49,.53,.56]}},
    'sun':{'type':'directional','direction':[.55,-1,-.45],'irradiance':{'type':'rgb','value':[2.32,2.18,1.96]}},
    'base':{'type':'rectangle','to_world':T.translate([0,-6.2,0]) @ T.rotate([1,0,0],-90) @ T.scale(500),'bsdf':material('#d6ddd3')}}
for i,g in enumerate(header['groups']):
    nv,ni=g['vertices'],g['indices']
    pos=np.frombuffer(data,'<f4',nv*3,offset)
    offset+=pos.nbytes
    idx=np.frombuffer(data,'<u4',ni,offset)
    offset+=idx.nbytes
    assert idx.max()<nv and np.isfinite(pos).all()
    import drjit.scalar as dr
    mesh=mi.Mesh('part'+str(i),dr.TensorXu(idx.copy().reshape(-1,3)),
                 dr.TensorXf(pos.copy().reshape(-1,3)),dr.TensorXf(),dr.TensorXf(),face_normals=True)
    mesh.set_bsdf(mi.load_dict(material(g['color'])))
    scene['object'+str(i)]=mesh
assert offset==len(data)
image=mi.render(mi.load_dict(scene),spp=192)
mi.util.write_bitmap(str(folder/'campus.jpg'),image)
