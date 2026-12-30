"""雕刻工作灯。合并前检查独立模型，非正式定装。"""
import os,sys
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from sculpt import *
from pathlib import Path
def inspect(tag,variant):
 from mathutils import Vector as V
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;c=s.collection
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 out=Path(__file__).resolve().parent/'sculpt_tests'/tag;out.mkdir(exist_ok=True,parents=True)
 for i,(style,seat,size)in enumerate([('cast',True,3.497),('jade',False,3.177),('moss',False,2.119)]):
  pos=(0,(-1,0,1)[i]*4,0)
  t=Stone('studio.'+style,c,pos,size,0,style,seat)
  if variant=='head':t.face()
  else:t.create('莲座底'+str(i))
  print(style,len(s.objects),flush=True)
 s.world=bpy.data.worlds.new('棚内散射');s.world.color=(.21,.225,.247)
 def aim(o,e,a):
  o.location=e;o.rotation_euler=(V(a)-V(e)).to_track_quat('-Z','Y').to_euler()
 def light(e,a,d,w,t):
  q=bpy.data.lights.new('试光','AREA');q.energy=w;q.color=t;q.shape='DISK';q.size=d
  o=bpy.data.objects.new('试灯',q);c.objects.link(o);aim(o,e,a)
 for i in range(-1,2):
  light((2.74,4*i-2.55,5.68),(0,4*i,2.32),2.36,196,(1,.874,.728))
  light((-.65,4*i+1.56,4.7),(-.25,4*i,1.993),1.87,119,(.858,.906,1))
 z=bpy.data.cameras.new('局部');s.camera=o=bpy.data.objects.new('局部',z);c.objects.link(o)
 s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=3
 cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
 for dev in cp.devices:dev.use=dev.type=='OPTIX'
 if any(v.use for v in cp.devices):s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
 s.render.use_persistent_data=True
 s.render.resolution_x=740;s.render.resolution_y=806;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
 cams=[('close',(1.501,.257,2.57),(.063,0,2.58),78),('profile',(1.086,3.043,1.623),(.033,4,1.742),87),('solemn',(2.743,-3.689,2.405),(.113,-4,2.778),64)]
 if variant!='head':cams.extend([('stand',(6.87,.425,1.696),(0,0,1.615),65),('avenue',(4.353,2.344,1.374),(0,4,1.095),67),('shrine',(7.131,-4.247,1.517),(.25,-4,1.753),61),('robes',(2.457,-3.287,2.029),(.752,-4,1.372),37)])
 for name,e,a,l in cams:
  z.lens=l;aim(o,e,a);s.render.filepath=str(out/(name+'.jpg'));bpy.ops.render.render(write_still=True)
if __name__=='__main__':inspect(*sys.argv[-2:])