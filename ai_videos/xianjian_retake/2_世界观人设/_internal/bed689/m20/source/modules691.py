from pathlib import Path
import sys
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r))
import assemble as a
a.folder.mkdir(exist_ok=True)
a.consolidate=lambda *x: None
a.build()
print('paired modules',a.folder)
