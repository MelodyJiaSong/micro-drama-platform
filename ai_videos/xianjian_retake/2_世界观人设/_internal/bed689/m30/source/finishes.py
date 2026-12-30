"""Relieve neighbouring doorways and replace stretched wood on the older inn shell."""
from roomlib import *
def hallway(s,layout):
 # Pots in the two rows were joined to lanterns, not to the guest rooms.
 # Preserve each joined piece and group the pots on the two wall piers beside the doors.
 jars=set()
 for o in s.objects:
  if o.library or o.type!='MESH' or not o.name.startswith(('大堂 · 账册门灯与酒坛·乌木','大堂 · 账册门灯与酒坛·陶')):continue
  mesh=o.data.copy();bm=bmesh.new();bm.from_mesh(mesh)
  pool=set(bm.verts)
  while pool:
   first=pool.pop();group={first};stack=[first]
   while stack:
    for edge in (n:=stack.pop()).link_edges:
     u=edge.other_vert(n)
     if u in pool:pool.remove(u);stack.append(u);group.add(u)
   m=o.matrix_world
   x,y,z=sum((m@v.co for v in group),V((0,0,0)))/len(group)
   if abs(abs(x)-4.36)>.022 or z>.71 or not -5.47<y<-3.37:continue
   idx=round((y+5.4)/.46)
   assert 0<=idx<5
   jars.add((int(x>0),idx))
   p=(4.49 if x>0 else -4.49,[-5.515,-5.052,-3.075,-2.598,-2.127][idx])
   delta=m.inverted().to_3x3()@V((p[0]-x,p[1]-y,0))
   for v in group:v.co+=delta
  bm.to_mesh(mesh);bm.free();o.data=mesh
 print('门前酒瓮',len(jars),flush=True)
 assert len(jars)==10
 # A continuous grout bed under the rectangular stone floor prevents sky appearing in gaps.
 R=Room(s,'廊下 · 衔接');R.group('foundation','石砖底灰')
 R.box('大堂灰缝衬层',-5,.5,-3.719,20.004,12.004,.213,mat('石缝灰','5C5248',.928,style='stone'),0)
 # Old guest interiors share materials with the inn. Leave every structural anchor intact.
 linen=mat('旧棉衾','8C4E3D',.78,style='linen');pillow=mat('荞麦枕','D7BD91',.914,style='linen')
 stone=[mat('走道石'+str(j),q,.741,style='stone')for j,q in enumerate(['716863','726961','87796F','736963','807166','7F7167'])]
 kinds={'timber':'旧','plank':'墙B','darkwood':'柱'}
 changed=0
 for o in list(s.objects):
  if o.library or o.type!='MESH' or not o.data.materials or o.get('part') or o.name.startswith('卧 · '):continue
  label=o.name.split('.')[0];m=o.data.materials[0]
  if not m:continue
  kind=m.name.split('.')[0];choice=None
  if label=='石板':
   choice=stone[(sum(int(c)for c in o.name if c.isdecimal())+2)%len(stone)]
  elif kind in kinds:
   a,b,c=o.dimensions
   axis=2 if label in ('房门侧墙','山墙','隔墙','墙裙','柱','支柱','门框','栏杆')else max(range(3),key=(a,b,c).__getitem__)
   choice=wood(kinds[kind] if label not in ('桌面','台面','板凳','踏板','廊板')else '暖',axis)
  elif label in ['衾','枕']:
   choice=linen if label=='衾'else pillow
   if not any(m.type=='BEVEL'for m in o.modifiers):
    be=o.modifiers.new('布边','BEVEL');be.width=min(o.dimensions)*.344;be.segments=6;be.harden_normals=True
  if choice:
   o.material_slots[0].link='OBJECT';o.material_slots[0].material=choice
   changed+=1
 print('更新材质',changed,flush=True)
 bpy.context.view_layer.update()

