from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
version,k,scale,samples,*keys=sys.argv[sys.argv.index('--')+1:]
folder=w/version
if (folder/'superseded.txt').exists():raise SystemExit('旧版修订中，暂停未开始机位。')
bpy.ops.wm.open_mainfile(filepath=str(folder/(k+'_689.blend')))
view=json.loads((folder/(k+'_views.json')).read_text('utf8'))
s=bpy.context.scene
print('VERIFY',k,len(s.objects),flush=True)
render(s,view,folder/'inspection'/k,keys,int(scale),int(samples))

