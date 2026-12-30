"""独立装配可切换阵岛子集，减少大型依赖图反复更新，合并时保留世界坐标。"""
import os,sys,faulthandler,time
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from array18 import *
def event(name):print(name,'用时',round(time.perf_counter()-t0,2),flush=True)
def create(key,stage):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 folder=D/key;folder.mkdir(exist_ok=True)
 s=bpy.context.scene;s.name=stage;s.unit_settings.system='METRIC'
 R=Set(s,'阵台总成 '+stage,stage);R.extra={}
 net=grid.atlas(opened=stage=='raised',six=stage in ('empty','raised'))
 event('读取水道')
 N=Grove(R);M=materials();random.seed(87623);R.zone('maze','13C · 荷叶、台基与升柱')
 event('归拢材质')
 pads=platforms(R,N,M);event('石台')
 catalog=veins(R,N,net,M);event('浮水')
 banner=span18(R,N,M);event('桥与刻石')
 file=folder/(stage+'.blend')
 assert not file.exists()
 bpy.context.view_layer.update();event('依赖图')
 bpy.ops.wm.save_as_mainfile(filepath=str(file),check_existing=False,compress=True)
 save(folder/(stage+'.json'),dict(root=R.root.name,sha=digest(file),pads=pads,marker=list(banner),photoCells=[[list(pt),v]for pt,v in catalog.items()],**grid.export(net)))
 event('保存')
if __name__=='__main__':
 t0=time.perf_counter()
 key,stage=sys.argv[-2:]
 with (D/('stacks_'+stage+'.txt')).open('w')as trace:
  faulthandler.dump_traceback_later(90,repeat=True,file=trace)
  try:create(key,stage)
  finally:faulthandler.cancel_dump_traceback_later()
