from pathlib import Path
import Rhino
w=Path('.//artifacts/south-cad-20261208')
assert not doc.Path and doc.Objects.Count==0
assert doc.Import(str(w/'1212121.dwg'))
o=Rhino.FileIO.FileWriteOptions();o.FileVersion=9;o.UpdateDocumentPath=False
assert doc.WriteFile(str(w/'cad-native.3dm'),o)
result=doc.Objects.Count
