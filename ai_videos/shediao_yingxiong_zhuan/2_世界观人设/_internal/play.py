import bpy,json,hashlib,math
from pathlib import Path
base=Path(__file__).parent
root=base.parents[1]
qc=[]
for row in json.loads((base/'skills.json').read_text(encoding='utf8')):
 file=root/row['model']
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
 s=bpy.context.scene
 rig=bpy.data.objects['动作骨架'];act=rig.animation_data.action
 assert row['id'] in act.name and act.asset_data
 frames=[];d=[];contacts=[0];lengths=[];foot=[]
 for f in range(1,s.frame_end+1):
  s.frame_set(f)
  pose=rig.pose.bones
  typ=row['tool']
  if typ in ['刀','枪','担','桨','旗','杖','剑','左剑','鞭','棒','弓','左绳']:
   shaft=bpy.data.objects[typ]
   assert not shaft.hide_render
   for side in (['.L','.R'] if typ in ['枪','担','桨','旗','杖']else['.L'] if typ in ['左剑','弓','左绳']else['.R']):
    grip=pose['palm'+side]
    center=grip.head+(grip.tail-grip.head).normalized()*.084
    q=shaft.matrix_world.inverted()@center
    contacts.append(math.hypot(q[0],q[2]))
  points=[pose[t].head[:]for t in ['palm.L','palm.R','foot.L','foot.R','head']]
  frames.append([[round(x,5)for x in p]for p in points])
  for suffix in ['.L','.R']:
   for a,b in [('arm','fore'),('fore','palm'),('thigh','shin'),('shin','foot')]:
    d.append((pose[a+suffix].tail-pose[b+suffix].head).length)
   foot.append(pose['foot'+suffix].head.z)
   lengths.append((bpy.data.objects['palm'+suffix].matrix_world.translation-pose['palm'+suffix].head).length)
 assert all(math.isfinite(x)for frame in frames for p in frame for x in p)
 stamp=hashlib.sha256(str(frames).encode()).hexdigest()
 qc.append(dict(id=row['id'],hash=hashlib.sha256(file.read_bytes()).hexdigest(),trajectory=stamp,frames=len(frames),grip_axis=round(max(contacts),5),poses=len(set(map(str,frames))),max_gap=round(max(d),5),skin_gap=round(max(lengths),5),floor=round(min(foot),4),action=act.name))
 if row['id'] in ('k001','k027','k091'):
  s.frame_set(22);s.render.engine='CYCLES';s.cycles.samples=2;s.cycles.max_bounces=1;s.cycles.use_denoising=True
  s.render.resolution_percentage=42
  s.render.filepath=str(base/(row['id']+'.png'));bpy.ops.render.render(write_still=True)
(base/'motion_qc.json').write_text(json.dumps(qc,ensure_ascii=False,indent=2),encoding='utf8')
