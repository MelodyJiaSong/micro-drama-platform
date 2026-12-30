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
if key.startswith('q'):
 lib=V/(key+'.py')
 env={'__file__':str(lib),'__name__':'dress'}
 exec(compile(lib.read_text('utf8'),str(lib),'exec'),env)
 s,_,_,_=env['opening']('inn');env['s']=s;s.frame_set(1)
 for face in list(s.objects):
  if face.get('portrait',''):env['shortcoat'](face,int(face['portrait']))
 gap=env['staging'](s)
 print('最大偏离',max(gap));assert max(gap)[0]<.0001
 inputs={'script':dig(lib)}
else:
 assert key=='master'
 d=V/'sets/inn/tailor/cinema';meta=read(d/'scene_binding.json')
 src=d/meta['file'];assert dig(src)==meta['digest']
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 s=bpy.context.scene
 inputs={'script':meta['binding']['source_script'],'project':dig(src)}
desc={'要酒':(1,72,1),'收袖':(774,927,1),'划线':(169,269,0),'推碗':(270,379,0),'接碗':(270,379,1),'垂手':(270,379,0),'倚桌':(270,379,1),'拍案':(774,927,0),'压手':(827,927,1)}
def child(obj,name):return next(ob for ob in obj.children if simple(ob)==name)
def camera(v):
 co=world_to_camera_view(s,s.camera,Vector(v));return [round(1920*co.x,2),round((1.-co.y)*1080,2),round(co.z,3)]
def p(o):return np.asarray(o.matrix_world.translation)
def v3(x):return np.round(x,7).tolist()
def handed(obj,k,j):
 b=next(o for o in s.objects if o.get('portrait','')==str(k)).parent.parent
 sh=sorted([o for o in b.children if o.type=='EMPTY'and simple(o)=='肩'],key=lambda c:-c.location.x)[j]
 elbow=child(sh,'肘');wrist=child(elbow,'掌根')
 tips=[o for o in obj.children if simple(o)=='指尖']
 assert len(tips)==5
 return [b,sh,elbow,wrist,obj,tips]
grips={}
for obj in s.objects:
 if obj.name.startswith('接触掌_'):
  _,who,tag=obj.name.split('_')
  grips[tag]=handed(obj,int(who),desc[tag][2])
assert set(grips)==set(desc)
cup=s.objects['渡口 · 推杯'];tipcup=s.objects['拍案 · 酒杯']
rad=np.array([.008,.0083,.0078,.007,.00957])
slurry={piece.name:np.asarray([v.co[:] for v in piece.data.vertices]) for _,_,el,wr,_,_ in grips.values()for piece in list(el.children)+list(wr.children)if piece.type=='MESH'}
coords={}
for f in [*range(1,73),*range(169,380),*range(774,928)]:
 s.frame_set(f)
 log={}
 for n,(lo,hi,j)in desc.items():
  if not lo<=f<=hi:continue
  body,sh,el,wr,place,pads=grips[n]
  assert place.scale.x>.98
  tips=np.array(list(map(p,pads)))
  line=p(sh);e=p(el);w=p(wr);g=p(place)
  center=np.asarray(body.matrix_world@Vector((0,0,.385)))
  seg=np.linspace(e,w,36)
  on_table=(seg[:,0]>=-2.84)&(seg[:,0]<=-1.16)&(seg[:,1]>=1.)&(seg[:,1]<=1.96)
  arm_clearance=(float((seg[on_table,2]-.82-np.linspace(.078,.047,36)[on_table]).min())if np.any(on_table)else None)
  closest=np.minimum(np.linalg.norm(tips[:,:2]-p(cup)[:2],axis=1),1.)
  radius=np.interp((tips[:,2]-.82),[0,.016,.022,.036,.051,.069,.074],[.032,.041,.044,.049,.058,.066,.067])
  delta=closest-radius-rad
  high=np.maximum(tips[:,2]-.894-rad,0.)
  mark=camera(tips[np.argmin(abs(delta)+high)] if n in ['推碗','接碗']else tips[0])
  log[n]=dict(wrist=v3(w),elbow=v3(e),tips=v3(tips),shoulder=v3(line),tip=mark,arm=arm_clearance,fit=float(np.linalg.norm(w-g)),body=float(np.linalg.norm(e[:2]-center[:2])),gap=v3(delta+high),bottom=v3(tips[:,2]-.82-rad))
  if n in ('拍案','压手','划线','推碗','接碗'):
   armskin=[o for o in el.children if o.type=='MESH']+[o for o in wr.children if simple(o)=='掌腕']
   sig=[]
   for piece in armskin:
    M=np.array(piece.matrix_world)
    pts=slurry[piece.name]@M[:3,:3].T+M[:3,3]
    table=(pts[:,0]>-2.84)&(pts[:,0]<-1.16)&(pts[:,1]>=1.)&(pts[:,1]<=1.96)
    if np.any(table):sig.append([float((pts[table,2]-.82).min()),piece.name])
   log[n]['sleeve_on_table']=min(sig,default=None)
   if n in ('拍案','压手')and f>=827:
    unit=place.matrix_world
    log[n]['sphere']=[(unit@Vector((u,dy,dz)))[:] for u,dy,dz in ((.036,0.,0.),(.052,0.,.001),(.078,0.,-.001),(.092,0.,-.004))]
 coords[f]=dict(hands=log,cup=p(cup).tolist(),shot=camera(p(cup)+[.0,.0,.049]),tilt=p(tipcup).tolist(),rim=camera(p(tipcup)+[0,0,.029]))
