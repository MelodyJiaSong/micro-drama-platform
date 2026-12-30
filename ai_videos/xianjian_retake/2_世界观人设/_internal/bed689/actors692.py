"""逐套复测片中要用的演员走位。采用复审图相同的体积，不更改源工程或输出动画。"""
from pathlib import Path
import sys, math, collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
import body691 as man
from through import *
work=Path(__file__).resolve().parent
def scenarios():
 result={}
 def travel(k,label,points,turn=True):
  seq=result.setdefault(k,[])
  h=3.6 if k in ('loft','bed','west','middle') else 0
  def place(u,v,t,s=0,kind='走位'):
   seq.append((label,kind,u,v,h,t,s))
  prev=None
  for p,q in zip(points,points[1:]):
   dx,dy=q[0]-p[0],q[1]-p[1];theta=math.atan2(dy,dx)
   length=math.hypot(dx,dy)
   if prev is not None:
    angle=math.atan2(math.sin(theta-prev),math.cos(theta-prev))
    n=math.ceil(abs(angle)/(.075*pi))
    for i in range(1,n): place(*p,prev+i*angle/n,kind='转角')
   prev=theta
   count=math.ceil(length/.072)
   for j in range(count+1):
    z=j/count;place(p[0]+z*dx,p[1]+z*dy,theta,0 if not j or j==count else .719*sin(.681*j))
  if turn:
   for j in range(24):place(*points[-1],prev+j*pi/12,kind='回身')
 through=routes()
 def fixed(k,name,turn=True):travel(k,name,[row[:2]for row in through[name]],turn)
 travel('inn','从正门直向对街',[(3.4,-10.91),(3.4,-13.684),(3.4,-19.033),(3.4,-24.363)])
 travel('inn','门至洗衣盆东侧',[(3.4,-13.681),(2.643,-16.877),(1.65,-20.81)])
 travel('inn','井边至老樟树',[(1.65,-20.81),(1.65,-22.196),(-.72,-22.196),(-3.85,-22.53)])
 travel('inn','井前至晾衣处',[(-.72,-22.196),(-.72,-23.987)])
 travel('inn','院中穿过巷口',[(-.72,-22.196),(-2.653,-22.633),(-2.612,-25.395),(-2.518,-29.739),(-2.547,-36.465),(-2.544,-39.631),(-7.751,-39.631)])
 travel('inn','西侧木桶至门石',[(-1.243,-18.738),(-.504,-17.942),(3.4,-14.128)])
 # Film extension. Always traverse the unobstructed branch and reverse it, as well as crossing from the inn.
 avenue=[(-2.547,-36.465),(-2.544,-39.631),(-4.051,-42.256),(-5.23,-50.554),(-6.671,-61.329)]
 travel('branch','沿原片小巷直穿横街',avenue)
 travel('branch','远院返身向客栈',list(reversed(avenue)))
 travel('branch','横街西行',[(-2.544,-39.631),(-15.113,-39.631)])
 travel('branch','过岔口向东',[(-15.113,-39.631),(-4.155,-39.91),(-1.648,-40.399),(5.226,-40.371)])
 travel('bed','门外进入卧房',[(7.75,-1.382),(7.75,.97),(7.75,3.862)])
 travel('bed','床边回望书案',[(7.75,3.862),(6.317,4.113)])
 travel('bed','走到书架间',[(7.75,3.502),(9.757,3.347),(10.25,3.27),(10.25,1.587),(10.25,.814)])
 travel('bed','案椅东侧',[(10.25,3.27),(11.648,3.36),(11.67,4.113)])
 travel('bed','停在矮格盘前',[(7.75,2.),(6.796,2.)])
 travel('store','穿过柴房格门',[(9.63,-2.412),(9.63,-.36),(9.63,2.691)])
 travel('store','到达第一步',[(9.63,2.691),(9.63,4.061),(9.905,5.188)])
 travel('store','避开灰方物至西侧陶坛',[(9.63,2.691),(8.687,2.691)])
 fixed('loft','回廊东端花盆');fixed('loft','回廊西尽头')
 fixed('loft','卧房出门至回廊西段',False)
 bridge=[(-8.454,-2.835),(-9.204,-2.835),(-9.204,-1.333),(-7.59,-1.071),(-7.59,.626),(-8.444,.626),(-8.444,1.968)]
 travel('loft','梯头经北廊入西间',bridge)
 travel('loft','西间端盘回梯头',list(reversed(bridge)))
 for k in ('west','middle','annex','lower'):fixed(k,'房间入口_'+k)
 # 一楼扩建区域，独立实测室内去返、衣袖和回身，未把相邻实机点当作室内尺寸。
 for card,points,chair in [
 ('lower',[(-13.239,-2.43),(-13.239,.01),(-12.839,.56),(-12.83,1.46),(-12.758,2.96),(-11.17,3.159),(-9.79,3.259)], [(-12.83,1.46),(-12.79,2.69),(-12.06,3.359),(-11.93,4.39)]),
 ('annex',[(-4.15,-1.48),(-4.15,-.191),(-3.419,.201),(-3.385,.69),(-3.152,1.52),(-3.152,2.971),(-4.168,3.244)], [(-4.168,3.244),(-5.963,3.221),(-6.01,4.361)])]:
  travel(card,'跨门绕桌至床前',points)
  travel(card,'床前沿桌回门外',list(reversed(points)))
  travel(card,'到柜前取物',chair)
 for a in ['大堂入口至梯脚','从梯脚依次到两扇格门','柜面绕到柜台后','门外绕桌东侧至第二席','北席西侧至堂门']:fixed('hall',a)
 for a in ['从柜前到厨房砖廊','厨房砖廊入内']:fixed('kitchen',a)
 return result
