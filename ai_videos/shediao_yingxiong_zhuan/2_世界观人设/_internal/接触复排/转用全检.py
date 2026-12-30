"""在本剧复排人偶的副本中切换当前动作。只更改内存，不自动保存。"""
import bpy,hashlib,json,sys
from pathlib import Path
import numpy as np
# 在 Blender 文本编辑器打开此文件，改为要转入的编号，运行脚本。
编号='k076'
base=Path(bpy.path.abspath(__file__)).resolve().parent
if not (base.parent/'skills.json').exists():
 base=next(d for d in Path(bpy.data.filepath).parents if (d/'_internal/skills.json').is_file())/'_internal/接触复排'
root=base.parents[2]
skills=json.loads((base.parent/'skills.json').read_text('utf8'))
import base64
def switch(row,r,src,verify=False):
 s=bpy.context.scene;rig=bpy.data.objects['动作骨架'];obs=bpy.data.objects
 assert rig.type=='ARMATURE' and len(rig.pose.bones)==r['bone_count'] and 'index2.R' in rig.pose.bones,'需要本剧手部复排人偶'
 assert hashlib.sha256(src.read_bytes()).hexdigest()==r['hash'],'工程已变化，请先重验'
 assert set(r['visible'])<=set(obs.keys())
 with bpy.data.libraries.load(str(src),link=False)as (available,to):
  assert r['action']in available.actions
  to.actions=[r['action']]
 act=to.actions[0]
 rig.animation_data_clear()
 for b in rig.pose.bones:b.matrix_basis=__import__('mathutils').Matrix.Identity(4)
 rig.animation_data_create();rig.animation_data.action=act
 rig.animation_data.action_slot=act.slots[0]
 for ob in s.objects:
  if ob.parent==rig and ob.type=='MESH':ob.hide_render=ob.hide_viewport=ob.name not in r['visible']
 s.frame_start=1;s.frame_end=r['frames'];s.render.fps=24
 s.timeline_markers.clear()
 for label,frame in r['markers']:s.timeline_markers.new(label,frame=frame)
 for name,setting in r['cameras'].items():
  camera=obs[name];camera.location=setting[0];camera.rotation_euler=setting[1];camera.data.ortho_scale=setting[2]
 s.camera=obs['全身'];s['原著行']=row['line'];s['动作']=row['design'];s.name=act.name
 s.frame_set(1)
 if not verify:return
 pack=json.loads((base/'读回'/(row['id']+'.js')).read_text('utf8')[9:-1])
 model=np.frombuffer(base64.b64decode(pack['poses']),dtype='<f4').reshape(s.frame_end,-1,3,4)
 visible=[obs[n] for n,_,_ in pack['parts']]
 peak=0
 geom=0
 for o,(_,bank,_)in zip(visible,pack['parts']):
  geom=max(geom,float(np.max(np.abs(np.array([list(v.co)for v in o.data.vertices])-np.asarray(pack['bank'][bank][0])))))
 mats=hashlib.sha256();names=sorted(rig.pose.bones.keys())
 active=sorted(o.name for o in obs if o.type=='MESH' and o.parent==rig and not o.hide_viewport and not o.hide_render)
 assert active==r['visible']
 for f in range(1,s.frame_end+1):
  s.frame_set(f);bones=rig.pose.bones
  matrices=np.array([o.matrix_world for o in visible],dtype='f')[:,:3,:]
  peak=max(peak,float(np.abs(matrices-model[f-1]).max()))
  mats.update(np.array([list(v)for name in names for v in bones[name].matrix],dtype='f').round(5).tobytes())
  for sn in active:
   if obs[sn].parent_bone in ['grip.R','grip.L','飞剑','弦上','弦下','箭','受术','避让','缨','弧杖'] or sn.startswith(('rod','铁菱')):
    mats.update(np.asarray(obs[sn].matrix_world,dtype='f').round(5).tobytes())
 return mats.hexdigest(),peak,geom
if '--test-transfer' in sys.argv:
 out=[]
 for row in skills[1:]+skills[:1]:
  k=row['id']
  if k in ('k002','k001'):
   target='k001' if k=='k002'else'k076'
   bpy.ops.wm.open_mainfile(filepath=str(root/next(v['model']for v in skills if v['id']==target)),load_ui=False)
  r=json.loads((base/(k+'.json')).read_text(encoding='utf8'))
  stamp,peak,geom=switch(row,r,root/row['model'],True)
  out.append(dict(id=k,target=target,match=stamp==r['full'] and peak<.00001 and geom<.00001,world_peak=peak,vertex_peak=geom,max_step_m=r['main_step'][0],frames=r['frames'],fingerprint=stamp,source=r['hash']))
  print(k,out[-1]['match'],flush=True)
 (base/'全网格转用验收.json').write_text(json.dumps(out,indent=2),encoding='utf8')
 print(len(out),sum(r['match']for r in out))
else:
 row=next(r for r in skills if r['id']==编号)
 record=json.loads((base.parent/'手部核验.json').read_text(encoding='utf8'))[编号]
 switch(row,record,root/row['model'])
