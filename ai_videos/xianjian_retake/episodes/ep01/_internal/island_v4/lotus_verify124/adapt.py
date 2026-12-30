from pathlib import Path
import bpy,math,json,hashlib
from mathutils import Vector as V
H=Path(__file__).resolve().parent
A=H.parent/'lotus_glow122'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_bytes())
def write(n,x):(H/n).write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
s=bpy.context.scene;O=bpy.data.objects
m=read(A/'track.json');m['prior']=m['layout']
assert sha(Path(bpy.data.filepath))==m['layout']
s.frame_set(1)
trigger=O['四方机关']
for f,z in [(3511,-.23),(3522,-.205),(3524,-.205),(3529,.038)]:
 trigger.location.z=z;trigger.keyframe_insert(data_path='location',index=2,frame=f)
def linear(o):
 for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  for k in c.keyframe_points:k.interpolation='LINEAR'
def k(o,f,prop,val):
 setattr(o,prop,val);o.keyframe_insert(data_path=prop,frame=f)
# As the stone breaks, collapse the whole plinth too. Keep a scattering of chips.
for index,impact in enumerate([1294,1765,1877,2321,2643,3150],1):
 ob=O[f'石身{index}.0']
 for f,z in [(1,1),(impact+7,1),(impact+11,.78),(impact+17,.1),(impact+19,.00001),(4147,.00001)]:
  k(ob,f,'scale',(max(.00001,z**.34),max(.00001,z**.34),z))
 linear(ob)
for f,z in [(3568,.038),(3580,-.23),(3590,-.23)]:k(trigger,f,'location',(0,0,z))
s.name='荷叶水阵 124 · 循光踏阵'
guide=O['入口方砖·微光']
guide.animation_data_clear()
guide.scale=(1,1,1)
# Keep just the northwest plate. The built-in dark stone below it remains visible at troughs.
for ob in list(guide.children):
 if not (ob.location.x<0 and ob.location.y>0):
  bpy.data.objects.remove(ob,do_unlink=True)
m['duals']=[d for d in m['duals'] if d[0]!=guide.name or d[1]=='引路·玉.001']
assert len(guide.children)==6
def pulse(f):
 if not 3265<=f<=3523:return 0
 return min(1,(f-3264)/8,(3524-f)/4)*(.5+.5*math.cos((f-3354)*2*math.pi/28.8))
write('pulse.json',[pulse(i) for i in range(1,4148)])
c=O['引路·玉.001']
for ob in guide.children:
 if ob.name.startswith('B.'):continue
 mat=ob.active_material
 nd=next(a for a in mat.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
 nd.inputs['Base Color'].default_value=(.25,.27,.29,1)
 nd.inputs['Emission Color'].default_value=(.91,.98,1.,1)
 if ob.name in ('引路·玉.001',sorted([q.name for q in guide.children if q.name.startswith('引路·缘')])[0]):
  port=nd.inputs['Emission Strength']
  for i in range(3263,3526):
   port.default_value=2.8*pulse(i)
   port.keyframe_insert(data_path='default_value',frame=i)
for f,v in [(1,-.16),(3264,-.16),(3265,0),(3523,0),(3524,-.16),(4147,-.16)]:k(guide,f,'location',(0,0,v))
linear(guide)
leaf=O['青叶14.001']
def clone(o,par):
 z=o.copy();o.users_collection[0].objects.link(z);z.parent=par
 for x in list(o.children):clone(x,z)
 return z
new=clone(leaf,None);new.name='归岸青叶';new.location=(3.36,-3.36,-.068)
m['duals'].append([new.name,next(x.name for x in new.children_recursive if x.name.startswith('叶面')),next(x.name for x in new.children_recursive if x.name.startswith('B.荷叶'))])
for par in [O[x]for x in ['渡叶·主控制','换叶站·来路褐叶','换叶站·对岸褐叶']]:
 extra=0 if par.name.startswith('渡叶')else 21
 for f,r in [(1,1),(3573+extra,1),(3582+extra,.93),(3596+extra,.000001),(4147,.000001)]:k(par,f,'scale',(r,)*3)
 for obj in par.children_recursive:
  if obj.type!='MESH':continue
  if obj.name.startswith('B.'):
   tint=tuple(obj.color)
   for f,col in ((3555,tint),(3572,(.19,.19,.19,1))):
    obj.color=col;obj.keyframe_insert(data_path='color',frame=f)
   obj.animation_data_clear();obj.color=tint
  elif obj.active_material:
   mat=obj.active_material.copy();obj.data=obj.data.copy();obj.active_material=mat
   nd=next((a for a in mat.node_tree.nodes if a.type=='BSDF_PRINCIPLED'),None)
   if nd:
    u=nd.inputs['Base Color'];t=mat.node_tree
    mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(.2,.21,.21,1)
    if u.is_linked:t.links.new(u.links[0].from_socket,mix.inputs[1])
    else:mix.inputs[1].default_value=u.default_value
    t.links.new(mix.outputs[0],u)
    for f,val in ((3555,0.),(3572,1.)):
     mix.inputs[0].default_value=val;mix.inputs[0].keyframe_insert(data_path='default_value',frame=f)
 linear(par)
# Show pale stone piers supporting the caps, using the same width for both layers.
import bmesh
def octagon(z):
 mesh=bpy.data.meshes.new('水阵·八棱白柱')
 bm=bmesh.new()
 bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.5,radius2=.5,depth=1)
 bm.to_mesh(mesh);bm.free()
 z.data=mesh
 z.rotation_euler.z=math.pi/8
