import sys,json,hashlib,bpy,re,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
rv=Path(sys.argv[-1]).resolve().parent.parent
s=bpy.context.scene
for c in bpy.data.collections:
 if c.hide_viewport and (any(v.get('part','').startswith('blocking.') for v in c.all_objects) or '替身' in c.name):c.hide_viewport=False
for ob in s.objects:
 if ob.get('part','').startswith('blocking.'):ob.hide_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def coords(ob):return [ob.matrix_world@v.co for v in ob.data.vertices]
def lookup(ob):
 ev=ob.evaluated_get(dg);me=ev.to_mesh()
 verts=[ev.matrix_world@v.co for v in me.vertices];polys=[tuple(p.vertices) for p in me.polygons]
 t=BVHTree.FromPolygons(verts,polys);ev.to_mesh_clear()
 return t
def probe(a,b,down):
 A=s.objects[a];B=s.objects[b]
 va=coords(A);ta=lookup(A);tb=lookup(B)
 overlap=ta.overlap(tb)
 penetration=[]
 for pt in va:
  start=pt+down*(-.54)
  hit,normal,face,dist=tb.ray_cast(start,down,1)
  if hit:penetration.append(round(.54-dist,5))
 return dict(pairs=len(overlap),vaCnt=len(va),hitVertices=len(penetration),intrusion=max(penetration,default=None),intrusionCnt=sum(p>.001 for p in penetration))
for k in (['wedding02'] if 'wedding' in s.name else ['vow02','pill03']):
 q=json.loads((rv/k/'probe.json').read_bytes());result=dict(digest=hashlib.file_digest(Path(bpy.data.filepath).open('rb'),'sha256').hexdigest(),pid=os.getpid(),overlap={},visibility={})
 assert q['project']==result['digest']
 names=list(q['actors'])
 for o in names:
  if not ('眉心' in o or '胯部' in o):continue
  assert (s.objects[o].matrix_world.translation-Vector(q['actors'][o]['origin'])).length<.0005
 if k=='pill03':
  result['overlap']['右掌对目标药瓶']=probe('右掌.010','白玉药瓶.012',Vector((0,1,0)))
  result['overlap']['右掌对下搁板']=probe('右掌.010','悬挑搁板.002',Vector((0,0,-1)))
  result['stoppers']=[o.name for o in s.objects if o.get('part','')=='pill.pharmacy' and any(t.material and '瓶塞' in t.material.name for t in o.material_slots)]
  result['positions']=[(o.name,o.get('编号',''),list(o.matrix_world.translation)) for o in s.objects if o.get('part','')=='pill.pharmacy' and o.name.startswith('白玉药瓶')]
 else:
  for n in ['胯部.014','头部.016','胯部.016']:
   for item in ['皮枕','竹簟','青石榻']+(['薄红锦衾'] if k=='wedding02' else []):
    result['overlap'][n+'>'+item]=probe(n,item,Vector((0,0,-1)))
  result['silk']=[o.name for o in s.objects if o.get('part','')=='vow.silks']
 for cam in q['cameras']:
  if cam.endswith('plan') or '_' not in cam:continue
  eye=s.objects[cam].matrix_world.translation
  for pt in [n for n in names if '眉心' in n and '016' not in n]:
   delta=s.objects[pt].matrix_world.translation-eye
   covers=[]
   for n in names:
    if n.endswith(pt.split('.')[-1]) or n.endswith('016') or '眉心' in n or s.objects[n].type!='MESH':continue
    hit,_,_,d=lookup(s.objects[n]).ray_cast(eye,delta.normalized(),delta.length-.01)
    if hit:covers.append([n,round(d,5)])
   if covers:result['visibility'][cam+'/'+pt]=covers
 (rv/k/'contact.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
 print(k,result['overlap'],result['visibility'],flush=True)
