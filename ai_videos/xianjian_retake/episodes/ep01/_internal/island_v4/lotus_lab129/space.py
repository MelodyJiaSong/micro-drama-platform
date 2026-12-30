import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
L=Path(__file__).resolve().parent
N=L.parents[2]/'previews/ep03_lotus_lab129';N.mkdir(parents=True,exist_ok=True)
rows=json.loads((L/'continuity.json').read_bytes())
s=bpy.context.scene
assert len(rows)==len(s.timeline_markers)==80
camlist=[]
f0=s.frame_current
for i,v in enumerate(rows):
 o=bpy.data.objects[v['camera']]
 for label in ('start','end'):
  o['连续状态·'+label]=json.dumps(v[label],ensure_ascii=False)
 o['剧情动作']=v['event'];o['拍摄段']=v['shot']
 if i==19:
  for f in ['water-general.png','water-020.png']:
   im=bpy.data.images.load(str(L/f));im.pack()
   bg=o.data.background_images.new();bg.image=im;bg.alpha=.5;bg.show_background_image=False
  o.data.show_background_images=False
 camlist.append(o.name)
s['版本']='129 | 机位、角色随身物与水阵状态'
s['连续性校验']=hashlib.sha256((L/'continuity.json').read_bytes()).hexdigest()
s.frame_set(958)
assert s.camera.name=='CAM.020'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(N/'full.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(N/'full.blend'))
s=bpy.context.scene
track=json.loads((L.parent/'lotus_pass125/track.json').read_bytes())
checks=[]
for v,u in zip(rows,track['shots']):
 s.frame_set(u['mid'])
 o=s.camera
 assert o.name==v['camera'] and abs(o.data.lens-v['lens'])<1e-5
 assert (o.location-Vector(v['eye'])).length<.0001
 assert ((o.rotation_euler.to_matrix()@Vector((0,0,-1)))-(Vector(v['target'])-o.location).normalized()).length<.0001
 assert json.loads(o['连续状态·end'])==v['end']
 if checks:assert checks[-1]['state']==v['start']
 checks.append(dict(camera=o.name,frame=u['mid'],state=v['end']))
assert len(bpy.data.objects['CAM.020'].data.background_images)>=2
(L/'reopen.json').write_text(json.dumps(dict(cameras=checks,layout=hashlib.sha256((N/'full.blend').read_bytes()).hexdigest()),ensure_ascii=False),'utf8')
print('CAMERAS_VERIFIED',len(checks))