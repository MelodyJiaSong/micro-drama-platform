from pathlib import Path
import bpy,math,json,numpy as np,hashlib,bmesh,random
from mathutils import Vector as V, Euler
s=bpy.context.scene;obs=bpy.data.objects;H=Path(__file__).resolve().parent
old=H.parent/'lotus_guanyin121'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=json.loads((old/'track.json').read_bytes())
assert meta['layout']==sha(Path(bpy.data.filepath))
meta['prior']=meta['layout']
s.frame_set(1);s.timeline_markers.clear()
control,cine,geo=[next(c for c in s.collection.children if c.name.startswith(f'0{i} •'))for i in range(3)]
keep=[];delete=[];custom={};framemap=[]
ranges=[(1,2152),(2215,3268),(3370,3494),(3727,4542)]
for a,b in ranges:framemap.extend(range(a,b+1))
index={oldf:i for i,oldf in enumerate(framemap,1)}
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def push(o,fr,loc=None,rot=None,scale=None):
 for k,v in [('location',loc),('rotation_euler',rot),('scale',scale)]:
  if v is None:continue
  for i,x in enumerate(v):custom.setdefault((o.name,k,i),{})[fr]=x
def floats(a):return [round(float(x),7)for x in a]
def point(v):return V(tuple(v))
def angle(row,q,eye,tgt,mm):
 cam=obs[row['camera']];cam.data.lens=mm
 push(cam,q['fr'],eye,(tgt-eye).to_track_quat('-Z','Y').to_euler())
 q.update(eye=floats(eye),target=floats(tgt),lens=mm)