def test(name,a,b,field):
 return [coords[f]['hands'][name][field]for f in range(a,b+1)]
check={}
for n,(a,b,j)in desc.items():
 cv=lambda what:test(n,a,b,what)
 vis=np.asarray(cv('tip'));near=(vis[:,0]>=0)&(vis[:,0]<1920)&(vis[:,1]>=0)&(vis[:,1]<1080)&(vis[:,2]>0)
 vel=lambda what:np.linalg.norm(np.diff(cv(what),axis=0),axis=1)
 check[n]=dict(coverage=int(near.sum()),duration=b-a+1,wrist_mm=max(cv('fit'))*1000,min_torso_radius=min(cv('body')),forearm_limit=min((v for v in cv('arm')if v!=None),default=None),speed=float(24*vel('wrist').max()),elbow_speed=float(24*vel('elbow').max()))
 assert max(cv('fit'))<.0001
 print(n,check[n],flush=True)
print('桌面描线',np.round(np.array(test('划线',204,241,'bottom'))[:,0].min()*1000,2))
for name,start,end in [('推碗',286,322),('接碗',321,368)]:
 dist=np.array(test(name,start,end,'gap')).min(1)
 print(name,'与杯壁 mm 范围',np.round([min(dist)*1000,max(dist)*1000],2),flush=True)
 if max(abs(dist))>.012:print('重排杯壁')
for f in (776,845,855,910):
 print(f,[(k,v['tip'])for k,v in coords[f]['hands'].items()])
for n in ('拍案','压手','划线','推碗','接碗'):
 a,b,j=desc[n]
 where=[(coords[x]['hands'][n]['sleeve_on_table'],x)for x in range(a,b+1)]
 where=[z for z in where if z[0]!=None]
 if where:
  first=min(where)
  print(n,'最小袖口净空 毫米',round(first[0][0]*1000,3),first[0][1],first[1])
  check[n]['surface_min_mm']=first[0][0]*1000
  check[n]['object_and_frame']=first[0][1],first[1]
 if n in ('划线','接碗','推碗','拍案','压手'):
  a,b={'划线':(203,240),'推碗':(295,325),'接碗':(316,330),'拍案':(776,789),'压手':(844,855)}[n]
  print(n,'画面纵坐标',min(x[1]for x in test(n,a,b,'tip')),max(x[1]for x in test(n,a,b,'tip')))
# Depth test the five pads against actual parametric volumes in the underhand.
shell=grips['拍案'][4]
values=[]
for f in range(846,926,4):
 s.frame_set(f)
 gap=[]
 for o in shell.children:
  if simple(o)not in ('掌背','掌心'):continue
  M=np.asarray(o.matrix_world.inverted_safe())
  p=np.array(coords[f]['hands']['压手']['tips'])@M[:3,:3].T+M[:3,3]
  d=np.array([[.058,.043,.023] if simple(o)=='掌背'else [.044,.037,.017]])
  gap.append((np.linalg.norm(p/d,axis=1)-1)*.023-rad)
 values.append([f,float(np.array(gap).min())])
print('覆掌估测 mm',[round(min(x[1]for x in values)*1000,3),round(max(x[1]for x in values)*1000,3)])
check['压手']['between_hands']=values
save(V/'qc/compares/guest'/('接触分析-'+key+'.json'),dict(source=inputs,program=dig(Path(__file__)),description='m与秒。杯壁采用外轮廓分段半径，指尖采用椭球短半轴。视域统计不作遮挡证明。',checks=check,frames=coords))
