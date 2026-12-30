from pathlib import Path
exec(compile(Path(__file__).with_name('stages.py').read_text('utf-8-sig').split("if __name__")[0],'stages.py','exec'))
for tag,rooms in [('shuiyue',['palace']),('yuhang',['loft','hall'])]:
 target=tag+'_after'
 f=D.parent/'buildings/look'/tag/(tag+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(f))
 scene=bpy.context.scene
 if tag=='shuiyue':
  for o in list(scene.objects):
   if o.name.startswith(('红烛','灯台','烛芯')) and o.location.y<2.3 and o.location.x<0:
    if o.name.startswith('烛芯'):bpy.data.objects.remove(o,do_unlink=True);continue
    o.rotation_euler.x=pi*.5
    o.location.y=.46+(.25 if o.name.startswith('红烛') else 0)+.14*o.location.x
    o.location.z=.116
   elif o.name.startswith('跪垫') and o.location.x>0:
    o.location.x+=.42;o.location.y-=.82;o.rotation_euler.z=.68
 else:
  for o in scene.objects:
   if o.location.z>1.2:continue
   if o.name.startswith(('板凳','凳脚')) and o.location.x>1 and o.location.x<4.1 and o.location.y<-1 and o.location.y>-1.55:
    o.location.y-=1.08;o.location.x-=1.09;o.rotation_euler.z+=.51
   if o.name.startswith(('壶','茶盏')) and 1<o.location.x<3.4 and -1.2<o.location.y<0:
    o.location.x-=1.36;o.location.z=.087;o.rotation_euler.y=1.5
   if o.name.startswith('红枣'):
    o.location.x+=.68+random.uniform(.2,1.97);o.location.y+=random.uniform(-1.5,1.3);o.location.z=.05
 dest=D/target;dest.mkdir(exist_ok=True);dst=dest/(target+'.blend')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
 render(target,{k:existing[tag][k] for k in rooms},dst)

