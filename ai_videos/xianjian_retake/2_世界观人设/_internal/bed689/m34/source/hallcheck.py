from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
version,k,scale,samples,*targets=sys.argv[sys.argv.index('--')+1:]
f=w/version
bpy.ops.wm.open_mainfile(filepath=str(f/(k+'_689.blend')))
s=bpy.context.scene;data=json.loads((f/(k+'_layout.json')).read_bytes())
cam={}
for room,views in data.items():
 for name,params in views['views'].items():cam[room+'_'+name]=params
if targets==['all']:targets=[key for key in cam if not key.startswith(('bed_','store_'))]
if 'latch'in targets:cam['latch']=dict(camera='bed_latch')
render(s,cam,f/'inspection'/(k+'_checks'),targets,int(scale),int(samples))