for i in range(26):
 o=O['白柱%02d'%i]
 for z in o.children_recursive:
  if z.type!='MESH':continue
  nm=z.name.removeprefix('B.')
  if nm.startswith(('桥纹','滴水线','方章')):z.scale=(.000001,)*3
  if nm.startswith(('顶面','桥柱')):
   octagon(z)
   if nm.startswith('桥柱'):z.scale=(1.86,1.86,1.67);z.location.z=-.869
   else:z.scale=(2.005,2.005,.045);z.location.z=-.022
   if not z.name.startswith('B.'):
    z.color=(.67,.72,.715,1)
    mat=bpy.data.materials.get('阵桥·浅灰岩') or bpy.data.materials.new('阵桥·浅灰岩')
    mat.use_nodes=True;next(a for a in mat.node_tree.nodes if a.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=z.color
    z.data=z.data.copy();z.active_material=mat
# Short approach via a fixed leaf. Match the two successive steps to the available boot cycle.
def smooth(z):
 z=min(1,max(0,z));return z*z*(3-2*z)
for row in m['shots']:
 n=row['n'];cam=O[row['camera']]
 if n not in [76,83,84,85,86,87,88]:continue
 for v in row['samples']:
  f=v['fr']
  if n in (84,85):
   d=1.46*smooth((f-3385)/65)
   z=V(v['raft'])+V((d,-d,0))
   v['raft']=list(z);k(O['渡叶·主控制'],f,'location',z)
   d2=d*(1-smooth((f-3424)/41))
   if f<3465:
    p=V(v['p'])+V((d2,-d2,0));p.z=p.z*(1-smooth((f-3444)/14))-.068*smooth((f-3444)/14)
    v['p']=list(p);k(O['少年 · 落点'],f,'location',p)
  if n==76:
   v['target']=[.02,.02,.35]
  if n==83:
   v['eye']=[9.3,-9.3,6.1-.67*(f-3332)/52]
   v['target']=[0,0,.1]
  if n==84:
   t=(f-row['a'])/(row['b']-row['a'])
   v['eye']=[14.1-1.4*t,-.6,12.-1.6*t];v['target']=[3.52-.61*t,-3.52+.61*t,.14]
  if n==85:v['target']=[2.85,-2.85,.57];v['eye']=[7.95,-.18,3.88]
  if n==86:
   cam.data.lens=32;v['lens']=32
   v['eye']=list(V(v['target'])+(V(v['eye'])-V(v['target']))*.78)
   if f<3524:
    u=1-smooth((f-3494)/30)
    v['eye']=list(V(v['eye'])+V((-.9,-.51,1.08))*u)
   if f>3525:
    u=smooth((f-3525)/37)
    v['eye']=list(V(v['eye']).lerp(V((2.8,2.2,13.8)),u))
    v['target']=list(V(v['target']).lerp(V((2.46,-2.46,.18)),u))
  if n==87:
   t=(f-3598)/48
   v['eye']=[6.33,1.27+.28*t,.31+.32*t];v['target']=[3.22,3.22,.15]
  if n==88:
   t=smooth((f-3647)/80)
   v['eye']=list(V((9.1,-1,2.0)).lerp(V((34,-9,20)),t)+V((0,0,6.8*math.sin(t*math.pi))))
   v['target']=list(V((4.1,4.1,.52)).lerp(V((17.15,17.15,.35)),t))
  k(cam,f,'location',v['eye']);k(cam,f,'rotation_euler',(V(v['target'])-V(v['eye'])).to_track_quat('-Z','Y').to_euler())
 linear(cam)
 if n==86:row['mid']=3510
 row['sample']=row['samples'][row['mid']-row['a']]
for name in ['少年 · 落点','渡叶·主控制']:linear(O[name])
# Keep hidden ferry position fixed following its last trip.
for r in m['shots']:
 for v in r['samples']:
  if v['fr']>=3494:
   v['raft']=[4.99,-4.99,v['raft'][2]]
   k(O['渡叶·主控制'],v['fr'],'location',v['raft'])
 r['sample']=r['samples'][r['mid']-r['a']]
linear(O['渡叶·主控制'])
linear(trigger)
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(H/'full.blend'),compress=True)
m['layout']=sha(H/'full.blend')
write('track.json',m)
frag=read(A/'fracture.json');frag.update(layout=m['layout'],glow=3265);write('fracture.json',frag)
print('124 saved',flush=True)
