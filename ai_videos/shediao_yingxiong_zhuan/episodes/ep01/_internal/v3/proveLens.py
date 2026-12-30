"""校勘剧中关键视线和接触，抽取自当前彩色片的实际 .blend。测试帧独立存放。"""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).parent))
from makeLens import validate,V
def test(args):
 pl,edition,fr=args.split('@')
 p,a,s,cuts=validate(pl,edition)
 cfg=bpy.context.preferences.addons['cycles'].preferences
 cfg.compute_device_type='OPTIX';cfg.get_devices()
 assert any(d.type=='OPTIX'for d in cfg.devices)
 for dev in cfg.devices:dev.use=dev.type=='OPTIX'
 ns={'s':s,'bpy':bpy}
 exec(compile((V/'mergeH.py').read_text('utf8'),'mergeH.py','exec'),ns)
 def add(n,obj=None,P=None,xyz=(0,0,0)):
  ob=bpy.data.objects.new(n,obj);s.collection.objects.link(ob);ob.parent=P;ob.location=xyz
  return ob
 ns['add']=add
 s.frame_set(1);ns['batch_mesh'](s)
 r=s.render;r.use_persistent_data=True;r.use_overwrite=False
 s.render.use_overwrite=True
 d=V/'retake'/('approved'+edition)/pl
 d.mkdir(parents=True,exist_ok=True)
 s.render.resolution_percentage=47;s.cycles.samples=5
 for f in map(int,fr.split(',')):
  s.frame_set(f);r.filepath=str(d/('%04d.jpg'%f))
  bpy.ops.render.render(write_still=True)
  print('校勘',pl,f,flush=True)
for arg in sys.argv[sys.argv.index('--')+1:]:test(arg)