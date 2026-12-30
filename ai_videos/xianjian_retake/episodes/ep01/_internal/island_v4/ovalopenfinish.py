from pathlib import Path
import bpy as b,sys,json,math
from mathutils import Vector as V
F=Path(__file__).parent/'oval6/open42';sc=b.context.scene
b.context.preferences.filepaths.save_version=0
weap=b.data.objects['Dao • grip'];metal=b.data.objects['Forged blade']
axisZ=V((0,0,1))
tracks=[];changes=[]
for j in range(1,1009):
 sc.frame_set(j);xyz=weap.location.copy();q=weap.rotation_quaternion.copy()
 axis=q@axisZ
 height=lambda q:min((q@v.co).z+xyz.z for v in metal.data.vertices)
 h=height(q);new=q.copy()
 if h<.185:
  # Round off the downward stroke while keeping the weapon anchored to the glove.
  goal=.185-.104*(1-math.exp((h-.185)/.104))
  lo=0;hi=1
  for n in range(21):
   mid=(lo+hi)*.5
   pick=(axis+axisZ*mid).normalized().to_track_quat('Z','Y')
   if height(pick)<goal:lo=mid
   else:hi=mid
  new=(axis+axisZ*hi).normalized().to_track_quat('Z','Y')
  if new.dot(q)<0:new=-new
  changes.append((j,h,height(new)))
 tracks.append((j,xyz,new))
log=json.loads((F/'positions.json').read_text())
for j,origin,q in tracks:
 if not any(x[0]==j for x in changes):continue
 weap.rotation_quaternion=q;weap.keyframe_insert('rotation_quaternion',frame=j)
 log[j-1]['edge']=list(origin+(q@axisZ)*.532)
(F/'positions.json').write_text(json.dumps(log))
(F/'lift.json').write_text(json.dumps(changes))
print('REVISED',len(changes),[x[0] for x in changes],flush=True)
sc.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(F/'Study.blend'),compress=True)
# Separate stripped-down inspection scene. Identical skeleton, weapon, contacts and timeline.
for col in b.data.collections:
 if col.name[:2] in ['02','03','04','05']:
  col.hide_render=True;col.hide_viewport=True
def plane(name,x,y,z,rx,ry,color):
 me=b.data.meshes.new(name)
 me.from_pydata([(x-rx,y-ry,z),(x+rx,y-ry,z),(x+rx,y+ry,z),(x-rx,y+ry,z)],[],[(0,1,2,3)])
 m=b.data.materials.get(color)or b.data.materials.new(color)
 m.diffuse_color=tuple((int(color[i:i+2],16)/255)**2.15 for i in (0,2,4))+(1.,)
 me.materials.append(m)
 ob=b.data.objects.new(name,me);sc.collection.objects.link(ob)
 return ob
plane('Mat',0,0,0,45,45,'334049')
for i in range(-24,25):
 plane('Marker',0,i*.5,.0004,30,.0028,'48555E')
 plane('Marker',i*.5,0,.0006,.0028,30,'48555E')
cam=b.data.objects.new('Coach',b.data.cameras.new('Static orthographic'));sc.collection.objects.link(cam)
cam.data.type='ORTHO';cam.data.ortho_scale=5.46
cam.location=(1.65,-9.4,2.7)
cam.rotation_euler=(V((-1.33,.07,1.19))-cam.location).to_track_quat('-Z','Y').to_euler()
# Follow the mean travel of the performer. Preserve height and scale.
for j in range(1,1009):
 x=sum(log[min(1007,max(0,j-1+dh))]['hip'][0] for dh in range(-12,13))/25
 cam.location=(x+3.446,-9.4,2.7)
 cam.keyframe_insert('location',frame=j)
sc.frame_set(1)
sc.camera=cam;sc.render.filepath='//renders/Single_';sc.display.shading.show_shadows=True
sc.display.matcap_ssao_samples=6
b.ops.wm.save_as_mainfile(filepath=str(F/'Solo.blend'),compress=True)

