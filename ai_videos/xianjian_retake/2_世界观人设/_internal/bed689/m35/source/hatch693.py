"""Same overhead camera on the bedroom floor, plus a northward view across its approach.
Uses anonymous silhouettes for stage volume, not a climb animation or support test."""
from pathlib import Path
import sys,hashlib,json
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
import body691 as man
from through import *
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view
v,k,mode=sys.argv[sys.argv.index('--')+1:]
d=p/v;src=d/(k+'_689.blend')
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
h=s.objects['暗板 · 提起（X 轴 −88°）']
base=V((5,-.5,3.6))
def project(point):return list(V(point)+base)
def camera(key,eye,look,horiz,ortho=False):
 o=bpy.data.objects.new(key,bpy.data.cameras.new(key))
 s.collection.objects.link(o);o.location=project(eye)
 o.rotation_euler=(V(look)-V(eye)).to_track_quat('-Z','Y').to_euler()
 o.data.clip_start=.02;o.data.sensor_width=36;o.data.sensor_fit='HORIZONTAL'
 if ortho:o.data.type='ORTHO';o.data.ortho_scale=horiz
 else:o.data.lens=horiz
 return o
top=camera('床口实测 · 正上',(1.80,5.598,2.34),(1.80,5.598,0),3.4,True)
forward=camera('床口实测 · 南望北',(2.414,2.362,1.197),(2.331,5.341,.861),19.86)
def setangle(deg):
 h.rotation_euler.x=radians(-deg);bpy.context.view_layer.update()
def horizontal(items):
 vs=[(o.matrix_world@V(q)-base).x for o in items for q in o.bound_box]
 return [round(x,6) for x in (min(vs),max(vs))]
def actors(x,y,z,t):
 return man.mannequin(*(V((x,y,z))+base),t,0,0)
poses=[('rising',2.767,5.642,-1.178,2.356),('turn',2.747,5.608,-.903,4.712),('clear',2.779,4.749,.003,4.712)]
states=[('shut',0,None),('half',44,None),('raised',88,None),('rising',88,0),('turn',88,1),('clear',88,2)]
if mode=='measure':
 def items(prefix):return [q for q in s.objects if q.name.split('.')[0]=='卧 · '+prefix]
 bed=horizontal(items('床榻'));legs=horizontal(items('榻脚')+items('护脚'));stem=horizontal(items('独杆'))
 record=dict(site=k,project=digest(src),layout=digest(d/(k+'_layout.json')),origin=list(base),bed=bed,legs=legs,stem=stem,
  hole=[2.3,3.2],poses=poses,views={},tests=[],limit='图内的等身替身仅表示通过时的体积与面朝方向，离地阶段不含抓握、承重和肢体动力学。')
 # Measure the actual cap and the nearest lid face while opening and closing.
 # The radius covers the upper rim and the narrow ring just below it.
 from mathutils.bvhtree import BVHTree
 def realmesh(o):
  t=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  return [t.matrix_world@v.co for v in t.data.vertices],[tuple(q.vertices)for q in t.data.polygons]
 vs,fs=realmesh(items('独杆')[0]);column=BVHTree.FromPolygons(vs,fs)
 z=max(a.z for a in vs)
 ring=[a for a in vs if a.z>=z-.00001]
 assert 30<=len(ring)<=100
 center=sum(ring,V((0,0,0)))/len(ring)
 needles=[a for a in vs if a.z>z-.025]+[center]
 needles+=[center.lerp(q,t/8) for q in ring for t in range(1,8)]
 cap=dict(center=[round(val,6) for val in center-base],rim=len(ring),points=len(needles),checks=[])
 for deg in list(range(89))+list(range(87,-1,-1)):
  setangle(deg)
  a,b=realmesh(h);panel=BVHTree.FromPolygons(a,b)
  nearest=min(panel.find_nearest(q)[3]for q in needles)
  hit=panel.ray_cast(center,V((0,0,1)),.9)
  up=round(hit[3],6)if hit[0]is not None else None
  assert nearest>.001 and not panel.overlap(column),(deg,nearest)
  cap['checks'].append([deg,round(nearest,6),up])
 record['cap']=cap
 print('POLE',cap['center'],cap['rim'],cap['points'],cap['checks'][0],cap['checks'][44],cap['checks'][88],flush=True)
 assert abs(bed[1]-2.25)<.001 and max(legs)<2.3
 for key,angle,i in states:
  setangle(angle)
  ext=horizontal([h]);record['views'][key]=dict(angle=angle,actor=i,camera=list(top.location),axis=list(top.matrix_world.to_quaternion()@V((0,0,-1))),width=top.data.ortho_scale,
      plate=ext,separation=round(ext[0]-bed[1],6),index=round((ext[0]-bed[1])/top.data.ortho_scale*1232,2))
  assert ext[0]-bed[1]>.049 and ext[1]<=3.2
 setangle(88)
 tree,names=world(s)
 for label,*a in poses:
  verts,faces,parts,c=actors(*a)
  volume=BVHTree.FromPolygons(verts,faces)
  contacts=volume.overlap(tree)
  bad=sorted(set((parts[u],names[w]) for u,w in contacts))
  print(label,len(verts),'intersections',len(contacts),bad,flush=True)
  s.render.resolution_x=1232;s.render.resolution_y=693;s.render.resolution_percentage=100
  projected=[world_to_camera_view(s,forward,q)for q in verts if q.z>=3.599]
  limits=[[round(f(q[i]for q in projected),5) for i in range(2)] for f in (min,max)]
  print('BODY',label,limits,flush=True)
  record['tests'].append(dict(phase=label,vertices=len(verts),contact=bad,visible=limits))
  assert min(limits[0])>.018 and max(limits[1])<.982
 print('BED PLATE',bed,ext,legs,stem,flush=True)
 save(d/(k+'_slot.json'),record)
 assert all(not a['contact']for a in record['tests'])
else:
 test=json.loads((d/(k+'_slot.json')).read_bytes())
 assert test['project']==digest(src)and all(not a['contact']for a in test['tests'])
 colors=[mat('体积替身 · 衣','2D7479',.79),mat('体积替身 · 陶','CDB38D',.69),mat('体积替身 · 靴','102034',.696)]
 labels=[]
 for label,*a in poses:
  points,faces,parts,palette=actors(*a)
  labels.append(man.put(s,'体积替身 · '+label,points,faces,palette,colors))
 target=d/'inspection'/('slot_'+k)
 for key,angle,i in states:
  setangle(angle)
  for j,body in enumerate(labels):body.hide_render=j!=i
  cams={'slot_'+key:{'camera':top.name}}
  if key in ('rising','clear'):cams['entry_'+key]={'camera':forward.name}
  render(s,cams,target,list(cams),1232,15,hatch_degrees=angle)
  assert abs(h.rotation_euler.x-radians(-angle))<.0001

