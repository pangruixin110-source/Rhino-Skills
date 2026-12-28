from pathlib import Path
import json,ezdxf,sys
root=Path(sys.argv[1])
data=json.loads((root/'vectors.json').read_text())
folder=root/'dxf'
folder.mkdir(exist_ok=True)
for name,items in data.items():
 doc=ezdxf.new('R2010');doc.units=4
 for obj in items:
  layer=obj['layer']
  if layer not in doc.layers:doc.layers.add(layer)
  points=obj['xy']
  if len(points)<2:continue
  doc.modelspace().add_lwpolyline(points,format='xy',close=obj['closed'],dxfattribs={'layer':layer})
 path=folder/(name+'.dxf')
 doc.saveas(path)
 assert len(ezdxf.readfile(path).modelspace())==len(items)
