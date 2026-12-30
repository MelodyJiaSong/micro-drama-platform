"""精调接触。只修改第一集预演副本；保存前后模型指纹，原始可编辑版本另存。"""
import os,sys,math,json,hashlib
import bpy
from pathlib import Path
from math import sin,cos,pi,radians,atan2
from mathutils import Vector as V, Euler,Quaternion
base=Path(__file__).resolve().parent
def js(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=1),'utf8')
def mix(a,b,t):return V(a)*(1-t)+V(b)*t
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def child(o,n):return next(x for x in o.children if x.name.startswith(n))
def local(o,x=(0,0,0)):return o.matrix_world@V(x)
def actor(o):
 while o.parent:o=o.parent
 return int(o.name[2:4])if o.name.startswith('演员')else 0
def limb(b,j):
 a=sorted([item for item in b.children if item.name.startswith('肩')and item.type=='EMPTY'],key=lambda x:-x.location.x)[j]
 v=child(a,'肘');w=child(v,'掌根')
 return a,v,w
def find(name,k=None,kind='EMPTY'):
 return [o for o in objmap[name] if (kind is None or o.type==kind) and (k==None or actor(o)==k)and o.scale.x>.1]
def rot(o,q):
 if o in angles:ang=q.to_euler('XYZ',angles[o])
 else:ang=q.to_euler('XYZ',o.rotation_euler)
 angles[o]=ang.copy();o.rotation_euler=ang
 o.keyframe_insert('rotation_euler',frame=f)
def pos(o,q):o.location=V(q);o.keyframe_insert('location',frame=f)
def scl(o,q):o.scale=(q,q,q);o.keyframe_insert('scale',frame=f)
def detached(o):
 o.parent=None;o.matrix_parent_inverse.identity()
def reach(k,j,g,d=None,clock=0,openhand=None,roll=0):
 b=fig[k];u,v,w=rig[k,j];a=u.location;bm=b.matrix_world
 start=local(u)
 scale=bm.to_scale().x
 glove=child(w,'握持位');palm=child(w,'指掌')
 if openhand is not None:
  palm.scale=(.83,.84,.81) if openhand else (.00001,)*3;palm.keyframe_insert('scale',frame=f);scl(glove,.00001 if openhand else 1)
 grip=glove.scale.x>.1
 goal=V(g)
 if d is None:d=(goal-start).normalized()+V((0,0,-.32))
 axis=V(d).normalized()
 wristQ=V((0,0,-1)).rotation_difference(axis)@Quaternion((0,0,1),radians(clock))
 end=goal-wristQ@V((0,0,-.065)if grip else (0,-.009,-.109))*scale
 p=bm.inverted()@end
 vec=p-a;dist=min(.6035,max(.063,vec.length));co=vec.normalized()
 hint=V(((1-2*j)*(.69+roll),.24,-1.08));out=(hint-co*hint.dot(co)).normalized()
 projection=(dist**2+.305**2-.30**2)/(2*dist)
 mid=a+co*projection+out*math.sqrt(max(.0001,.305**2-projection**2));point=a+co*dist
 nz=V((0,0,-1));up=nz.rotation_difference(mid-a);fore=nz.rotation_difference(point-mid)
 rot(u,up);rot(v,up.inverted()@fore);rot(w,fore.inverted()@bm.to_quaternion().inverted()@wristQ)
 gap=(vec.length-dist)*scale
 return goal-co*0 if gap<=.0001 else goal-bm.to_quaternion()@co*gap
def equip(o,g,d,off=.231):
 axis=V(d).normalized();pos(o,V(g)-off*axis);rot(o,V((0,0,1)).rotation_difference(axis))
def handctl(k,j):
 return rig[k,j][2]
def prep_interior(id):pass
def interior(id):pass
def add_empty(label,fr,to):
 p=bpy.data.objects.new(label,None);s.collection.objects.link(p)
 for a,z in ((fr-1,.00001),(fr,1),(to,1),(to+1,.00001)):
  p.scale=(z,z,z);p.keyframe_insert('scale',frame=a)
 return p
def copy_part(obj,p):
 q=obj.copy();q.animation_data_clear();q.parent=p;q.matrix_parent_inverse.identity()
 s.collection.objects.link(q)
 return q
