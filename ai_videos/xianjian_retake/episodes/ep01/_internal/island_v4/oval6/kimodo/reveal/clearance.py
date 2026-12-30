import bpy as b, numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
K=Path(__file__).parent;scene=b.context.scene;boss=b.data.objects['Thorn crown'];cam=scene.camera
def phys(objs):
 vs=[];fs=[]
 for o in objs:
  if o.type!='MESH':continue
  m=o.matrix_world
  k=len(vs);vs.extend(m@v.co for v in o.data.vertices);fs.extend(tuple(i+k for i in f.vertices)for f in o.data.polygons)
 return BVHTree.FromPolygons(vs,fs)
scene.frame_set(1)
stone=[o for o in scene.objects if o.name.startswith('Slate')]
obstacles=phys(stone+[o for o in scene.objects if o.name.startswith(('Shrub','Banyan','Buttress','Talus','Aerial root','Haze','Crook','Hill'))and not o.hide_render])
rock=phys(stone)
def occl(obs,eye,pt):
 r=pt-eye
 return obs.ray_cast(eye,r.normalized(),r.length)[0] is not None
collisions=[];test=[];motion=[];onsets={};pre=[]
for f in range(1,895):
 scene.frame_set(f)
 eye=cam.matrix_world.translation
 motion.append([*boss.location, boss.scale[0]])
 if f==1 or f>=750:
  if obstacles.overlap(phys(boss.children)):collisions.append(f)
 if f<751:
  p=project(scene,cam,boss.matrix_world@V((0,0,.32)))
  if -.12<p.x<1.12 and -.12<p.y<1.12:
   for o in boss.children:
    if not o.name.startswith(('Ember','Curled horn','Root','Eye')):continue
    for v in list(o.data.vertices)[::4]:
     pt=o.matrix_world@v.co;q=project(scene,cam,pt)
     if 0<q.x<1 and 0<q.y<1 and q.z>0 and not occl(rock,eye,pt):
      pre.append((f,o.name));break
 if 751<=f<=872:
  row={}
  for o in boss.children:
   k=o.name.split('.')[0]
   if k not in ('Root','Eye','Curled horn','Ember','Leaf','Heart'):continue
   hits=sum(not occl(rock,eye,o.matrix_world@v.co) for v in list(o.data.vertices)[::3])
   if hits>0:
    onsets.setdefault(k,f);row[k]=row.get(k,0)+hits
  test.append([f,row])
a=np.array(motion)
rep=dict(probe=test,first=onsets,early=pre[:40],hits=collisions,scale=np.ptp(a[:865,3]),maxDisplacement=np.linalg.norm(np.diff(a[:865,:3],axis=0),axis=1).max())
(K/'clearance.json').write_text(json.dumps(rep),'utf8')
print('checks',onsets, 'pre',len(pre),pre[:5], 'hits',len(collisions),collisions[:12],collisions[-4:], 'scale',rep['scale'],'delta',rep['maxDisplacement'])

assert not pre and not collisions and rep['scale']==0 and rep['maxDisplacement']<.2 and onsets['Curled horn']<onsets['Eye']<810
