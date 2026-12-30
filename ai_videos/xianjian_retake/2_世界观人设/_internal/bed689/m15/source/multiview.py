from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
version,k,scale,samples,*keys=sys.argv[sys.argv.index('--')+1:]
folder=w/version
bpy.ops.wm.open_mainfile(filepath=str(folder/(k+'_689.blend')))
s=bpy.context.scene
print(k,len(s.objects),flush=True)
out=folder/'inspection'/('house_'+k);out.mkdir(exist_ok=True,parents=True)
cameras={}
for pair in keys:
 card,poses=pair.split(':')
 suffix=''if card=='bed' else card
 src=json.loads((folder/(k+'_'+suffix+'views.json')).read_bytes())
 for name in poses.split(','):
  cameras[card+'_'+name]=src[name]
render(s,cameras,out,list(cameras),int(scale),int(samples))

