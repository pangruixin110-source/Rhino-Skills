from pathlib import Path
import Rhino
W=Path('.//artifacts/south-perimeter-20261203')
f=Rhino.FileIO.File3dm.Read(str(W/'perimeter-candidate.3dm'))
assert f.Write(str(W/'review-v9.3dm'),9)
result=str(W/'review-v9.3dm')
