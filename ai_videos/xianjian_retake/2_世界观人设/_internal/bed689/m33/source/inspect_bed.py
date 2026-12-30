from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
version,k,scale,samples,*keys=sys.argv[sys.argv.index('--')+1:]
f=w/version
bpy.ops.wm.open_mainfile(filepath=str(f/(k+'_689.blend')))
s=bpy.context.scene
cam=json.loads((f/(k+'_views.json')).read_bytes())
render(s,cam,f/'inspection'/k,keys,int(scale),int(samples))

