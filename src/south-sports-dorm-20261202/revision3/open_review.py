import Rhino
from pathlib import Path
r=Path('.//artifacts/south-sports-dorm-20261202/revision3')
f=Rhino.FileIO.File3dm.Read(str(r/'final-candidate-v3.3dm'))
dest=r/'review-v9.3dm';assert not dest.exists() and f.Write(str(dest),9)
result=str(dest)
