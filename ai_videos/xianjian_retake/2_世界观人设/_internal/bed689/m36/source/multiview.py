from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
version,k,scale,samples,*keys=sys.argv[sys.argv.index('--')+1:]
folder=w/version
if (folder/'superseded.txt').is_file():
 raise SystemExit('跳过尚未启动的旧机位组。'+(folder/'superseded.txt').read_text('utf8'))
bpy.ops.wm.open_mainfile(filepath=str(folder/(k+'_689.blend')))
s=bpy.context.scene
print(k,len(s.objects),flush=True)
out=folder/'inspection'/('house_'+k);out.mkdir(exist_ok=True,parents=True)
cameras={}
for pair in keys:
 card,poses=pair.split(':')
 suffix=''if card=='bed' else card
 plan=folder/(k+'_'+suffix+'views.json')
 if plan.exists():src=json.loads(plan.read_bytes())
 else:
  assert k=='yuhang_after' and card in ('inn','kitchen','middle','west','sickbed')
  pref='after_'+card+'_'
  src={o.name[len(pref):]:dict(camera=o.name)for o in s.objects if o.type=='CAMERA' and o.name.startswith(pref)}
 for name in poses.split(','):
  cameras[card+'_'+name]=src[name]
render(s,cameras,out,list(cameras),int(scale),int(samples))

