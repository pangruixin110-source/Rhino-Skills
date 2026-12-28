"""Execute inside RhinoMCP run_python with an injected document and job values.

Set DWG_PATH, OUTPUT_PATH, MODEL_UNIT and TARGET_SERIAL in the script namespace.
"""
import json
from pathlib import Path

import Rhino

source = Path(DWG_PATH)
target = Path(OUTPUT_PATH)
doc = __rhino_doc__
assert source.is_file() and source.suffix.lower() == '.dwg', str(source)
assert target.suffix.lower() == '.3dm' and not target.exists(), str(target)
assert doc.RuntimeSerialNumber == TARGET_SERIAL, 'Wrong Rhino document'
assert doc.Objects.Count == 0, 'DWG import requires a blank staging document'
units = getattr(Rhino.UnitSystem, MODEL_UNIT)
options = Rhino.FileIO.FileDwgReadOptions()
options.ModelUnits = units
options.LayoutUnits = getattr(Rhino.UnitSystem, globals().get('LAYOUT_UNIT', MODEL_UNIT))
options.ImportUnreferencedLayers = True
options.ImportUnreferencedBlocks = True
options.ImportUnreferencedLinetypes = True
options.NestLayers = False
if not Rhino.FileIO.FileDwg.Read(str(source), doc, options):
    raise RuntimeError(f'DWG reader failed for {source.name}')
assert doc.Objects.Count > 0 and doc.ModelUnitSystem == units
writer = Rhino.FileIO.FileWriteOptions()
writer.FileVersion = globals().get('ARCHIVE_VERSION', 9)
writer.UpdateDocumentPath = False
assert doc.WriteFile(str(target), writer), f'Writing {target.name} failed'
with Rhino.FileIO.File3dm.Read(str(target)) as saved:
    assert saved.ArchiveVersion == writer.FileVersion * 10
    assert saved.Objects.Count > 0 and saved.Settings.ModelUnitSystem == units
    result = {
        'archive_version': saved.ArchiveVersion,
        'objects': saved.Objects.Count,
        'layers': sum(1 for _ in saved.Layers),
        'units': str(saved.Settings.ModelUnitSystem),
        'serial': doc.RuntimeSerialNumber,
    }
print(json.dumps(result))