def span(name,p,kind='弓弦'):
 sample=objmap[kind][0]
 v=copy_part(sample,p);v.name=name;v.scale=(1.,1.,1.);v.location=(0,0,0)
 if kind=='系索':
  v.data=v.data.copy()
  mn=min(z.co.z for z in v.data.vertices);mx=max(z.co.z for z in v.data.vertices)
  for z in v.data.vertices:z.co.z=(z.co.z-mn)/(mx-mn)
 return v
def seg(o,a,b):
 pos(o,a);rot(o,(b-a).to_track_quat('Z','Y'));o.scale=(1,1,max(.00002,(b-a).length));o.keyframe_insert('scale',frame=f)
def prep_volley(fr,to):
 s.frame_set(fr)
 template=next(o for o in objmap['角弓']if actor(o)==8)
 missile=next(o for o in template.children if o.name.startswith('羽箭'))
 stuff['old']=[v for v in objmap['羽箭'] if v.parent==None]
 for k in (10,11,12,13,8):
  q=add_empty('五弓%02d'%k,fr,to)
  copy_part(child(template,'弓背'),q)
  a=span('弦上',q);b=span('弦下',q)
  n=add_empty('行箭%02d'%k,fr,to)
  for h in missile.children:copy_part(h,n)
  stuff[k]=q,a,b,n
 for o in objmap['角弓']:
  if o.scale.x>.1:stuff['old'].append(o)
def volley(fr,to):
 # Each archer sights the tree individually. Keep the bow, draw hand, both tips and a single arrow in the same space.
 for item in stuff['old']:
  if item.scale.x>.1:scl(item,.00001)
 for idx,k in enumerate((10,12,13,11,8)):
  goal=V((-1.222+.112*idx,-1.766-.118*idx,2.246+.14*sin(idx*1.777)))
  bow,up,low,bolt=stuff[k];release=fr+23+3*idx
  stretch=ease((f-fr-1-idx*2)/17)*(1-ease((f-release+2)/2))
  raisebow=ease((f-fr-1-idx*2)/14)*(1-.61*ease((f-release-6)/18))
  face=local(child(fig[k],'头颈'),(0,-.112,.047))
  eye=face+V((0,-.077,-.137-.117*(1-raisebow)))
  aim=goal-eye;aim.z-=.871*(1-raisebow);aim.normalize()
  m=aim.cross(V((0,0,1))).normalized()
  l=aim.cross(m).normalized()
  spin=aim.to_track_quat('-Y','Z')
  b=eye+.527*aim
  anchor=reach(k,1,b,aim*.74+V((0,0,-.253)),35,False)
  pos(bow,anchor);rot(bow,spin)
  nock=anchor-(.143+.389*stretch)*aim-m*.026
  pull=reach(k,0,nock+V((0,0,-.014))-(1-stretch)*ease((f-release)/3)*aim*.314,aim*.42+V((0,0,-.49)),12,False)
  if f<=release-2:nock=pull+V((0,0,.013))
  string=spin.inverted()@(nock-anchor)
  seg(up,V((0,.13,.626)),string)
  seg(low,V((0,.13,-.626)),string)
  if f<release:pos(bolt,nock);rot(bolt,spin@Quaternion((1,0,0),pi*.5))
  elif f<=release+7:
   if f==release:stuff[k,'release']=nock.copy(),aim.copy()
   start,travel=stuff[k,'release']
   h=(f-release)/7;pos(bolt,mix(start,goal,h)+V((0,0,.037*sin(pi*h))))
   rot(bolt,V((0,0,1)).rotation_difference(travel))
  else:scl(bolt,.00001)
