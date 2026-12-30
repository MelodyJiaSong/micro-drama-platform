from pathlib import Path
import sys
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
dest,scale,samples,*keys=sys.argv[sys.argv.index('--')+1:]
folder=work/dest
folder.mkdir(exist_ok=True,parents=True)
room=construct()
s=room.scene;s.world=bpy.data.worlds.new('阴天');s.world.color=(.36,.349,.334)
moving,cover=hatch_in(s);views=setup_views(s);config(s);s.view_settings.exposure=-.36
s.camera=s.objects['bed']
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'standalone.blend'),compress=True)
render(s,views,folder,keys,int(scale),int(samples))

