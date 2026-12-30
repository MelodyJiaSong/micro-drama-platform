import bpy as b,sys,os,json,numpy as np
from pathlib import Path
U=Path(__file__).absolute().parent/'oval6';U.mkdir(exist_ok=True)
out={}
for k in ('0035','0012','0016','0034','0013','0017'):
 b.ops.wm.read_factory_settings(use_empty=True);sc=b.context.scene;sc.render.fps=30
 f=Path('C:/workspace/motion_library/exports/clip_'+k+'/root_cleaned_mesh.fbx')
 b.ops.import_scene.fbx(filepath=str(f),use_anim=True)
 o=next(z for z in sc.objects if z.type=='ARMATURE');ps=o.pose.bones
 a=o.animation_data.action;start,stop=map(int,a.frame_range[:])
 keys=['pelvis','spine_02','spine_04','neck_01','head']+[p+'_'+s for s in 'lr' for p in ['upperarm','lowerarm','hand','middle_01','thigh','calf','foot','ball']]
 vals=[]
 for n in range(start,stop+1):
  sc.frame_set(n)
  vals.append([(o.matrix_world@ps[key].head)[:] for key in keys])
 z=np.array(vals);l,r=z[:,5],z[:,13];mid=(l+r)/2
 print(k,start,stop, np.round(z[0,0],3),np.round(z[-1,0],3),np.round(l[0]-r[0],3),flush=True)
 out[k]=z
np.savez(U/'body.npz',names=keys,**out)