def fieldwork(id,fr,to):
 if id=='d18':
  # The soldier holds until the rider has a secure grip. Chest and hips rise as she jumps into the saddle.
  take=ease((t-.19)*4.83);lift=ease((t-.427)*1.89)
  p=fig[6].parent
  xy=fig[3].parent.location
  pos(p,mix((-.974,-3.401,0.),(xy.x+.044,xy.y-.158,.629),lift))
  rot(p,Quaternion((0,0,1),radians(139-59*lift)))
  bpy.context.view_layer.update()
  a=local(rig[3,1][0]);b=local(rig[6,0][0])
  target=mix(a,b,.546)+V((-.016,-.014,-.03+.223*lift*(1-lift)))
  g=reach(3,1,mix(a+V((-.32,-.31,-.19)),target,take),(.154,-.73,-.461),-28,True)
  reach(6,0,mix(b+V((.009,.236,.196)),g+V((.017,-.027,-.043)),take),(.151,.66,.646),62,True)
  reach(6,1,mix(b+V((.209,.058,.195)),target+V((.107,.059,-.133)),take),(.12,.78,.57),-38,True)
 if id=='d19':
  # From beside the saddle, not from behind his own shoulder.
  p=fig[3].parent;help=ease((t-.115)*2.23);separate=ease((t-.705)*3.53)
  h=fig[5].parent.location
  pos(p,(h.x-.067-.416*separate,h.y+.577+.201*separate,.002))
  rot(p,Quaternion((0,0,1),radians(19-44*separate)))
  bpy.context.view_layer.update()
  for j in (0,1):
   a=local(fig[5],((1-2*j)*.152,.115,.166))
   b=local(rig[3,j][0])
   reach(3,j,mix(a,b+V(((1-2*j)*.182,-.222,-.318)),separate),(.21,-.84,.247),41-82*j,True)
 if id=='d37':
  drop=ease((t-.48)*2.935)
  g=V((-.416,-2.343,.78-.251*drop))
  a=reach(2,1,g,(-.464,-.61,-.364-.263*drop),-43,True)
  reach(3,0,a+V((-.024,.014,-.039+.197*ease((t-.514)*3.44))),(.16,-.75,-.51),51,True)
 if id=='e11a':
  a=local(rig[3,1][0]);b=local(rig[5,1][0])
  t1=ease((t-.102)*4.68);t2=ease((t-.71)*3.89)
  h=mix(a,b,.517)+V((-.037,-.102,-.043+.036*sin(8.313*t)))
  g=reach(3,1,mix(mix(a+V((-.167,-.593,-.151)),h,t1),a+V((.377,-.186,-.214)),t2),(-.635,-.346,-.333),33,False)
  reach(5,1,mix(mix(b+V((.15,-.173,.129)),g+V((-.037,-.024,.022)),t1),a+V((-.048,.023,-.214)),t2),(.634,-.047,.431),-17,True)
 if id=='e16b':
  p=fig[10].parent
  moving=ease(t*4.53);w=ease((t-.161)*2.931)
  b=local(rig[5,1][0])
  pos(p,(-1.578+.182*moving,min(-.66,b.y-.494)-.079*(1-moving),0))
  bpy.context.view_layer.update()
  a=local(rig[10,1][0]);elbow=local(rig[5,1][1])
  hook=mix(b,elbow,.38)
  reach(10,1,mix(a+V((.11,.33,.087)),hook+V((-.024,-.044,-.032)),w),(.42,.685,-.136),36,True)
  reach(10,0,mix(a+V((-.226,.315,-.164)),b+V((-.185,-.028,-.131)),w),(.283,.673,-.25),-37,True)
 if id=='e17':
  for j in (0,1):
   a=local(rig[5,j][0]);reach(10,j,a+V((-.069,-.01,.034+.09*(1-ease(5*t)))),(.623,.137,-.64),31*j,True)
 if id=='e18':
  # One backward look, a strong pull to screen right, then an attempt to plant both feet.
  tug=sin(t*11.83);release=ease((t-.214)*2.31);tw=sin(t*8.23)
  p=fig[6].parent;x=-.124+.309*release+.044*tug;y=.386+.151*tw
  pos(p,(x,y,-.109*release+.036*tug));rot(p,Quaternion((0,0,1),radians(21+18*tw)))
  rot(fig[6],Euler((radians(2+26*release+7*tug),radians(-17*tw),radians(-18*tw))).to_quaternion())
  rot(child(fig[6],'头颈'),Euler((radians(5+8*tug),0,radians(-63*(1-ease((t-.36)*2.67))+12*tw))).to_quaternion())
  for k,j in ((10,1),(11,0)):
   side=1-2*j;root=fig[k].parent
   pos(root,(x+side*(.823+.046*tug),.021+.083*tw,.0))
   rot(root,Quaternion((0,0,1),radians(-side*99)))
  bpy.context.view_layer.update()
  for k,j in ((10,1),(11,0)):
   side=1-2*j
   arm=local(rig[6,j][0]);tip=arm+V((side*(.459-.029*tug),-.217,-.131+.111*tug))
   a=reach(6,j,tip,(side*.88,-.23,-.341),-17*side,True)
   b=mix(arm,a,.407)
   reach(k,1-j,b+V((side*.027,-.043,0.)),(-side*.74,.51,-.158),side*31,True)
   reach(k,j,a+V((-side*.109,-.016,.025)),(-side*.68,.517,-.124),side*14,True)
  if 'strap'in stuff:
   target=stuff['strap'];pos(target,(0,-.19,.196));target.scale=(1.21,.95,.86);target.keyframe_insert('scale',frame=f)
 if id=='e21':
  # Project the lasso between the moving hand and the near horse's bridle. A trailing kink straightens on contact.
  h=fig[6].parent.matrix_world.translation
  horse=min(objmap['坐骑'],key=lambda o:(local(o)-h).length)
  muzzle=local(horse,(0,-1.33,1.633))
  r=ease((t-.114)*1.726)
  u=local(rig[8,1][0]);a=reach(8,1,u+V((.163+.346*sin(pi*r),-.322-.102*r,.214+.21*sin(pi*r)-.331*r)),(.87,-.44,.09),52,False)
  fg=mix(a,muzzle,r)+V((0,0,.626*sin(pi*r)))
  loop=stuff['loop'];pos(loop,fg);rot(loop,horse.matrix_world.to_quaternion()@Quaternion((1,0,0),radians(76+21*r)))
  mid=mix(a,fg,.54)+V((0,0,-.152+.105*r))
  seg(stuff['loose'][0],a,mid);seg(stuff['loose'][1],mid,fg)
 if id=='e22':
  q=ease((t-.167)*2.99);sink=ease((t-.36)*2.62);flinch=sin(pi*ease((t-.329)*3.54))
  p=fig[6].parent;pos(p,(.236-.221*q,-.16-.041*q,.241-.299*q))
  rot(p,Quaternion((0,0,1),radians(-56+18*q)))
  rot(fig[6],Euler((radians(5+19*q),radians(-5-23*q+4*sink),radians(14*q))).to_quaternion())
  rot(child(fig[6],'头颈'),Euler((radians(14+17*sink),radians(-7*sink),radians(-11*q))).to_quaternion())
  u=fig[8].parent;pos(u,(-.49+.046*q,.061-.02*q,-.05*flinch))
  rot(child(fig[8],'头颈'),Euler((radians(4+23*q),0,radians(-14+21*q))).to_quaternion())
  horse=stuff['horse'];pos(horse,(.848+.119*t,.431-.128*t,.007));scl(horse,1.)
  rot(horse,Quaternion((0,0,1),radians(17+3*t)))
  s.camera.data.lens=33.+6.5*q;s.camera.data.keyframe_insert('lens',frame=f)
  bpy.context.view_layer.update()
  brace=local(horse,(-.278,-.396,1.36))
  reach(6,0,mix(local(rig[6,0][0])+V((-.079,-.281,-.352)),brace,.87),(.71,.39,-.37),-18,True)
  reach(6,1,local(rig[6,1][0])+V((-.15,-.164,-.496)),(-.303,-.36,-.833),23,True)
  for j in (0,1):
   if j:mark=local(rig[6,1][0])+V((-.051,-.068,-.102))
   else:mark=local(fig[6],(.045,.132,.331))
   a=local(rig[8,j][0]);g=mix(a+V((.236,-.155,-.142)),mark,ease((t-.024)*4.21))
   reach(8,j,g,(.746,-.241,.391),36-44*j,True)
