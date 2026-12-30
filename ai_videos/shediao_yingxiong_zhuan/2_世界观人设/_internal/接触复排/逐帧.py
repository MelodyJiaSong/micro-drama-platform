import bpy,json,sys,math,hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent
root=base.parents[2]
skills=json.loads((base.parent/'skills.json').read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bvh(ob):
 return BVHTree.FromPolygons([v.co for v in ob.data.vertices],[p.vertices[:]for p in ob.data.polygons])
def gap(ob,b,p):
 v=ob.matrix_world.inverted()@p
 q,n,i,d=b.find_nearest(v)
 return d if n.dot(v-q)>=0 else -d
def q(x):return round(float(x),6)
def snap(bones,fns):
 return np.array([list(row) for name in fns for row in bones[name].matrix],dtype='f').round(5).tobytes()
def path(row):return base/(row['id']+'.blend')
def run(row):
 p=path(row);k=row['id']
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 obs=bpy.data.objects;rig=obs['动作骨架'];a=rig.animation_data.action;s=bpy.context.scene
 assert a.name.startswith(k+'_'+row['person']+'_') and a['角色编号']==row['key'] and a.asset_data
 assert s.frame_start==1 and s.frame_end>20 and s.render.fps==24
 active=sorted(o.name for o in obs if o.type=='MESH' and o.parent==rig and not o.hide_viewport and not o.hide_render)
 fns=sorted(rig.pose.bones.keys())
 arms=['palm.L','palm.R','foot.L','foot.R','head']
 typ=row['tool'];double=typ in ['枪','旗','担','桨','杖']
 grip=['.R','.L'] if double else ['.L'] if typ in ['左剑','弓','左绳'] else ['.R'] if typ in ['棒','鞭','剑','刀']else []
 if grip:
  assert typ in active
  ob=obs[typ]
  tree=bvh(ob)
 points=[];mats=hashlib.sha256();poses=[];rod=[];axis=[];skin=[];gaplist=[];detail={};data={};raw=[];feet=[];flex=[];head=[];tassel=[]
 if k=='k149': bamboo=obs['夺杖·竹棒'];bt=bvh(bamboo)
 if k=='k076':
  proxies=[(ob,bvh(ob))for ob in [obs['受术者·背部'],obs['肩位']]]
 if k=='k001':
  avoid=obs['道人·避让胸位'];av=bvh(avoid)
 for f in range(1,s.frame_end+1):
  s.frame_set(f)
  b=rig.pose.bones
  pts=[[round(x,5)for x in b[t].head]for t in arms];points.append(pts)
  mats.update(snap(b,fns))
  for sn in active:
   if obs[sn].parent_bone in ['grip.R','grip.L','飞剑','弦上','弦下','箭','受术','避让','缨','弧杖'] or sn.startswith(('rod','铁菱')):
    mats.update(np.asarray(obs[sn].matrix_world,dtype='f').round(5).tobytes())
  raw.append([b[t].tail[:]for t in ['index2.R','index2.L','middle2.R','little2.R','thumb2.L','thumb2.R']])
  poses.append([b[t].head[:]for t in arms+['fore.L','fore.R','shin.L','shin.R']])
  for suf in ['.L','.R']:
   for x,y in [('arm','fore'),('fore','palm'),('thigh','shin'),('shin','foot')]:gaplist.append((b[x+suf].tail-b[y+suf].head).length)
   for name in ['thumb','index','middle','ring','little']:
    for j in (0,1):gaplist.append((b[name+str(j)+suf].tail-b[name+str(j+1)+suf].head).length)
   feet.append(b['foot'+suf].head.z)
  for suf in grip:
   center=b['grip'+suf].head
   inv=ob.matrix_world.inverted()
   loc=inv@center
   axis.append(math.hypot(loc.x,loc.z));rod.append(loc.y)
   # 对三个指节中点的实际指骨套筒取样。局部 BVH 直接来自保存的兵器网格。
   for name in ['thumb','index','middle','ring','little']:
    ds=[]
    for j in range(3):
     finger=obs[name+str(j)+suf];T=inv@finger.matrix_world
     for t in range(0,12,2):
      v=T@finger.data.vertices[12+t].co
      v+=T.to_3x3()@V((0,.015,0))
      hit,n,_,dist=tree.find_nearest(v)
      ds.append(dist if (v-hit).dot(n)>=0 else -dist)
    skin.append(min(ds))
  if typ in ['鞭','左绳']:
   flex.append((b['flex0'].head-ob.matrix_world@V((0,1.17*.22 if typ=='鞭' else 1.36*.22,0))).length)
  if k=='k001':
   tip=ob.matrix_world@V((0,1.64,0))
   head.append((f,tip[:],gap(avoid,av,tip)))
   tassel.append((b['缨'].head-ob.matrix_world@V((0,1.37,0))).length)
  if k=='k076':
   tip=obs['index2.R'].matrix_world@V((0,.036,0))
   ds=[gap(o,T,tip)for o,T in proxies]
   head.append((f,tip[:],min(ds)))
  if k=='k077'and 24<=f<=33:
   detail[str(f)]=q((obs['middle2.R'].matrix_world@V((0,.036,0))-b['飞剑'].head).length)
  if k=='k091'and f<34:
   detail[str(f)]=q((b['grip.R'].head-b['弦上'].head).length)
  if k in ('k057','k081'):
   detail[str(f)]=[q((b['grip.R'].head-b['rod0'].head).length),q((b['grip.L'].head-b['rod8'].tail).length)]
  if k=='k149':detail[str(f)]=[q(gap(bamboo,bt,b['foot.L'].head+(b['foot.L'].tail-b['foot.L'].head).normalized()*.099-V((0,0,.061)))),q((b['grip.L'].head-b['弧杖'].head).length)]
  if k=='k068':detail[str(f)]=q((b['thumb2.R'].tail-b['index2.R'].tail).length)
 if head:detail={'points':head,'min':q(min(v[2]for v in head)),'tassel':q(max(tassel or [0]))}
 def step(p):
  ar=np.linalg.norm(np.diff(p,axis=0),axis=2)
  return [q(ar.max()),int(ar.max(axis=1).argmax()+2)]
 assert np.isfinite(np.array(poses)).all()and np.isfinite(np.array(raw)).all()
 cp=np.asarray(poses)
 shape=np.array([np.interp(np.linspace(0,len(cp)-1,32),np.arange(len(cp)),v) for v in cp.reshape(len(cp),-1).T]).T.round(5)
 data=dict(markers=[(m.name,m.frame)for m in s.timeline_markers],cameras={c.name:[c.location[:],c.rotation_euler[:],c.data.ortho_scale]for c in obs if c.type=='CAMERA'},id=k,hash=sha(p),action=a.name,frames=s.frame_end,poses=len(set(map(str,points))),max_gap=q(max(gaplist)),floor=q(min(feet)),trajectory=hashlib.sha256(str(points).encode()).hexdigest(),full=mats.hexdigest(),bone_count=len(fns),visible=active,grip=grip,grip_axis=q(max(axis or [0])),finger_range=[q(min(skin)),q(max(skin))]if skin else None,rod_extents=[q(min(rod)),q(max(rod))]if rod else None,flex_gap=q(max(flex))if flex else None,limb_step=step(poses),main_step=step(points),finger_step=step(raw),detail=detail)
 np.save(base/(k+'.npy'),shape)
 (base/(k+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
 print('读回',k,data['grip_axis'],data['finger_range'],data['finger_step'],flush=True)
if __name__=='__main__':
 keys=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
 for r in skills:
  if not keys or r['id']in keys:run(r)
