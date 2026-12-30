from pathlib import Path
import bpy,math,json,hashlib
from mathutils import Vector as V,Matrix
H=Path(__file__).resolve().parent;R=H.parent/'lotus_verify124'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_bytes())
def write(n,x):(H/n).write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
s=bpy.context.scene;O=bpy.data.objects
m=read(R/'track.json');m['prior']=m['layout']
assert sha(Path(bpy.data.filepath))==m['layout']
for g in s.collection.children:g.hide_viewport=False
def k(o,f,prop,val):
 setattr(o,prop,val);o.keyframe_insert(data_path=prop,frame=f)
def ramp(f,a,b):
 u=max(0,min(1,(f-a)/(b-a)));return u*u*(3-2*u)
rows=m['shots'];samples={v['fr']:v for r in rows for v in r['samples']}
def view(i,f,eye,target,lens):
 v=samples[f];c=O[rows[i-1]['camera']];c.data.lens=lens
 k(c,f,'location',V(eye));k(c,f,'rotation_euler',(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler())
 v.update(eye=list(eye),target=list(target),lens=lens)
def segment(i,a,b,mid):
 r=rows[i-1]
 for marker in s.timeline_markers:
  if marker.camera==O[r['camera']]:marker.frame=a
 r.update(a=a,b=b,start=a-1,stop=b,mid=mid,samples=[samples[j] for j in range(a,b+1)],sample=samples[mid])
s.name='荷叶水阵 125 · 见断路，踏白砖'
segment(46,2319,2357,2341);segment(47,2358,2386,2374)
for f in range(2338,2343):
 v=samples[f];delta=V(samples[2337]['p']).lerp(V(samples[2343]['p']),(f-2337)/6)-V(v['p'])
 for name,key in [('少年 · 落点','p'),('锤头主控','tip'),('锤柄主控','handle')]:
  if v[key]:
   v[key]=list(V(v[key])+delta);k(O[name],f,'location',V(v[key]))
for f in range(2340,2358):
 t=ramp(f,2339,2359);v=samples[2339]
 view(46,f,V(v['eye']).lerp(V((-16.3,71.1,7.5)),t),V(v['target']).lerp(V((-26.22,67,.55)),t),44)
for f in range(2358,2387):
 t=ramp(f,2357,2387)
 view(47,f,V((-22,71,6.2)).lerp(V((-23,68.8,6.1)),t),V(samples[f]['p'])+V((0,-1.35,.8)),41)
for f in range(2387,2433):
 t=ramp(f,2386,2434)
 view(48,f,(-5-4*t,69+4*t,19+4*t),(-28,54,.52),32)
angles={}
for f in range(2410,2433):
 s.frame_set(f);angles[f]={x:O[x].rotation_euler.copy()for x in ('少年 · 落点','锤头主控','锤柄主控')}
for f in range(2410,2433):
 v=samples[f];p=V(v['p']);turn=1.86*ramp(f,2411,2431)
 rot=Matrix.Rotation(turn,3,'Z')
 v['face']=list(rot@V(v['face']))
 for name,key in [('少年 · 落点','p'),('锤头主控','tip'),('锤柄主控','handle')]:
  ob=O[name];angle=angles[f][name]
  k(ob,f,'rotation_euler',(angle.x,angle.y,angle.z+turn))
  if key!='p':
   v[key]=list(p+rot@(V(v[key])-p));k(ob,f,'location',v[key])
 t=ramp(f,2410,2439)
 view(48,f,V(v['eye']).lerp(V((-24,72,7)),t),V(v['target']).lerp(V((-24,61,.6)),t),32)
for f in range(2433,2476):
 t=ramp(f,2432,2477)
 view(49,f,(-22+6*t,82-4*t,19-5*t),(-22.7+7*t,60-3*t,0),36)
s.frame_set(2859)
for ob in list(O['五符主控'].children):
 if ob.name.startswith('B.'):continue
 num=int(ob.name.split('.')[-1]) if '.' in ob.name else 0
 idx=(num if ob.name.startswith('灵符') else num//6)
 assert idx<=4
 loc=ob.location.copy();rot=ob.rotation_euler.copy()
 for f in [2858,*range(2859,2885)]:
  u=ramp(f,2858,2866)*(1-ramp(f,2877,2884))
  az=u*(idx-2)*.44
  k(ob,f,'location',Matrix.Rotation(az,3,'Z')@loc)
  k(ob,f,'rotation_euler',(rot.x,rot.y,rot.z+az))
for f in range(2859,2884):
 s.frame_set(f);t=O['灵符.002'].matrix_world.translation
 view(59,f,t+V((.04,.08,1.15)),t,61)
segment(59,2859,2883,2871)
actor=O['少年 · 落点'];steps=[O['Boot1'],O['Boot-1']];saved={}
for f in range(3505,3555):
 s.frame_set(f);saved[f]=(actor.matrix_world.to_3x3().inverted(),[x.location.copy() for x in steps])
for f,(inv,legs) in saved.items():
 v=samples[f];shift=[V((-.48,.37,0))*ramp(f,3514,3524)*(1-ramp(f,3537,3552)),V((-.23,.18,0))*ramp(f,3507,3515)*(1-ramp(f,3524,3534))]
 mean=(shift[0]+shift[1])*.5
 p=V(v['p'])+mean;v['p']=list(p);k(actor,f,'location',p)
 for j,boot in enumerate(steps):
  z=.115*math.sin(math.pi*(f-3537)/15) if j==0 and 3537<f<3552 else 0
  k(boot,f,'location',legs[j]+inv@(shift[j]-mean)+V((0,0,z)))
 t=ramp(f,3505,3519)*(1-ramp(f,3528,3546))
 view(71,f,V(v['eye'])+V((-.3,.24,.44))*t,V(v['target'])+V((-.52,.52,-.14))*t,v['lens'])
segment(71,3494,3597,3524)
guide=O['入口方砖·微光'];pulse=read(R/'pulse.json')
for f in range(3521,3525):pulse[f-1]=(.5+.5*math.cos((f-3354)*2*math.pi/28.8))
write('pulse.json',pulse)
for ob in [O['引路·玉.001'],O[sorted(q.name for q in guide.children if q.name.startswith('引路·缘'))[0]]]:
 nd=next(a for a in ob.active_material.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
 port=nd.inputs['Emission Strength']
 for i in range(3521,3526):
  port.default_value=2.8*pulse[i-1];port.keyframe_insert(data_path='default_value',frame=i)
for f,v in [(3524,0),(3525,-.16)]:k(guide,f,'location',(0,0,v))
s.frame_set(3524)
print('sole',[tuple(O['靴底.001'].matrix_world@V(p)) for p in O['靴底.001'].bound_box])
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(H/'full.blend'),compress=True)
for r in rows:r['sample']=r['samples'][r['mid']-r['a']]
m['layout']=sha(H/'full.blend');write('track.json',m)
frag=read(R/'fracture.json');frag['layout']=m['layout'];write('fracture.json',frag)