change='a05 a41 b01 b02 b12 b24 c02 c03 c05 c30 c32 c33 d18 d19 d37 e11a e16b e17 e18 e21 e22'.split()
def prep_extra(id,fr,to):
 if id=='e18':stuff['strap']=find('绳带')[0]
 if id=='e22':
  s.frame_set(fr-1);p=fig[6].parent.matrix_world.translation
  h=min(objmap['坐骑'],key=lambda o:(local(o)-p).length)
  while h.parent:h=h.parent
  assert not h.name.startswith('演员')
  stuff['horse']=h;s.frame_set(fr)
 if id=='a05':
  stuff['bag']=find('钱袋')[0];stuff['coin']=find('赏钱')[0]
  for ob in stuff.values():detached(ob)
  child(stuff['bag'],'铜钱').scale=(.00001,)*3
 if id=='a41':
  stuff['mud']=sorted([(q,q.location.copy())for q in find('浮土',None,'MESH')],key=lambda x:x[0].name)
 if id=='c02':prep_volley(fr,to)
 if id=='c03':
  # select incoming arrow, not the one held after capture
  s.frame_set(fr+3)
  stuff['incoming']=find('羽箭',0)[0]
  s.frame_set(fr)
 if id=='c05':
  template=next(item for item in objmap['角弓']if actor(item)==8)
  q=add_empty('落弓',fr,to);stuff['fallen']=q
  copy_part(child(template,'弓背'),q)
  span('松弦',q)
 if id=='c33':
  board=find('门板',None,'MESH')[0];stuff['board']=board
  for o in board.children:
   if o.name.startswith('系索'):o.scale=(.00001,)*3
  for j in range(2):
   v=add_empty('绳链',fr,to);stuff[j]=span('牵引绳',v,'系索')
 if id=='e21':stuff['loose']=find('套绳',None,'MESH');stuff['loop']=find('索圈轨迹')[0]
