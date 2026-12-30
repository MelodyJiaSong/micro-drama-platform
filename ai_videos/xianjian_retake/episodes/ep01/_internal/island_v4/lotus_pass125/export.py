from pathlib import Path
import bpy,numpy as np, json
H=Path(__file__).parent
s=bpy.context.scene;s.frame_set(1)
for g in s.collection.children:g.hide_viewport=False
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
obs=[o for o in s.objects if o.type in ('EMPTY','MESH') and o.users_collection[0].name[:4] in ('00 •','01 •','02 •')]
ids={o:i for i,o in enumerate(obs)}
parents=np.array([ids.get(o.parent,-1) for o in obs])
mat=np.array([list(map(list,o.matrix_basis))for o in obs],'f')
verts=[];tris=[];anim={};cache={};cnt=0;names=[];mats=[];info=[]
for i,o in enumerate(obs):
 names.append(o.name)
 if o.animation_data and o.animation_data.action:
  a=o.animation_data.action.layers[0].strips[0].channelbags[0]
  kl=[]
  for fc in a.fcurves:
   v=np.empty(len(fc.keyframe_points)*2,'f');fc.keyframe_points.foreach_get('co',v)
   kl.append((dict(location=0,rotation_euler=3,scale=6)[fc.data_path]+fc.array_index,v.tolist()))
  anim[i]=[list(o.location)+list(o.rotation_euler)+list(o.scale),kl]
 if o.type!='MESH':info.append([0,0,0,0,0,0,0]);mats.append([0]*8);continue
 key=o if len(o.modifiers)else o.data
 if key not in cache:
  m=o.evaluated_get(dg).data;m.calc_loop_triangles()
  l=len(m.vertices);v=np.empty(l*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
  nm=np.empty(l*3,'f');m.vertices.foreach_get('normal',nm)
  ix=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',ix)
  center=(v.max(0)+v.min(0))*.5;r=np.linalg.norm(v-center,axis=1).max()
  cache[key]=v,nm.reshape(-1,3),ix,center,r
 v,nm,ix,cen,r=cache[key]
 arr=np.empty((len(v),7),'f');arr[:,:3]=v;arr[:,3:6]=nm;arr[:,6]=i
 verts.append(arr);tris.append(ix+cnt);cnt+=len(v)
 layer=int(o.users_collection[0].name[1])
 info.append([len(ix),layer,*cen,r,int(o.name.startswith('莲池'))])
 a=list(o.color[:3]);b=a;kind=0
 if layer==1 and o.active_material:
  m=o.active_material
  for nd in m.node_tree.nodes:
   if nd.type=='VALTORGB':b=list(nd.color_ramp.elements[-1].color[:3])
  kind={'湖水':1,'金脉':2,'薄水':3,'涟漪':3,'山':4,'碧叶':5,'渡叶':5,'叶筋':5,'肤色':6,'鎏金':7,'金箔':7,'菡萏':8,'花尖':8,'籽':9,'白玉':9,'麻袍':10,'内衫':10,'朱砂':10,'铜绿':7,'木':11,'头发':10,'苔':5}.get(m.name,0)
 if layer==1 and o.active_material and o.active_material.name=='引路·青玉':kind=13
 if layer==1 and o.active_material and o.active_material.name=='引路·内光':kind=14
 root=o
 while root.parent:root=root.parent
 if root.name in ('渡叶·主控制','换叶站·对岸褐叶','换叶站·来路褐叶'):kind=15
 mats.append([*a,kind,*b,int(len(v)>8 and o.name[:3] not in ('石刻字','叶脉'))])
json.dump([names,anim],open(H/'anim.json','w',encoding='utf8'),ensure_ascii=False)
print('scene',len(names),len(anim),cnt,sum(len(x)for x in tris),flush=True)
np.savez(H/'geo.npz',vertices=np.vstack(verts),triangles=np.concatenate(tris),info=np.array(info,'f'),mats=np.array(mats,'f'),parent=parents,local=mat)
