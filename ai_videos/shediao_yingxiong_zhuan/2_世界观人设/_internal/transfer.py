import bpy,json,hashlib,math
from pathlib import Path
base=Path(__file__).parent;root=base.parents[1]
def read(f):return json.loads((base/f).read_text(encoding='utf8'))
skills=read('skills.json')
qc=read('motion_qc.json')
bpy.ops.wm.open_mainfile(filepath=str(root/skills[0]['model']),load_ui=False)
s=bpy.context.scene
rig=bpy.data.objects['动作骨架']
out=[]
for a,q in list(zip(skills,qc))[1:]+[(skills[0],qc[0])]:
 if a==skills[0]:
  bpy.ops.wm.open_mainfile(filepath=str(root/skills[1]['model']),load_ui=False);s=bpy.context.scene;rig=bpy.data.objects['动作骨架']
 src=root/a['model']
 with bpy.data.libraries.load(str(src),link=False)as (available,load):
  assert q['action'] in available.actions
  load.actions=[q['action']]
 act=load.actions[0]
 rig.animation_data.action=act
 for ob in bpy.data.objects:
  if ob.name.startswith('flex'):ob.hide_viewport=ob.hide_render=a['tool'] not in ['鞭','左绳']
  if ob.name in ['弦上','弦下','箭']:ob.hide_viewport=ob.hide_render=a['tool']!='弓'
  if ob.parent==rig and ob.parent_bone.startswith('grip'):ob.hide_viewport=ob.hide_render=ob.name!=a['tool']
 frames=[]
 for f in range(1,q['frames']+1):
  s.frame_set(f)
  points=[rig.pose.bones[t].head[:]for t in ['palm.L','palm.R','foot.L','foot.R','head']]
  frames.append([[round(x,5)for x in p]for p in points])
 stamp=hashlib.sha256(str(frames).encode()).hexdigest()
 speed=max(math.dist(a,b)for p,q2 in zip(frames,frames[1:])for a,b in zip(p,q2))
 out.append(dict(id=a['id'],match=stamp==q['trajectory'],max_step_m=round(speed,3)))
(base/'transfer.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(len(out),sum(x['match']for x in out))
