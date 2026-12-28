"""Run through Rhino 9 MCP with SOURCE and OUTPUT set by the caller."""
import Rhino
from Rhino.Geometry import BoundingBox, Brep, Extrusion, Mesh, MeshingParameters, Point3d, Transform
from array import array
from collections import Counter
import json
import struct

model = Rhino.FileIO.File3dm.Read(SOURCE)
assert model and model.Settings.ModelUnitSystem == Rhino.UnitSystem.Millimeters
layers = {layer.Index: layer for layer in model.Layers}
layer_by_id = {layer.Id: layer for layer in model.Layers}
definitions = {definition.Id: definition.GetObjectIds() for definition in model.InstanceDefinitions}
origin_x, origin_y = 80000, 65000

palette = {
    0:'#d5d7ce', 1:'#d5d7ce', 3:'#e6dfcc', 4:'#668e92', 5:'#a87853',
    6:'#e9e5d7', 7:'#dbd7c8', 8:'#47645e', 9:'#b76750', 10:'#719d69',
    11:'#f9efcc', 12:'#d7cbb6', 16:'#edddc7', 17:'#b88962', 23:'#ece3d4',
    25:'#d6ccb9', 33:'#b7a98d', 36:'#b7a98d', 39:'#bac9ac', 40:'#d9dfd1',
    41:'#cedbd5', 42:'#c88852', 43:'#f2f0df', 44:'#83a38e', 45:'#a7b2ad',
    46:'#f6eedb', 50:'#c4a989', 54:'#62848a', 55:'#a87853', 57:'#719f91',
    58:'#719f91', 59:'#ba9476', 60:'#91a878', 61:'#779d8e', 62:'#81a86d',
    63:'#cfbb87', 64:'#779d8e', 66:'#668e92', 76:'#f7eedb', 77:'#f7eedb',
    79:'#c6bb9e', 80:'#ded3b9', 81:'#7c8f79', 82:'#7c8f79'
}
floor_layers = {6,9,10,23,39,57,58,59,60,61,62,63,64}
wall_layers = {3,5,7,16,17,22,26,53,55,79}
surface_offsets = {9:18, 10:23, 11:43, 57:18, 58:18, 59:32, 60:32, 61:32, 62:32, 63:32, 64:32, 76:43, 77:43}
skip = {37, 83} | set(range(67,76))
params = MeshingParameters.FastRenderMesh
params.MaximumAngle = 0.35
params.MaximumEdgeLength = 0
params.MinimumEdgeLength = 8
params.Tolerance = 9
params.SimplePlanes = True
params.RefineGrid = True

def is_visible(layer):
    while layer:
        if not layer.IsVisible:
            return False
        layer = layer_by_id.get(layer.ParentLayerId)
    return True

def extract(geometry):
    if isinstance(geometry, Mesh):
        meshes = [geometry.DuplicateMesh()]
    else:
        if isinstance(geometry, Extrusion):
            geometry = geometry.ToBrep()
        if not isinstance(geometry, Brep):
            return None
        meshes = Mesh.CreateFromBrep(geometry, params) or []
    vertices, indices = [], []
    for mesh in meshes:
        base = len(vertices)
        vertices.extend((v.X, v.Y, v.Z) for v in mesh.Vertices)
        for face in mesh.Faces:
            indices.extend((base+face.A,base+face.B,base+face.C))
            if face.IsQuad:
                indices.extend((base+face.A,base+face.C,base+face.D))
    return (vertices, indices) if indices else None

cache = {}
missing = Counter()
counts = Counter()
groups = {}

def world(x, y, z):
    return ((x-origin_x)*.001, z*.001, (origin_y-y)*.001)

def emit(obj, xf, layer_id, nested=False):
    g = obj.Geometry
    if isinstance(g, Rhino.Geometry.InstanceReferenceGeometry):
        for object_id in definitions.get(g.ParentIdefId, []):
            child = model.Objects.FindId(object_id)
            if child:
                emit(child, xf * g.Xform, layer_id, True)
        return
    if nested:
        if obj.Id not in cache:
            cache[obj.Id] = extract(g)
        result = cache[obj.Id]
    else:
        result = extract(g)
    if not result:
        if isinstance(g, (Brep, Extrusion, Mesh)):
            missing[layer_id] += 1
        return
    raw, faces = result
    if nested:
        points = [xf * Point3d(x,y,z) for x,y,z in raw]
        raw = [(p.X,p.Y,p.Z) for p in points]
    min_z = min(v[2] for v in raw)
    max_z = max(v[2] for v in raw)
    min_x = min(v[0] for v in raw)
    max_x = max(v[0] for v in raw)
    if max_z < -4550 and layer_id != 39:
        return
    upper = layer_id not in {16,17,18,19,20,21,22,23,48,50,51,52,66} and min_z >= 8400-1 and min_x < 81000 and max_x < 114550
    key = (palette.get(layer_id,'#766d5b' if '扶手' in layers[layer_id].FullPath else '#dbd3bf'),
           upper, layer_id in wall_layers, layer_id in floor_layers, layer_id in surface_offsets, layer_id == 39)
    vertices, indices = groups.setdefault(key,(array('f'),array('I')))
    base = len(vertices)//3
    offset_z = surface_offsets.get(layer_id, 0)
    for x,y,z in raw:
        vertices.extend(world(x,y,z + offset_z))
    indices.extend(base+index for index in faces)
    counts[layer_id] += 1

for obj in model.Objects:
    attrs = obj.Attributes
    layer_id = attrs.LayerIndex
    if attrs.IsInstanceDefinitionObject or attrs.Mode == Rhino.DocObjects.ObjectMode.Hidden:
        continue
    if layer_id not in skip and is_visible(layers[layer_id]):
        emit(obj, Transform.Identity, layer_id)

metadata = dict(
    teaching=world(49000,66000,6500), pin=world(45400,61800,22000),
    walk=world(93000,43200,-2880), look=world(109000,57000,-2700),
    focusSpan=85, bounds=[world(12300,109500,-4500),world(148000,18500,24000)],
    groups=[dict(color=color, upper=upper, wall=wall, floor=floor, flat=flat, terrain=terrain,
                 vertices=len(vertices)//3, indices=len(indices))
            for (color,upper,wall,floor,flat,terrain),(vertices,indices) in groups.items()]
)
header = json.dumps(metadata,separators=(',',':')).encode()
with open(OUTPUT,'wb') as out:
    out.write(struct.pack('<I',len(header)))
    out.write(header)
    out.write(bytes((-len(header)) % 4))
    for vertices,indices in groups.values():
        vertices.tofile(out)
        indices.tofile(out)
print('geometry',sum(counts.values()),'groups',len(groups),'triangles',
      sum(len(indices)//3 for _,indices in groups.values()),'unmeshed',dict(missing))
