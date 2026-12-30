"""第一集手部表演复核。只读 .blend，计算骨架、接触近似和投影，保留可逐帧反查的测量值。"""
import bpy,sys,math
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
from mathutils import Vector
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import dig,read,save,simple
key=sys.argv[sys.argv.index('--')+1]
if key.startswith('s'):
 lib=V/(key+'.py')
 env={'__file__':str(lib),'__name__':'dress'}
 exec(compile(lib.read_text('utf8'),str(lib),'exec'),env)
 s,_,_,record=env['opening']('shed');env['s']=s;s.frame_set(1)
 for face in list(s.objects):
  if face.get('portrait',''):env['shortcoat'](face,int(face['portrait']))
 env['animateSpeech'](s,record,[6,8]);gap=env['shed_act'](s)
 assert max(gap)[0]<.0001
 inputs={'script':dig(lib)}
else:
 assert key=='master'
 d=V/'sets/shed/tailor/cinema';meta=read(d/'scene_binding.json')
 src=d/meta['file'];assert dig(src)==meta['digest']
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 s=bpy.context.scene
 inputs={'script':meta['binding']['source_script'],'project':dig(src)}

def child(obj,name):return next(ob for ob in obj.children if simple(ob)==name)
def p(o):return np.asarray(o.matrix_world.translation)
def v3(x):return np.round(x,7).tolist()
def vertex(x,f):
 ob=x.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return np.array(ob.matrix_world@ob.data.vertices[f].co)
def mm(x):return round(float(x)*1000,4)
faces={int(o['portrait']):o for o in s.objects if o.get('portrait','')}
cup=s.objects['一碗鸡汤']
A={}
s.frame_set(1)
Sl={}
for k,j,n in [(8,0,'接汤'),(8,1,'伤手'),(6,0,'托底'),(6,1,'扶沿')]:
 b=faces[k].parent.parent
 sh=sorted([o for o in b.children if o.type=='EMPTY'and simple(o)=='肩'],key=lambda c:-c.location.x)[j]
 el=child(sh,'肘');wr=child(el,'掌根')
 hand=s.objects['接触掌_%02d_%s'%(k,n)]
 tips=sorted([o for o in hand.children if simple(o)in ('指尖','拇指尖')],key=lambda o:int(o.get('digit',4)if simple(o)!='拇指尖'else 4))
 assert len(tips)==5
 sleeve=[o for o in el.children if o.type=='MESH']+[o for o in wr.children if simple(o)=='掌腕']+[o for o in sh.children if simple(o)in ('夹衫','大袖','上臂','袖身','上袖','小袖')and o.type=='MESH']
 for piece in sleeve:Sl[piece.name]=np.array([v.co[:] for v in piece.data.vertices])
 A[n]=(k,j,sh,el,wr,hand,tips,sleeve)
log=[]
limits=[0,.002,.009,.012,.027,.053,.075,.087,.089,.09]
radii=[.043,.045,.045,.049,.066,.086,.099,.104,.103,.100]
angle=np.linspace(0,math.tau,361)
rim=np.column_stack([.101*np.cos(angle),.101*np.sin(angle),np.full(361,.089)])
def bowlGap(arr):
 z=arr[:,2]
 r=np.linalg.norm(arr[:,:2],axis=-1)
 rr=np.interp(z,limits,radii)
 return np.where(z>.089,np.hypot(z-.089,r-.101),np.where(z<.0,np.hypot(z,r-.043),(r-rr)/np.sqrt(1+(np.diff(radii)/np.diff(limits))[np.clip(np.searchsorted(limits,z)-1,0,len(limits)-2)]**2)))
def near(a,b):return np.linalg.norm(a[:,None,:]-b[None,:,:],axis=-1)
def apply(obj,pts):
 M=np.array(obj.matrix_world)
 return pts@M[:3,:3].T+M[:3,3]