def evaluate(ver,k,cards):
 dr=work/ver;file=dr/(k+'_689.blend');bpy.ops.wm.open_mainfile(filepath=str(file))
 scene=bpy.context.scene; tree,names=world(scene,exterior=True);allscenes=scenarios()
 source=digest(file);layout=digest(dr/(k+'_layout.json'))
 for card in cards or allscenes:
  seq=allscenes[card];bad=[];support=[];trace=[];count=0;near={};footing=[]
  for i,(label,kind,x,y,z,t,s) in enumerate(seq):
   verts,faces,parts,colors=man.mannequin(x,y,z,t,0,s)
   # Rigid soles bridge narrow joints between planks. Sample at the centre
   # and +/- 4 mm on both axes, count exposed voids, do not flatten the sill.
   samples={-1:[],1:[]};edge={-1:[],1:[]};gaps=0
   left=V((-sin(t),cos(t),0))
   side=lambda q:1 if (q.x-x)*left.x+(q.y-y)*left.y>0 else -1
   for v in verts:
    if v.z>z+.071:continue
    low=v.z<z+.0001
    qside=side(v);top=[]
    for dx,dy in ((0,0),(.004,0),(-.004,0),(0,.004),(0,-.004)):
     a,no,idx,d=tree.ray_cast(V((v.x+dx,v.y+dy,z+.171)),V((0,0,-1)),.33)
     if idx is not None:top.append(a.z)
    if not top:support.append([i,'空',list(v)]);continue
    if low:
     samples[qside].append(max(top))
     if max(top)-min(top)>.029:gaps+=1
    else:
     # The boot upper reaches beyond the sole. Lift for the measured
     # threshold crossed by that leading rim before the toe lands on it.
     edge[qside].append(max(top))
   shoes=[]
   for sd in (-1,1):
    if not samples[sd]:support.append([i,'无鞋底',sd]);shoes.append(z);continue
    # Lift the leading toe over a threshold before the heel comes down.
    level=max(samples[sd]+edge[sd])
    if abs(level-z)>.081 or max(samples[sd])-min(samples[sd])>.078:support.append([i,'落差',sd,min(samples[sd]),level])
    shoes.append(level+.002)
   if abs(shoes[0]-shoes[1])>.078:support.append([i,'跨步差',shoes])
   h=sum(shoes)/2;footing.append([len(samples[-1]),len(samples[1]),*[round(f-z,6)for f in shoes],gaps])
   for q in verts:
    weight=min(1,max(0,(.921-(q.z-z))/.792))
    q.z+=h-z+((shoes[1] if side(q)==1 else shoes[0])-h)*weight
   actor=BVHTree.FromPolygons(verts,faces)
   touch=actor.overlap(tree)
   if touch:bad.append([i,label,round(x,3),round(y,3),sorted({parts[a]+'×'+names[b]for a,b in touch})])
   for q in verts[::17]:
    if q.z<z+.161:continue
    a,no,idx,d=tree.find_nearest(q,.196)
    if idx is not None and d<near.get(label,[1.])[0]:near[label]=[round(d,5),i,names[idx],list(q)]
   count+=len(verts)
   trace.append([label,kind,*[round(q,6)for q in (x,y,h,t,s)]])
  print(k,card,len(seq),'poses',len(bad),'contacts',len(support),'floor',support[:1],flush=True)
  for label in dict.fromkeys(q[1]for q in bad):
   issues=[e for e in bad if e[1]==label];print('CONTACT',card,label,len(issues),issues[0],issues[-1],flush=True)
  values=dict(site=k,space='yuhang.'+card,project=source,layout=layout,program=digest(Path(__file__)),prototype=digest(Path(man.__file__)),poses=len(seq),standing=1.77,shoulder=.55,samples=count,intersections=bad,ground=support,distances=near,trace=trace,boots=footing,limits='检验穿衣等身替身按指定路线行走、转身的离散姿态与脚底高度差，不证明连续动作安全、表演物理或演员真实尺寸。')
  save(dr/(k+'_actor_'+card+'.json'),values)
if __name__=='__main__':
 v,k,*cards=sys.argv[sys.argv.index('--')+1:];evaluate(v,k,cards)