def more(id,fr,to):
 if id=='b01':
  knocks=math.sin(t*10*pi)*(.5+.5*sin(t*2*pi))**2
  reach(3,1,(-3.559,-1.479-.061*abs(knocks),1.32+.018*sin(t*2*pi)),(-.33,.93,.046),37,False)
 if id=='b02':
  touch=ease((t-.135)/.22)*(1-ease((t-.74)*4.5))
  sweep=ease((t-.27)*1.81)
  reach(3,1,(-3.527-.098*sweep,-1.609+.09*touch,1.032+.075*touch+.021*sin(5.58*t)),(-.77,.53,-.138),17,True)
 if id=='a05':
  bag=stuff['bag'];coin=stuff['coin']
  lift=ease((t-.073)/.29);open=ease((t-.485)/.18);away=ease((t-.64)/.29)
  g=V((-.452,-.254,.983+.078*lift-.053*away))
  hold=reach(2,1,g+V((.03,-.024,.031)),(.659,.659,-.54),-27,False)
  pos(bag,hold-V((.03,-.024,.031)));rot(bag,Quaternion((0,0,1),.16))
  top=bag.location+V((.003,.004,.167))
  aim=mix((-.608,-.119,1.37),top,lift)+V((-.144*away,.106*away,.123*away))
  actual=reach(2,0,aim,(.52,.28,-.76),23,open>.18)
  target=actual+V((.013,-.037,-.033))
  p=mix(target,bag.location+V((0,0,.003)),open**1.6)
  pos(coin,p);rot(coin,Quaternion((1,0,0),.868-1.077*open))
  reach(1,1,(-.115-.048*lift,-.128,1.061+.068*lift),(-.66,-.66,-.35),25,False)
 if id=='a41':
  for j,(o,orig)in enumerate(stuff['mud']):
   fill=ease((t-.107-.148*(j%4))/.244)
   topt=(.135+.035*sin(j*3.12))*(1.12 if j%2==1 else .82)
   pos(o,mix(orig,(-.063+.143*cos(j*2.488),-2.324+.118*sin(j*2.488),topt),fill)+V((0,0,.091*sin(pi*fill))))
   scl(o,1+fill*.405)
  for k in (2,3):
   for j in (0,1):
    a=(1 if k==3 else -1);p=sin(4*pi*t+.518*j+.59*k)
    reach(k,j,(-.044+a*(.228-.102*p),-2.24+.094*(1-2*j)-.054*p,.129+.057*abs(p)+.109*ease((t-.39)*1.91)),(a*-.82,-.43,-.63),-42*a,True)
 if id=='b12':
  hit=ease((t-.195)/.22);free=ease((t-.782)*4.91)
  g=mix((-.539,-2.034,1.126),(-.259,-2.041,1.295),hit)
  a=reach(3,1,g,(1.,.02,-.14),-83,True)
  reach(3,0,(-.502-.143*free,-1.758,1.078+.055*sin(pi*t)),(.41,-.015,-.66),47,True)
  mov=ease((t-.236)/.187)
  reach(7,0,mix((-.126,-2.181,.967),a+V((-.124,-.016,.039)),mov*(1-free)),(-.91,.32,-.14),14,True)
 if id=='b24':
  stop=ease((t-.08)/.244)
  # Slide then close from either edge of the shaft. Keep fingertips parallel to the spear.
  g=V((.697+.036*stop,-1.938,1.252+.015*sin(pi*t)))
  for j in (0,1):
   side=2*j-1
   reach(7,j,g+V((j*.041,side*(.029+.14*(1-stop)),.006)),(-.97,-.06*side,.04),79*side,True)
 if id=='c02':volley(fr,to)
 if id=='c03':
  catch=fr+int(.29*(to-fr))
  if f<catch and f>=fr+1:
   arrow=stuff['incoming'];w=(f-fr-1)/max(1,catch-fr-2)
   z=handctl(7,1);h=local(z,(0,0,-.065));aim=V((-1.,.022,-.054)).normalized()
   pos(arrow,h-aim*(.419+1.575*(1-w)));rot(arrow,V((0,0,1)).rotation_difference(aim))
 if id=='c05':
  b=stuff['fallen'];u=ease((t-.21)/.375)
  pos(b,mix((1.097,-2.996,1.917),(.722,-3.103,.079),u)+V((0,0,.127*sin(pi*u)+.047*abs(sin(t*31))*(1-ease((t-.621)*5)))))
  rot(b,Euler((.19+.084*u,.71+u*.861,-.876+.641*u)).to_quaternion())
  seg(child(b,'松弦'),V((0,.133,-.628)),V((0,.133,.628)))
 if id in ('c30','c32'):
  g=ease((t-.156)*3.15);q=sin(t*14.72)
  if id=='c30':
   face=local(child(fig[8],'头颈'),(0,-.118,.034))
   reach(6,1,face+V((-.013,.04,.061+.133*(1-g))),(-.04,-.95,-.39),72,True)
   reach(6,0,(-.028,-.13,.361+.128*(1-g)-.019*t),(.052,-.69,-.58),34,True)
  else:
   cloth=local(fig[8],(-.155,-.176,.409))
   for j in (0,1):
    reach(6,j,cloth+V(((1-2*j)*(.128-.068*g),.084*(1-g)+.019*q,.026+.084*(1-g)+.026*abs(q))),(.216*(1-2*j),-.75,-.435),31-51*j,True)
 if id=='c33':
  board=stuff['board']
  for j in (0,1):
   b=fig[6];g=local(b,((1-2*j)*.105,-.436,.23+.025*sin(14.5*t+j)))
   hand=reach(6,j,g,(.87,0,-.19),23,False)
   end=local(board,((1-2*j)*.28,.89,.048))
   seg(stuff[j],end,hand)
 fieldwork(id,fr,to)
