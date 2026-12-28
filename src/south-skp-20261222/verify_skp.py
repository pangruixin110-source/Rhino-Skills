import ctypes as c
import sys
import json
from pathlib import Path
from collections import Counter
from functools import lru_cache

sdk = c.CDLL('/Applications/Rhino 9.app/Contents/Frameworks/SketchUpAPI.framework/SketchUpAPI')
class Ref(c.Structure):
    _fields_ = [('ptr', c.c_void_p)]

def call(name, *args):
    result = getattr(sdk, 'SU'+name)(*args)
    if result:
        raise RuntimeError((name, result))

def ref(name, *args):
    result = Ref()
    call(name, *args, c.byref(result))
    return result

def entities(e, kind):
    n = c.c_size_t()
    call('EntitiesGetNum'+kind,e,c.byref(n))
    if n.value:
        items = (Ref*n.value)()
        call('EntitiesGet'+kind,e,n,items,c.byref(n))
        yield from items[:n.value]

@lru_cache(None)
def layer_name(ptr):
    return name("LayerGetName", Ref(ptr))

def name(method, item):
    s = ref('StringCreate')
    call(method,item,c.byref(s))
    n = c.c_size_t()
    call('StringGetUTF8Length',s,c.byref(n))
    buf = c.create_string_buffer(n.value+1)
    call('StringGetUTF8',s,c.c_size_t(len(buf)),buf,c.byref(n))
    call('StringRelease',c.byref(s))
    return buf.value.decode()

def layer(entity, kind):
    cast = getattr(sdk,'SU'+kind+'ToDrawingElement')
    cast.restype = Ref
    return layer_name(ref('DrawingElementGetLayer',cast(entity)).ptr)

sdk.SUInitialize()
model = Ref()
call('ModelCreateFromFile',c.byref(model),sys.argv[1].encode())
version = [c.c_int() for i in range(3)]
call('ModelGetVersion',model,*(c.byref(i) for i in version))
print('Version', [i.value for i in version])
@lru_cache(None)
def inspect(ptr):
    e = Ref(ptr)
    count = Counter()
    for face in entities(e,'Faces'):
        count['face',layer(face,'Face')] += 1
    for group in entities(e,'Groups'):
        count['group',layer(group,'Group')] += 1
        children = inspect(ref('GroupGetEntities',group).ptr)
        tags = {tag for (kind, tag) in children if kind == 'face'}
        if len(tags) != 1:
            count['mixed-or-empty-group', ' | '.join(sorted(tags))] += 1
        if len(tags) == 1:
            count['single-tag-group', next(iter(tags))] += 1
        count.update(children)
    for inst in entities(e,'Instances'):
        count['instance',layer(inst,'ComponentInstance')] += 1
        definition = ref('ComponentInstanceGetDefinition',inst)
        count.update(inspect(ref('ComponentDefinitionGetEntities',definition).ptr))
    return count

root = ref('ModelGetEntities',model)
if len(sys.argv) == 3:
    expected = json.loads(Path(sys.argv[2]).read_text())
    found = Counter()
    empty = []
    bbox_errors = []
    area_errors = []
    sdk.SUComponentInstanceToDrawingElement.restype = Ref
    for inst in entities(root,'Instances'):
        definition = ref('ComponentInstanceGetDefinition',inst)
        key = name('ComponentDefinitionGetName',definition)
        if key not in expected:
            continue
        found[key] += 1
        children = inspect(ref('ComponentDefinitionGetEntities',definition).ptr)
        if not any(kind == 'face' for kind, tag in children):
            empty.append(key)
        def surface_area(scope):
            result = 0.0
            for face in entities(scope,'Faces'):
                area = c.c_double()
                call('FaceGetArea',face,c.byref(area))
                result += area.value
            for group in entities(scope,'Groups'):
                result += surface_area(ref('GroupGetEntities',group))
            return result
        target_area = expected[key][2]
        if target_area:
            actual_area = surface_area(ref('ComponentDefinitionGetEntities',definition)) * 25.4**2
            relative_error = abs(actual_area/target_area-1)
            if relative_error > 0.01:
                area_errors.append((key,round(relative_error*100,2)))
        bounds = (c.c_double * 6)()
        call('DrawingElementGetBoundingBox',sdk.SUComponentInstanceToDrawingElement(inst),c.byref(bounds))
        error = max(abs(a*25.4-b) for a,b in zip(bounds,expected[key][3]))
        if error > 1.0:
            bbox_errors.append((key,round(error,2)))
    print('Expected', Counter(value[0] for value in expected.values()))
    print('Found', Counter(expected[key][0] for key in found.elements()))
    print('Missing', sorted(set(expected)-set(found)))
    print('Duplicate', [key for key,n in found.items() if n != 1])
    print('Empty', empty)
    print('Area deviations > 1 percent', len(area_errors), sorted(area_errors, key=lambda a: -a[1])[:30])
    print('BBox errors > 1 mm', len(bbox_errors), bbox_errors[:20])
for (kind,tag),n in sorted(inspect(root.ptr).items()):
    print(kind,tag,n,sep='\t')
call('ModelRelease',c.byref(model))
sdk.SUTerminate()
