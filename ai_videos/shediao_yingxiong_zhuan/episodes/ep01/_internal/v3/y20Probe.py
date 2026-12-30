from pathlib import Path
h=Path(__file__).parent/'y19.py'
d=h.read_text('utf8').split('task,*places=')[0].replace(' extras=exterior()', ' extras=exterior()\n s.frame_set(45)\n return')
exec(compile(d,__file__,'exec'));make('yard','trial')
def q(v):return tuple(round(x,3)for x in v)
view=bpy.context.evaluated_depsgraph_get()
def look():
 cam=s.camera;matrix=cam.matrix_world
 lens=cam.data.lens
 eye=matrix.translation
 for uy in (.579,.601,.623,.648,.679,.706):
  found={}
  for x in range(355,442,3):
   vec=matrix.to_quaternion()@Vector(((x/1000-.50)*36,(.5-uy)*20.25,-lens))
   ok,p,no,idx,ob,m=s.ray_cast(view,eye,vec.normalized())
   if not ok:continue
   key=ob.name.split('.')[0];found[key]=found.get(key,[])+[q(p)]
  print(uy,[(x,len(z),z[len(z)//2])for x,z in found.items()])
look()
for k in [2,3,5]:
 print('body',k)
 for f in [190,230,340,422,521]:
  s.frame_set(f)
  o=human(k)
  h=sub(o,'躯干');n=sub(h,'头颈')
  print(f,q(o.rotation_euler),q(h.rotation_euler),q(n.rotation_euler),q(limb(k,0)[-1].matrix_world.translation),q(limb(k,1)[-1].matrix_world.translation))