for row in meta['shots']:
 n=row['n'];cam=obs[row['camera']]
 samples=[q for q in row['samples'] if q['fr']in index]
 if not samples:delete.append(cam);continue
 oldMid=row['mid']
 for q in samples:
  f=q['fr'];fr=q['fr']=index[f]
  if f>=3214:q['tip']=q['handle']=None
  if n==72:
   u=(f-3240)/28
   tgt=V((23.028,63.339,.185-.071*u));eye=tgt+V((-1.49,-1.83,2.18))*(1-.17*u)
   angle(row,q,eye,tgt,52)
  if n in (76,83):
   u=(fr-3282)/103
   p=V((7.302372+9.52*(1-u),-7.302372-1.83*(1-u)**2+1.35*math.sin(math.pi*u),-.056591-.013*math.sin(math.pi*u*3)))
   theta=math.atan2(p.x,-p.y);face=V((-math.sin(theta),math.cos(theta),0));side=V((math.cos(theta),math.sin(theta),0))
   push(obs['少年 · 落点'],fr,p,(0,0,theta))
   push(obs['渡叶·主控制'],fr,p)
   q.update(p=floats(p),face=floats(face)[:2],raft=floats(p))
   if n==76:
    # Distant glimpse beyond the shoulder; the lift and ring are not yet active.
    eye=p-3.61*face+.79*side+V((0,0,2.17+.18*u))
    tgt=p+6.7*face+V((0,0,.54))
    angle(row,q,eye,tgt,43)
   else:
    v=(fr-3332)/52
    eye=p+.34*side+V((0,0,2.95+1.26*v))
    angle(row,q,eye,V((0.,0.,.12)),51)
  if n==86:
   v=(f-3889)/103
   ease=smooth((v-.37)/.63);p=V(q['p'])
   eye=V(q['eye']);tgt=V(q['target'])
   eye=(p+V((-1.58,1.84,1.22))).lerp(eye,ease)
   tgt=(p*.75+V((0.,0.,.28))).lerp(tgt,ease)
   angle(row,q,eye,tgt,46)
 row.update(a=samples[0]['fr'],b=samples[-1]['fr'],samples=samples)
 row.update(start=row['a']-1,stop=row['b'])
 row['mid']={71:3150,72:3192,75:3238,76:3319,83:3354,86:3524}.get(n,index.get(oldMid,(row['a']+row['b'])//2))
 row['sample']=samples[row['mid']-row['a']].copy()
 s.timeline_markers.new(row['key'],frame=row['a']).camera=cam
 keep.append(row)
assert len(keep)==80 and len(framemap)==4147
# Remove only the inscription at the white statue. The peach-path sign is a different object.
for name in ['玉座铭板','B.玉座铭板','铭板框','铭板框.001','石刻字','石刻字.001']:
 if name in obs:delete.append(obs[name])
meta['duals']=[r for r in meta['duals']if r[1]!='玉座铭板']
bpy.data.batch_remove(ids=delete)
meta['shots']=keep;meta['frames']=s.frame_end=len(framemap)
s.name='荷叶水阵 122 · 循光踏阵'
for o in s.objects:
 if not o.animation_data or not o.animation_data.action:continue
 for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  ks=fc.keyframe_points
  if not len(ks):continue
  arr=np.empty(len(ks)*2,np.float32);ks.foreach_get('co',arr)
  times,values=arr.reshape(-1,2).T
  changed=custom.get((o.name,fc.data_path,fc.array_index),{})
  if o.name in ('锤头主控','锤柄主控')and fc.data_path=='scale':
   changed={3151:fc.evaluate(3213),3152:.000001}
  tt=np.union1d(times,[a for r in ranges for a in r]+[framemap[f-1]for f in changed])
  tt=np.array([i for i in tt if i in index],dtype='i')
  x=np.array([index[int(i)]for i in tt]);y=np.interp(tt,times,values)
  if len(changed):
   for i,j in enumerate(x):
    if j in changed:y[i]=changed[j]
  if o.name in ('锤头主控','锤柄主控') and fc.data_path=='scale':y[x>=3152]=.000001
  ks.clear();ks.add(len(x));ks.foreach_set('co',np.stack((x,y),axis=1).astype('f').ravel())
  for k in ks:k.interpolation='LINEAR'
  fc.update()
custom.clear()
s.frame_set(3151);bpy.context.view_layer.update()
def new(n,data,group,parent=None,p=(0,0,0)):
 o=obs.new(n,data);group.objects.link(o);o.parent=parent;o.location=p;return o
def material(n,col,emit=0):
 mm=bpy.data.materials.get(n)
 if not mm:
  mm=bpy.data.materials.new(n);mm.use_nodes=True
  rgb=tuple((k/255.)**2.2 for k in bytes.fromhex(col))+(1,)
  mm.diffuse_color=rgb;pr=mm.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=rgb
  pr.inputs['Roughness'].default_value=.52
  if emit:pr.inputs['Emission Color'].default_value=rgb;pr.inputs['Emission Strength'].default_value=emit
 return mm
def mesh(n,par,dims,loc,mat,which=cine,chip=False):
 m=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.)
 for v in bm.verts:
  for i in range(3):v.co[i]*=dims[i]*(rng.uniform(.35,1.24)if chip else 1.)
 if chip:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(dims)*.12,segments=1,affect='EDGES')
 bm.to_mesh(m);bm.free()
 o=new(n,m,which,par,loc);o.color=mat.diffuse_color;m.materials.append(mat)
 return o
def record(o,k,f,v):
 setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def scale(o,f,v):record(o,'scale',f,(v,v,v))
def linear(o):
 for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  for key in fc.keyframe_points:key.interpolation='LINEAR'
