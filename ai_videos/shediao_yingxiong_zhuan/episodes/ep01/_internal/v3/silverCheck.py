"""按正式保存的场景回验郭家两段表演，接触点、指垫和形变范围分开记录。"""
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import dig,read,save,simple
source=V/'sets/guo/tailor/cinema'
signature=read(source/'scene_binding.json')
file=source/signature['file'];assert dig(file)==signature['digest']
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
s=bpy.context.scene
s.frame_set(1)
faces={int(o['portrait']):o for o in s.objects if o.get('portrait','')}
assert s.frame_end==529 and s.render.fps==24
def child(x,key):return next(y for y in x.children if simple(y)==key)
def mm(n):return round(float(n)*1000.,5)
def xyz(o):return o.matrix_world.translation
def around(o,v):return o.matrix_world@Vector(v)
def dist(a,b):return mm((a-b).length)
arm={}
for k,obj in faces.items():
 for j,sh in enumerate(sorted([a for a in obj.parent.parent.children if simple(a)=='肩' and a.type=='EMPTY'],key=lambda o:-o.location.x)):
  e=child(sh,'肘');w=child(e,'掌根')
  arm[k,j]=sh,e,w
tea=s.objects['护碗 · 热茶']
body=child(tea,'釉陶杯')
hands={(k,j):s.objects['接触掌_%02d_%s'%(k,n)]for k,g in [(5,('留客','指腹')),(2,('进门','拂帘')),(6,('递茶·左','递茶·右'))]for j,n in enumerate(g)}
grips=[o for o in s.objects if o.type=='EMPTY' and (o.name.startswith('带回家的短剑')or o.name.startswith('绿鞘短剑'))]
g=[]
def near_mesh(o):
 return np.array([p.co[:]for p in o.data.vertices])
pads=[[x for x in hands[6,j].children if simple(x)in ('指尖','指节','掌心','掌背','掌垫')]for j in (0,1)]
pre={o:near_mesh(o)for c in pads for o in c}
def axisgap(f,j):
 # Signed distance to the cup exterior. Lipped edge is 1 mm thick.
 probe=[]
 for o in pads[j]:
  W=np.asarray(tea.matrix_world.inverted_safe()@o.matrix_world)
  p=pre[o]@W[:3,:3].T+W[:3,3];r=np.linalg.norm(p[:,:2],axis=1);z=p[:,2]
  roof=np.interp(z,[0,.003,.009,.019,.051,.069,.073,.074],[.032,.035,.034,.044,.058,.066,.067,.065])
  delta=np.where(z<=0,np.hypot(np.maximum(0,r-.032),z),np.where(z>.074,np.hypot(r-.065,z-.074),r-roof))
  probe.append([mm(delta.min()),o.name])
 return min(probe)
for f in range(1,530):
 s.frame_set(f);rec={'frame':f,'wrists':{},'props':{}}
 if f<315:
  for (k,j),hand in hands.items():
   if k==2 and f<205:continue
   w=arm[k,j][-1]
   rec['wrists'][str(k)+str(j)]=dist(xyz(w),xyz(hand))
  a=rec['props']
  a['cup']=[mm(x)for x in xyz(tea)]
  a['bottomZ']=mm(min(around(body,v.co).z for v in body.data.vertices))
  for j in range(2):
   a['pad'+str(j)]=axisgap(f,j)
   a['grip'+str(j)]=dist(around(tea,(.11,(2*j-1)*.086,.047)),xyz(hands[6,j]))
 else:
  sid='c25'if f<=420 else'c26'
  visible=[o for o in grips if o.matrix_world.to_scale().x>.1]
  assert len(visible)==1,(f,[o.name for o in visible])
  sword=visible[0]
  rec['sword']=sword.name
  for k,j,r,sleeve in [(2,0,.032,.121),(5,1,.028,-.026)]:
   hand=s.objects['接触掌_%02d_%s_%d'%(k,sid,j)]
   w=arm[k,j][-1]
   rec['wrists'][str(k)+str(j)]=dist(xyz(w),around(hand,((1-2*j)*.002,r+.065,.008)))
   rec['props']['hilt'+str(k)]=dist(xyz(hand),around(sword,(0,0,sleeve)))
  rec['props']['axis']=[mm(v)for v in xyz(sword)]
 g.append(rec)
 if f%120==0:print(f,flush=True)
def maximum(a):return max((v,i+1)for i,v in enumerate(a))
a=[q['props']for q in g]
report={'wrist':max((v,q['frame'],k)for q in g for k,v in q['wrists'].items()),
 'cup':max((a[f]['grip'+str(j)],f+1,j)for j in range(2)for f in range(249)),
 'touch':min((a[f]['pad'+str(j)],f+1,j)for j in range(2)for f in range(314)),
 'sword':max((a[f]['hilt'+str(k)],f+1,k)for k in (2,5)for f in range(314,529)),
 'rest':maximum([abs(q['bottomZ']-660.)for q in a[248:314]]),
 'swordSeam':round(float(np.linalg.norm(np.subtract(a[420]['axis'],a[419]['axis']))),5)}
print('毫米',report,flush=True)
out=V/'qc/compares/guo/郭家接触记录.json'
save(out,dict(source=dig(file),check=dig(Path(__file__)),note='单位毫米。逐帧检查腕连接点、夹碗掌位到第249帧、杯底落位与两段剑握点。指垫取手部基础网格与杯壁旋转包络的径向差，负值表示相交。交剑按掌心中心验，未验每根手指表皮。',limits=report,frames=g))