def run(pl):
 global objmap,fig,s,rig,f,t,stuff,angles
 root=base/'sets'/pl;src=root/'beforeH' if (root/'beforeH/scene.json').exists() else root
 model=src/(pl+'.blend');meta=js(src/'scene.json');assert meta['model']==sha(model)
 dest=root/'takeH';dest.mkdir(exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene
 fig={int(o.name[2:4]):child(o,'躯干')for o in s.objects if o.name.startswith('演员')and o.type=='EMPTY'and not o.parent}
 rig={(k,j):limb(b,j)for k,b in fig.items()for j in (0,1)}
 objmap={}
 for ob in s.objects:objmap.setdefault(ob.name.split('.')[0],[]).append(ob)
 done=[]
 for q in meta['cuts']:
  id=q['sid']
  if id not in change:continue
  fr=q['start'];to=q['end'];stuff={};angles={}
  s.frame_set(fr)
  prep_interior(id)
  prep_extra(id,fr,to)
  for f in range(fr,to+1):
   t=(f-fr)/(to-fr)
   s.frame_set(f);interior(id);more(id,fr,to)
  done.append(id)
  print(pl,id,'contact',flush=True)
 if not done:raise ValueError(pl)
 for tr in bpy.data.actions:
  for lay in tr.layers:
   for st in lay.strips:
    if not hasattr(st,'channelbags'):continue
    for cb in st.channelbags:
     for fc in cb.fcurves:
      for p in fc.keyframe_points:p.interpolation='LINEAR'
 s.frame_set(1);s['take_H']=' '.join(done);s['cut_revision']='EP01.3c.6'
 fp=dest/(pl+'.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(fp),compress=True)
 meta['contactPass']={'from':meta['model'],'patch':sha(Path(__file__)),'shots':done}
 meta['model']=sha(fp)
 write(dest/'scene.json',meta)
 print('NEW',pl,meta['model'],flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]:run(pl)
