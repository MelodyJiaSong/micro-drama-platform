"""首轮回访，修正树根、桥头、护像风化和反打。几何位置均以米计。"""
from surface_pass import *
from mathutils import Matrix
def suffix(o):return int(o.name.split('.')[-1]) if '.'in o.name else 0
def trees(s):
 groups=defaultdict(list)
 for o in s.objects:
  if o.get('part')!='stonegate.tree':continue
  if o.name.startswith('枝干'):groups[suffix(o)//10].append(o)
  if o.name.startswith('林叶'):groups[suffix(o)//42].append(o)
 print('阔叶树分组',[(k,len(v))for k,v in groups.items()],flush=True)
 assert len(groups)==24 and all(len(r)==52 for r in groups.values())
 for k,items in groups.items():
  # Map entire tree with its attached leaves, including both ends of every bough.
  pts=[o.matrix_world@Vec(b)for o in items for b in o.bound_box]
  side=1 if k>=12 else -1
  x=min(side*p.x for p in pts)
  lo=min(p.y for p in pts);hi=max(p.y for p in pts)
  a=min(o for o in (suffix(t)for t in items if t.name.startswith('枝干')))
  trunk=next(o for o in items if o.name.startswith('枝干') and suffix(o)==a)
  orig=center(trunk)
  X=abs(orig.x);Y=orig.y
  if hi<-.83:continue
  # Gate extends to x 6.793, y 4.93. Branches must also stay south of the hall.
  scale=min(1,4.16/max(.01,X-x))
  dest=max(X,7.066+(X-x)*scale)
  target=min(7.92-(hi-Y),Y)
  if target<Y-1.4:
   sy=.721;target=min(7.92-(hi-Y)*sy,Y)
  else:sy=1
  mod=Matrix.Translation((side*dest,target,0))@Matrix.Diagonal((scale,sy,1,1))@Matrix.Translation((-orig.x,-orig.y,0))
  for o in items:
   mat=o.matrix_world.copy()
   if o.data.users>1:o.data=o.data.copy()
   o.data.transform(mat.inverted()@mod@mat);o.data.update()
   o['树组']=k+1
  print('移植',k,tuple(round(t,2)for t in (side*dest,target,scale,sy)),flush=True)
def scout(R):
 # Stand just clear of the traffic lane when framing from the sides.
 def aim(name,eye,tgt,lens):
  a=R.scene.objects[name]
  a.location=eye;a.rotation_euler=(Vec(tgt)-Vec(eye)).to_track_quat('-Z','Y').to_euler();a.data.lens=lens
  R.extra[name].update(eye=list(eye),target=list(tgt),lens=lens)
 def angle(name,m,u,v,h,i,j,z,f):aim(name,place(m,u,v,h),place(m,i,j,z),f)
 angle('path_side',16,118.95,60.05,1.397,116.44,64.55,1.08,25)
 angle('path_wide',16,117.36,74,2.36,117,59,1.16,21)
 angle('forest_side',17,64,18,1.432,60,15.1,1.18,24)
 angle('willow_front',17,121.07,58.5,1.43,126,53.4,.65,29)
 angle('willow_wide',17,119,59.1,2.56,126,53.6,.49,22)
 angle('willow_side',17,124.2,49,1.462,124.64,54.1,.73,28)
 angle('guardianward_reverse',18,81.56,39.52,1.72,78.5,44,.976,26)
 angle('mercy_reverse',18,42.6,-14.63,1.653,38.5,-10.3,1.353,28)
 angle('mazeleaf_front',18,80,8,1.19,80,12,.07,31)
 angle('mazeleaf_wide',18,75,6,2.32,82,13,.021,21)
 angle('mazeleaf_reverse',18,80.1,18.1,1.37,80,12,.09,28)
 angle('mazeleaf_side',18,83.46,13,.682,80,12,.273,30)
 angle('mazeleaf_plan',18,80,12,50,80,12,0,31)
 angle('mazepost_front',18,86,33,1.8,89,26.4,.41,26)
 angle('mazepost_reverse',18,92.63,21,1.45,89,27,.6,32)
 angle('mazepost_side',18,93.39,27.8,.954,89.5,25.89,.276,26)
 angle('mazepost_wide',18,80.54,39.3,6.3,89.51,24.19,.031,21)
 angle('mazepost_plan',18,89.51,25.5,58,89.51,25.5,.09,32)
 aim('courtyard_front',(3.675,-18.061,1.96),(3,-8.064,1.169),27)
 aim('tomb_wide',(5.124,33.94,2.1),(.564,37.31,.83),22)
 # Centred entrance with a slightly elevated clearance for the first bridge posts.
 aim('lotuslake_front',(3.577,-34,1.671),(3.498,-3.92,2.19),42)
def stone(R):
 grey=goldstone('光下苍石','86928B',.747,.008,.713)
 base=goldstone('莲瓣灰青','767E75',.688,.005,.678)
 attach(grey,'mossy_rock',.636,.447,(.847,.935,1.01),False,.418,.0043,.61)
 attach(base,'mossy_rock',.52,.565,(.811,.922,1.021),False,.5,.0061,.56)
 local={o for c in bpy.data.collections if '莲台护像' in c.name for o in c.objects}
 for o in list(R.scene.objects):
  if o.type!='MESH':continue
  if o.get('part')!='lotus.landing' and o not in local:continue
  for slot in o.material_slots:
   if not slot.material:continue
   name=slot.material.name
   if '铜胎'in name or '器身铜绿'in name:slot.link='OBJECT';slot.material=base if '铜胎'in name else grey
def restore(R):
 s=R.scene
 trees(s)
 for o in s.objects:
  if o.name.startswith('枯枝') and o.get('part')=='stonegate.aftermath':
   o.location.z-=.034
 # Only the bodies change the obstruction grid. Neither a fallen lamp nor a hole in the wall is observed.
 if R.state.endswith('after'):
  R.zone('dressing','19 · 可选陈设（不作为原作证据）')
  extra=R.group('vigil','倒灯与断烛 · 仅旧版影片备选')
  extra.hide_render=extra.hide_viewport=True
  for o in list(s.objects):
   if o.get('part')=='palace.damage' and o.name.startswith(('卧灯','断烛')):
    for c in list(o.users_collection):c.objects.unlink(o)
    extra.objects.link(o)
    o['证据']='旧版改编推断，游戏画面中未确认，不默认展示'
  s['遇袭证据']='场景图21新增角色倒地，地图20和21建筑主体未见破洞或烧塌。枯叶和弱光是美术推断。'
 stone(R);scout(R)
 s['照片与影片的差别']='沿用影片的莲栏、长直桥、双立像。宫门后按实机的朱毯石廊相接，不接旧画面的透林庭院，不增设第二座外门。'
 bpy.context.view_layer.update()