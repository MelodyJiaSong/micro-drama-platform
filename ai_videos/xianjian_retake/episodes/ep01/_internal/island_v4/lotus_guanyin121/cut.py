from pathlib import Path
import bpy,json,numpy as np,hashlib
H=Path(__file__).resolve().parent;prev=H.parent/'lotus_direct120'
track=json.loads((prev/'track.json').read_bytes());s=bpy.context.scene
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==track['layout']
keep=[];shift=0;dropped={49,50,51};delete=[];s.timeline_markers.clear()
for r in track['shots']:
 if r['n']in dropped:
  shift+=r['b']-r['a']+1;delete.append(bpy.data.objects[r['camera']]);continue
 for j in ['a','b','start','stop','mid']:r[j]-=shift
 for q in r['samples']:q['fr']-=shift
 r['sample']['fr']-=shift
 s.timeline_markers.new(r['key'],frame=r['a']).camera=bpy.data.objects[r['camera']]
 keep.append(r)
bpy.data.batch_remove(ids=delete)
assert len(keep)==88 and shift==184
for o in s.objects:
 if not o.animation_data or not o.animation_data.action:continue
 for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  keys=fc.keyframe_points
  v=np.empty(len(keys)*2,np.float32);keys.foreach_get('co',v)
  times,values=v.reshape(-1,2).T
  # Include samples either side of each cut so interpolation can't change remaining shots.
  t=np.union1d(times,[2289,2474])
  t=t[(t<=2289)|(t>=2474)]
  y=np.interp(t,times,values)
  x=t-(t>=2474)*184
  keys.clear();keys.add(len(t))
  keys.foreach_set('co',np.stack((x,y),axis=1).astype('f').ravel())
  for k in keys:k.interpolation='LINEAR'
  fc.update()
track['prior']=track['layout'];track['shots']=keep;track['frames']=s.frame_end=keep[-1]['b'];s.frame_set(1);s.name='水阵 · 121 | 观音指路'
bpy.context.preferences.filepaths.save_version=0
path=H/'full.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
track['layout']=hashlib.sha256(path.read_bytes()).hexdigest()
(H/'track.json').write_text(json.dumps(track,ensure_ascii=False,indent=1),'utf8')
print('EDIT',len(keep),s.frame_end,len(s.timeline_markers),flush=True)
