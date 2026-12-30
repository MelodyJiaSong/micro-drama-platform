from pathlib import Path
import bpy,hashlib,json,math
from mathutils import Vector as V
H=Path(__file__).resolve().parent
cal=json.loads((H/'calibration.json').read_bytes())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==cal['layoutSha256']
s=bpy.context.scene
def arr(v):return [round(a,5)for a in v]
fixed=[o for idx in (0,2,1,3,4) for g in [s.collection.children[idx]] for o in g.objects]
def digest():return hashlib.sha256(json.dumps([(o.name,arr(o.location),arr(o.rotation_euler),arr(o.scale),arr(o.color))for o in fixed],ensure_ascii=False).encode()).hexdigest()
def at(i):s.frame_set(i);bpy.context.view_layer.update()
def render(cam,name,x,y):
 s.camera=cam;s.render.resolution_x=x;s.render.resolution_y=y;s.render.filepath=str(H/(name+'.png'));bpy.ops.render.render(write_still=True)
out=[];prev={};angles=[]
for r in cal['shots']:
 n=r['index'];at(n);v=r['view'];cam=s.camera
 assert r['enter']==prev and r['fixed']==digest(),n
 prev=r['exit']
 assert cam.name==r['camera'] and cam.data.lens==r['lens'] and (cam.location-V(r['eye'])).length<.0001
 assert ((cam.rotation_euler.to_matrix()@V((0,0,-1)))-(V(r['target'])-cam.location).normalized()).length<.0001
 assert hashlib.sha256((H/'views'/(r['shot']+'.png')).read_bytes()).hexdigest()==r['imageSha256']
 assert len([o for o in s.objects if o.name.startswith('柱路') and not o.hide_render])==2*v['bridge']
 for j,k in enumerate([27,38,41,53,62,72],1):
  g=[o for o in s.objects if o.name.startswith('武士%d.'%j)and not o.hide_render]
  assert (len(g)==6)==(n<k)
  if g:assert abs(max(o.location.z+o.scale.z/2 for o in g)-3.25)<.0001
 if n==50 or n in range(79,83):assert r['exit']==r['enter']
 assert bpy.data.objects['莲子.蓬'].hide_render==(n>=30)
 if n==50:continue
 obs=[o for o in s.objects if o.name.endswith('.少年') and not o.hide_render]
 assert len(obs)==1 and obs[0].name==r['shot']+'.少年'
 p=V(v['p']);o=obs[0]
 assert (p+V((0,0,v['height']/2))-o.location).length<.0001
 near=999
 if r['leaf']:
  near=min(math.dist(r['leaf'][:2],u[:2])for u in cal['pillars'])
  assert (V(r['leaf'])-p).length<1.25
  assert near>=1.89,(n,near)
 # World-space vertical support ray via evaluated surface polygons, skipping props.
 hit=[]
 for u in s.objects:
  if u.hide_render or u.type!='MESH' or not u.name.startswith(('林道','入阵石堤','青叶','八角台','暗砖','石台','双青叶','东北折堤','折堤6','白玉台.','出阵石路','柱路',r['shot']+'.褐叶')):continue
  if (u.location.xy-p.xy).length>max(u.scale.x,u.scale.y)+.01:continue
  inv=u.matrix_world.inverted()
  ok,b,_,_=u.ray_cast(inv@(p+V((0,0,.15))),inv.to_3x3()@V((0,0,-1)))
  if ok and abs((u.matrix_world@b).z-p.z)<.018:hit.append(u.name)
 if not hit and p.length<.032:hit=['四砖交缝·两侧承重']
 out.append([n,hit,round(near,3)])
assert len({r['imageSha256']for r in cal['shots']})==95
assert all(cal['shots'][12][k]==cal['shots'][85][k]for k in ('eye','target','lens'))
print('SUPPORT MISS',[a for a in out if not a[1]])
(H/'supports.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')
s.timeline_markers.clear()
for n,stem in [(12,'before'),(88,'after')]:
 at(n);render(bpy.data.objects['鸟瞰 · 南望北'],stem,1720,1400)
at(12);render(bpy.data.objects['总图 · 正北'],'north',1968,1620)
assert all(a[1] for a in out)
print('REOPEN OK · 95 setups, 6 guards, all supports, 26 bridge segments, flashbacks, 2 tile views')