for f in range(1,452):
 s.frame_set(f)
 W=np.array(cup.matrix_world.inverted_safe())
 def local(x):return x@W[:3,:3].T+W[:3,3]
 lip=vertex(faces[8],3082);chin=vertex(faces[6],3082)
 rim8=near(local(np.array([lip])),rim)[0]
 rec={'f':f,'gap':mm(rim8.min()),'lip':v3(lip),'diff':v3(local(lip)-rim[np.argmin(rim8)]),'cup':v3(p(cup))}
 fingers={}
 for n,(k,j,sh,el,wr,hand,tips,sleeve)in A.items():
  quiet=297<=f<=383

  points=np.array([p(tip)for tip in tips])
  fingers[n]=points
  dims=np.array([.00730]*4+[.00968])
  verts=local(points)
  dl=bowlGap(verts)-dims
  worst=[]
  for o in sleeve:
   pts=apply(o,Sl[o.name])
   take=(np.abs(pts[:,0])<.36)&(np.abs(pts[:,1]-.06)<.589)
   if np.any(take):worst.append([mm(pts[take,2].min()-.728),o.name])
  item={'wrist':mm(np.linalg.norm(p(wr)-p(hand))),'scale':round(hand.scale.x,4),'arm':v3(p(el)),'goal':v3(p(wr)),'pad':[mm(d)for d in dl],'table':min(worst,default=None),'lip_dist':mm(np.min(np.linalg.norm(points-(lip if k==8 else chin),axis=1)-dims))}
  if n=='扶沿' and quiet:item['quiet']=mm(np.linalg.norm(points[0]-chin)-.008)
  if f<=226 or f in (332,349,402):
   dg=bpy.context.evaluated_depsgraph_get()
   def meshgap(piece):
    o=piece.evaluated_get(dg)
    vv=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',vv.ravel())
    return [mm(bowlGap(local(apply(o,vv))).min()),o.name]
   item['mesh']=sorted([meshgap(o)for o in hand.children if o.type=='MESH'])[:5]
  if f==342 and n=='扶沿':
   dg=bpy.context.evaluated_depsgraph_get()
   cam=s.camera;M=cam.matrix_world.copy()
   # Locate each visible finger by shooting through its pixels.
   pmat=cam.calc_matrix_camera(dg,x=1228,y=691)
   raycast=[]
   for x,y in [(650,469),(629,557),(712,576),(738,563),(671,619),(680,529),(665,552),(711,615)]:
    point=M@ (pmat.inverted_safe()@Vector((2*x/1228.-1.,1.-2*y/691,0.)))
    v=(point-M.translation).normalized()
    success,hit,normal,idx,ob,mm0=s.ray_cast(dg,M.translation,v)
    raycast.append([x,y,ob.name,ob.parent.name if ob.parent else '',v3(hand.matrix_world.inverted()@hit)])
   print('指端',raycast,flush=True)
   rec['射线']=raycast
  rec[n]=item
 for a,b in (('扶沿','接汤'),('托底','伤手'),('托底','扶沿'),('接汤','伤手')):
  if a in fingers and b in fingers:rec[a+b]=mm((near(fingers[a],fingers[b])-dims[:,None]-dims[None,:]).min())
 log.append(rec)
 if f%100==0:print('采样',f,flush=True)
out=V/'qc/compares/shelter'/('扶碗实测-'+key+'.json')
save(out,dict(source=inputs,test=dig(Path(__file__)),note='毫米。腕点、袖料网格、指垫距陶碗外壁近似、口唇顶点距碗沿环；不含布料模拟。',frames=log))
for n in A:
 items=[(r['f'],r[n])for r in log if n in r]
 print(n,'网格',min((q['mesh'][0],f)for f,q in items if 'mesh'in q),'腕缝',max((q['wrist'],f)for f,q in items),'袖口',min(((q['table'],f)for f,q in items if q['table']),default=None),'贴唇',min((q['lip_dist'],f)for f,q in items),'缩放',min(q['scale']for _,q in items),'指垫',items[min(129,len(items)-1)][1]['pad'])
for n in ('扶沿接汤','托底伤手','托底扶沿','接汤伤手','gap'):
 print(n,min((r[n],r['f'])for r in log if n in r))
for t in (127,130,142,147):print('偏差',t,log[t-1]['diff'])
