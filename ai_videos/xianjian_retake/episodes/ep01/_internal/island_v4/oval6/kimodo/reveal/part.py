import bpy as bp,sys,os,math
from pathlib import Path
K=Path(__file__).parent
sc=bp.context.scene;bp.context.preferences.filepaths.save_version=0
mode=sys.argv[-1]
if mode=='side':
 sc.camera=bp.data.objects['Body mechanics']
 for c in sc.collection.children:
  if c.name.startswith('03'):c.hide_render=True;c.hide_viewport=True
 floor=bp.data.collections.new('06 • Floor');sc.collection.children.link(floor)
 def mat(label,base):
  m=bp.data.materials.new(label);m.diffuse_color=(*base,1);m.roughness=.98;return m
 def quad(label,x,y,sx,sy,h,m):
  me=bp.data.meshes.new(label);me.from_pydata([(x-sx,y-sy,h),(x+sx,y-sy,h),(x+sx,y+sy,h),(x-sx,y+sy,h)],[],[(0,1,2,3)])
  o=bp.data.objects.new(label,me);floor.objects.link(o);me.materials.append(m)
 quad('ground',0,0,55,55,0,mat('coal',(.068,.103,.111)))
 m=mat('grid',(.103,.154,.168))
 for i in range(-16,22):
  quad('line',i*1.0,0,.003,15,.0007,m)
  quad('line',0,i*1.0,15,.003,.0009,m)
 sc.world.color=(.031,.041,.047)
 sc.display.shadow_shift=.111;sc.display.light_direction=(.456,.079,.86)
 sc.render.resolution_x=1056;sc.render.resolution_y=810
 bpy=bp
 sc.frame_set(1)
 if sys.argv[-3] in ('1','0'):bp.ops.wm.save_as_mainfile(filepath=str(K/'Profile.blend'),compress=True)
if sys.argv[-3]=='0':sys.exit(0)
dest=K/mode;dest.mkdir(exist_ok=True)
sc.render.filepath=str(dest/'x')
sc.display.render_aa='FXAA'
sc.render.image_settings.quality=96
sc.render.resolution_percentage=100
sc.frame_start=int(sys.argv[-3]);sc.frame_end=int(sys.argv[-2]);bp.ops.render.render(animation=True)

