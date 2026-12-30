from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=read(H/'track.json');shots=meta['shots']
s=bpy.context.scene
assert sha(Path(bpy.data.filepath))==meta['layout']
assert s.frame_start==1 and s.frame_end==meta['frames']==4147
assert s.render.fps==24 and len(s.timeline_markers)==len(shots)==80
assert all(x['a']==y['b']+1 for x,y in zip(shots[1:],shots))
objs=bpy.data.objects
def chain(o):
 while o:
  yield o.name
  o=o.parent
def const(o):
 return not any(objs[k].animation_data for k in chain(o))
for root,f,g in meta['duals']:
 assert root in set(chain(objs[f])).intersection(chain(objs[g])),[root,f,g]
 assert '电影预演' in objs[f].users_collection[0].name and '位置参考' in objs[g].users_collection[0].name,(f,g)
def packed():
 return hashlib.sha256(json.dumps([(o.name,tuple(round(x,5)for row in o.matrix_world for x in row))for o in fixed],ensure_ascii=False).encode('utf8')).hexdigest()
s.frame_set(1)
fixed=[o for o in s.objects if o.type=='MESH' and const(o)];fingerprint=packed()
cache={}
def at(o,key,i):
 id=(o.name,key)
 if id not in cache:
  ch=o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
  cache[id]=sorted([f for f in ch if f.data_path==key],key=lambda f:f.array_index)
 return V([f.evaluate(i)for f in cache[id]])
def solid(o):
 q=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=q.data
 return BVHTree.FromPolygons([q.matrix_world @ v.co for v in m.vertices],[p.vertices[:]for p in m.polygons])
def check(m):
 s.frame_set(m)
 head=objs['铁锤']
 parts=[o for o in s.objects if o.type=='MESH' and '石身6.1' in chain(o) and not o.name.startswith('B.')]
 h=solid(head);v=[head.matrix_world@v.co for v in head.data.vertices]
 hits=[];d=999
 for part in parts:
  other=solid(part)
  if h.overlap(other):hits.append(part.name);d=0
  else:d=min(d,*(other.find_nearest(p)[3] for p in v))
 return [m,round(d,6),hits]
impact=[check(i)for i in range(3147,3156)]
print('Contact',impact,flush=True)
bounds=[];deltas=[];actor=objs['少年 · 落点']
for row in shots:
 assert row['sample']==row['samples'][row['mid']-row['a']]
 cam=objs[row['camera']]
 for v in row['samples']:
  fr=v['fr'];assert (at(cam,'location',fr)-V(v['eye'])).length<.00002
  assert (at(actor,'location',fr)-V(v['p'])).length<.00002
  assert (at(objs['渡叶·主控制'],'location',fr)-V(v['raft'])).length<.00002
  if v['tip']:assert (at(objs['锤头主控'],'location',fr)-V(v['tip'])).length<.00002
  assert abs(cam.data.lens-v['lens'])<.001
 for l,r in zip(row['samples'],row['samples'][1:]):
  deltas.append([math.dist(l['p'],r['p']),l['fr']])
 for j in (row['a'],row['mid'],row['b']):
  s.frame_set(j)
  assert s.camera==cam,(j,cam.name,s.camera.name)
  state=row['samples'][j-row['a']]
  assert (cam.location-V(state['eye'])).length<.0001
  assert ((cam.rotation_euler.to_matrix()@V((0,0,-1)))-(V(state['target'])-cam.location).normalized()).length<.0001
  assert (actor.location-V(state['p'])).length<.0001
  if j==row['mid']:
   bounds.append([j,row['n'],sum(objs['白柱%02d'%i].location.z>-.1 for i in range(26)),objs['莲子·主控制'].scale.x>.5])
assert packed()==fingerprint
frag=read(H/'fracture.json')
assert len(frag['bits'])==28
assert not any(j.name in ['石刻字','石刻字.001','玉座铭板','B.玉座铭板']for j in s.objects)
for f in (3149,3150,3151,3152,3181,3206,3267,3304,3360,3522,3524,3544,3600,3614,4026):
 s.frame_set(f)
 assert (objs['锤头主控'].scale.x>.8)==(f<3152)
 assert (objs['锤柄主控'].scale.x>.8)==(f<3152)
 assert (sum(objs[n].scale.x>.5 for n,p,r in frag['bits'])==(0 if f<3152 else 28))
 if 3304<=f<=3522:
  assert abs(objs['入口方砖·微光'].location.z)<.001 and len(objs['入口方砖·微光'].children)==6 and objs['四方机关'].location.z<.024
  assert all(objs['白柱%02d'%i].location.z<-.5 for i in range(26))
 if f==3524:
  sole=objs['靴底.001'];tile=objs['引路·玉.001']
  pts=[tuple(sole.matrix_world@V(x)) for x in sole.bound_box]
  assert all(-1.35<x<-.05 and .05<y<1.35 for x,y,z in pts),pts
  assert objs['Boot1'].location.z<.015 and abs(min(z for x,y,z in pts)-tile.matrix_world.translation.z)<.02
  assert abs(objs['入口方砖·微光'].location.z)<.001 and objs['四方机关'].location.z<0
  assert read(H/'pulse.json')[f-1]>.8 and not any(read(H/'pulse.json')[f:])
  print('NW BOOT:',pts,flush=True)
 if f==3544:assert objs['四方机关'].location.z>.029 and objs['入口方砖·微光'].location.z<-.1
print('SHATTER AND STEP OK',flush=True)
print('bridge',[(b[1],b[2]) for b in bounds if b[1] in (86,87,88,91)])
assert max(deltas)[0]<.34,max(deltas)
assert [b[3] for b in bounds if b[1] in (29,31,35)]==[True,True,False]
assert [b[2] for b in bounds if b[1] in (86,87,88,91)]==[0,1,26,26]
audit=dict(footprint=pts,blend=meta['layout'],geometry=fingerprint,linked=len(meta['duals']),fixed=len(fixed),frames=meta['frames'],shots=len(shots),contact=impact,states=bounds,maxStep=max(deltas))
(H/'reopen.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),'utf8')
print('REOPEN OK',len(fixed),max(deltas),flush=True)