rng=random.Random(7122)
steel=material('锤裂·乌铁','47505C');rim=material('锤裂·铜边','C98F44');timber=material('锤裂·栗木','8A4F2D')
black=material('锤裂·断口','1D2633')
gMetal=material('B.铁碎','BB3A35');gWood=material('B.柄碎','8B4829')
whole=obs['锤头主控'].matrix_world.copy();hilt=obs['锤柄主控'].matrix_world.copy()
bits=[]
def chip(kind,anchor,ori,dims,mat,ix):
 root=new(kind+str(ix),None,control)
 a=mesh('碎片·'+kind,root,dims,(0,0,0),mat,cine,True)
 b=mesh('B.碎片·'+kind,root,dims,(0,0,0),gWood if kind=='木屑' else gMetal,geo,True)
 meta['duals'].append([root.name,a.name,b.name])
 scale(root,3151,.000001);scale(root,3152,1)
 # Ballistic motion, followed by small bounces with energy loss, then rest on the plinth.
 v=V((rng.uniform(-1.35,1.18),rng.uniform(-1.74,.41),rng.uniform(-.84,1.48)))
 spin=V([rng.uniform(-12.,12.)for _ in range(3)])
 if kind=='木屑':v*=.73
 p=anchor.copy();ang=V(ori);touch=False
 h=min(dims)*.47
 final=V((0,0,rng.uniform(-math.pi,math.pi)))
 if dims.index(min(dims))==0:final.y=math.pi/2
 if dims.index(min(dims))==1:final.x=math.pi/2
 rest=None
 for f in range(3152,3194):
  if f>3152:
   for _ in range(4):
    v.z-=9.81/96;p+=v/96;ang+=spin/96
    if p.z<h:
     p.z=h;v.z=abs(v.z)*.23;v.x*=.62;v.y*=.62;spin*=.45
     if rest is None:
      rest=f
      for j in range(3):final[j]+=round((ang[j]-final[j])/(2*math.pi))*2*math.pi
  if rest is not None:ang=ang.lerp(final,min(1,(f-rest)/6))
  record(root,'location',f,p);record(root,'rotation_euler',f,ang)
 linear(root)
 bits.append((root.name,list(p),rest))
for i in range(3):
 for j in range(2):
  for k in range(2):
   ix=i*4+j*2+k
   chip('锤首碎铁',whole@V(((i-1)*.092,(j-.5)*.076,(k-.5)*.068)),whole.to_euler(),(.095,.077,.069),black if ix%3==2 else steel,ix)
for i in range(8):
 chip('铜箍残片',whole@V(((-1 if i<4 else 1)*.086,.082*math.cos(i*1.57),.076*math.sin(i*1.57))),whole.to_euler(),(.021,.037,.07),rim,i)
for i in range(8):
 chip('木屑',hilt@V((0,0,(i+.5)/8)),hilt.to_euler(),(.025,.037,.075),timber,i)
assert all(v is not None for _,__,v in bits)
# The marker is visible when approaching. The larger circuit and lifting columns remain tied to the existing footstep.
gold=material('引路·内光','FFE299',3.8)
turq=material('引路·青玉','6FC9AB',1.12)
gGuide=material('B.引路','55E7DD')
guide=new('入口方砖·微光',None,control)
for f,x in [(1,.000001),(3255,.000001),(3272,1),(3523,1),(3529,.000001),(4147,.000001)]:scale(guide,f,x)
for i in [-1,1]:
 for j in [-1,1]:
  x=i*.7;y=j*.7
  a=mesh('引路·玉',guide,(1.306,1.306,.003),(x,y,.0346),turq)
  b=mesh('B.引路方砖',guide,(1.31,1.31,.004),(x,y,.0346),gGuide,geo)
  meta['duals'].append([guide.name,a.name,b.name])
  for d in [-1,1]:
   mesh('引路·缘',guide,(1.32,.047,.008),(x,y+d*.652,.037),gold)
   mesh('引路·缘',guide,(.047,1.32,.008),(x+d*.652,y,.037),gold)
linear(guide)
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
path=H/'full.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
meta['layout']=sha(path)
(H/'track.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
(H/'fracture.json').write_text(json.dumps(dict(layout=meta['layout'],bits=bits,impact=3150,split=3152,glow=3272,step=3524),ensure_ascii=False,indent=1),'utf8')
print('DONE',len(keep),s.frame_end,len(bits),bits[:1],flush=True)

