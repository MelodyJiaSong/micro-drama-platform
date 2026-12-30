"""余杭客栈常态和打斗后共用的两间一楼补景。只在另存的内存副本施工。"""
from pathlib import Path
import sys,json,math,hashlib,random,bpy,itertools
from math import sin,cos,atan2,sqrt,exp,pi
from mathutils import Vector as V, Matrix
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import lodge,roomlib
from roomlib import wood,mat
read=lambda f:json.loads(f.read_bytes())
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def setting(room):
 return (-14.,-13.239,.503)if room=='lower'else(-8.,-4.15,.603)
def timber(name,hex,axis=2,rough=.637):
 m=mat('客舍 · '+name,hex,rough,style='wood',axis=axis)
 if not m.get('once'):
  g=m.node_tree
  for n in g.nodes:
   if n.type=='VECT_MATH'and n.operation=='MULTIPLY' and not n.inputs[1].is_linked:
    n.inputs[1].default_value=[2.18 if j==axis else 33.29 for j in range(3)]
   if n.type=='BUMP':n.inputs['Strength'].default_value*=.635
   if n.type=='VALTORGB':
    for el in n.color_ramp.elements:
     for i in range(3):el.color[i]=.64*el.color[i]+.36*m.diffuse_color[i]
  m['once']=1
 return m
def panel(h,center,width,at,base,height,pattern,frame,paper,openwork=False):
 B=h.box
 span=width-.068
 x=center
 for i in (-1,1):
  B('客舍 · 边挺',x+i*(width/2-.017),at,base+height*.5,.034,.056,height,frame,.003)
 for q,thick in [(0.045,.085),(.798,.072),(.883,.039),(height-.049,.095)]:
  B('客舍 · 抹头',x,at,base+q,span,.054,thick,'旧',.0027)
 B('客舍 · 下裙',x,at,base+.413,span,.029,.676,frame,.002)
 for side in (-1,1):
  B('客舍 · 辊边',x+side*(span/2-.023),at,base+.414,.021,.041,.601,'沿',.0019)
  B('客舍 · 横线',x,at,base+.415+side*.301,span-.026,.042,.022,'沿',.0018)
 lo=base+.907;hi=base+height-.1;mid=(lo+hi)/2
 if not openwork:B('客舍 · 门扇绵纸',x,at-.005,mid,span,.007,hi-lo,paper,.001)
 def stem(xc,a,b,w=.013):B('客舍 · 直棂',xc,at,(a+b)*.5,w,.024,b-a,'柜',.001)
 def rail(xc,z,s,w=.014):B('客舍 · 横棂',xc,at,z,s,.025,w,'柜',.001)
 if pattern=='lower':
  for q in (lo+.164,hi-.164,mid-.074,mid,mid+.074):rail(x,q,span)
  for i in range(1,5):stem(x+span*(i/5-.5),lo+.164,hi-.164)
  for sign in [-1,1]:
   z=(mid+sign*((hi-lo)/2-.083))
   for j in [-1,1]:
    xx=x+j*span*.247
    for q in [-1,1]:
     rail(xx,z+q*.041,span*.278,.012)
     stem(xx+q*span*.139,z-.044,z+.044,.012)
    stem(xx,z+.043,z+.082,.012);stem(xx,z-.082,z-.043,.012)
   stem(x,z-.082,z+.082)
 else:
  from wards691 import fret
  fret(lambda u,v,a,b:B('客舍 · 如意格心',x+u,at,mid+v,a,.034,b,'柜',.0014),span,hi-lo)
def control(h,label,origin,axis,end):
 root=h.new(label,None);root.empty_display_type='PLAIN_AXES';root.empty_display_size=.064
 root.location=origin
 if axis==2:
  c=root.constraints.new('LIMIT_ROTATION');c.use_limit_z=True;c.min_z=min(0.,end);c.max_z=max(0.,end)
  c.use_limit_x=c.use_limit_y=True
 else:
  c=root.constraints.new('LIMIT_LOCATION')
  for i,id in enumerate('xyz'):
   v=origin[i];last=v+(end if i==axis else 0)
   setattr(c,'use_min_'+id,True);setattr(c,'use_max_'+id,True)
   setattr(c,'min_'+id,min(v,last));setattr(c,'max_'+id,max(v,last))
 c.owner_space='LOCAL';c.use_transform_limit=True
 root['极限']=end;root['轴']=axis
 return root
def parent(root,items):
 origin=root.location.copy()
 for ob in items:
  assert not ob.parent and ob.type in ('MESH','CURVE')
  ob.parent=root;ob.location-=origin
def south(h,room,x,d,half):
 B=h.box;frame=timber('格门乌桕','69402F'if room=='lower'else '5E3425',2,.602)
 paper=mat('门扇旧薄纸','D1BDA2',.87,style='paper',glow=.276)
 lo=d-half-.099;hi=d+half+.099
 for n,u,b in ([(8,hi,x+5.921)]if room=='lower'else [(4,x+.081,lo),(1,hi,hi+.669)]):
  width=(b-u)/n
  for i in range(n):panel(h,u+(i+.5)*width,width-.002,-1.,.005,2.277,room,frame,paper)
  if room=='annex'and n==1:
   a=x+5.966
   B('面架旁素壁',(a+b)/2,-1,1.145,a-b,.082,2.29,'墙C')
   for j in range(4):B('面架旁护壁',b+.25*(j+.5)*(a-b),-.949,1.145,.25*(a-b)-.003,.022,2.29,frame)
   B('盥洗处腰线',(b+a)/2,-.927,.876,a-b,.035,.07,'旧')
 if room=='lower':B('西耳抱框',(x+lo)/2,-1,1.14,max(.042,lo-x),.116,2.28,'旧')
 fittings=mat('铜座旧包浆','976239',.464,.534,'stone')
 for sign in ([-1] if room=='lower'else [-1,1]):
  w=half-.054
  orig=(d+sign*w,-.914,0.)
  size=2*w if room=='lower'else w-.006
  limit=math.radians(-sign*(95 if room=='lower'else 92))
  ctrl=control(h,('西房 · 单扇' if room=='lower'else '梯后房 · '+('西'if sign<0 else '东')+'扇'),orig,2,limit)
  mark=set(h.cur.objects[:])
  front=orig[0]-sign*size*.5
  panel(h,front,size,-.914,.067,2.149,room,frame,None,True)
  for z in [.269,1.061,1.926]:
   h.lathe('客房铜枢',orig[0],orig[1],z,[(-.052,.014),(-.041,.018),(.041,.018),(.054,.015)],fittings,20)
   B('客房合页',orig[0]-sign*.069,orig[1]+.032,z,.126,.008,.038,fittings,.002)
  xx=orig[0]-sign*(size-.062)
  B('铜花背板',xx,-.88,1.009,.064,.007,.115,fittings,.003)
  h.rod('拉手铜座',(xx,-.88,1.027),(xx,-.858,1.027),.009,fittings)
  h.thread('拉环',[(xx+.034*cos(j*pi/16),-.857,.994+.034*sin(j*pi/16))for j in range(32)],.004,fittings,False,True)
  parent(ctrl,set(h.cur.objects[:])-mark);ctrl.rotation_euler.z=limit
def walls(h,room,x):
 B=h.box
 rand=random.Random(839 if room=='lower'else 162)
 woodv=[timber('榫板'+str(j),v)for j,v in enumerate(['68402F','674330','704A36','63402F','664330','704933','5F402F'])]
 silk=mat('客窗旧楮纸','FAEEDA',.877,style='paper',glow=1.12)
 for side,xx in [(1,x+.051),(-1,x+5.949)]:
  for j in range(32):
   y=-.834+(j+.5)*6.649/32
   B('客房 · 直拼墙板',xx,y,1.775,.029,6.649/32-.0038,3.498,rand.choice(woodv),.002)
  for z in [.201,.888,2.591,3.13]:
   B('客房 · 腰枋',xx+side*.032,2.495,z,.054,6.721,.074 if z<.85 else .093,'柜',.003)
   if z==.888:B('客房 · 双线脚',xx+side*.048,2.495,z-.064,.04,6.715,.018,'沿',.002)
  for y in (1.338,3.428):
   if room=='lower'and side==1 and y==1.338:y=.779
   B('客房 · 墙内短柱',xx+side*.029,y,1.778,.079,.101,3.512,'旧',.004)
 for j in range(13):
  B('窗下护壁',x+.038+2.928*(j+.5)/13,5.919,.489,2.928/13-.003,.018,.73,rand.choice(woodv))
  B('床头后板',x+3.031+2.904*(j+.5)/13,5.978,1.677,2.904/13-.003,.085,1.566,rand.choice(woodv))
 B('床后壁衬',x+4.5,6.024,1.677,2.993,.024,1.562,'墙B')
 for cx in [x+.17,x+2.83]:B('北窗抱框',cx,6,1.675,.257,.13,1.548,'墙B',.002)
 for cx in [x+.319,x+1.50,x+2.681]:o=B('北窗大边',cx,6.,1.675,.071,.142,1.548,'柜',.004)
 for z in [.911,2.439]:B('窗上下槛',x+1.50,5.99,z,2.459,.155,.067,'柜',.004)
 for i in range(2):
  u=x+.91+i*1.18
  o1=B('北窗透纸',u,6.032,1.675,1.128,.006,1.478,silk,.0006);o1.visible_shadow=False
  for j in range(1,8):B('细方格 · 竖',u+1.123*(j/8-.5),6.,1.675,.016,.041,1.47,'柜',.0016)
  for j in range(1,10):B('细方格 · 横',u,5.999,.943+j*.1464,1.13,.041,.018,'柜',.0016)
  if room=='annex':
   for z in [1.202,1.747,2.162]:B('梯后客房 · 重格',u,5.999,z,1.13,.048,.017,'旧')
 for j in range(3):
  y=[.405,2.527,4.809][j]
  B('天花 · 承梁',x+3,y,3.104,5.933,.156,.188,'柱',.006)
  for k in range(2):B('天花 · 榫托',x+.177+5.646*k,y,2.952,.348,.194,.148,'旧',.005)
 return o
def lantern(h,room,x,lamp):
 cx,cy,z=lamp.location
 paper=mat('米丝细皮灯','E8C79A',.748,style='paper',glow=.665)
 reed=timber('灯丝','85613F',0,.603)
 def at(u,t):
  a=-1.228+t*2.456
  r=.277*cos(a)*(1.+.012*sin(t*math.tau*22))
  return (cx+r*cos(math.tau*u),cy+r*sin(math.tau*u),z+.283*sin(a))
 sh=h.sheet('灯蛹',lambda u,t:V(at(u,t))-lamp.location,paper,76,88,.001)
 lamp.data=sh.data
 bpy.data.objects.remove(sh,do_unlink=True)
 for k in range(12):h.thread('细篾灯骨',[at(k/12,i/32)for i in range(33)],.0025,reed,True)
 for j in range(1,22):
  h.thread('竹绕丝',[at(i/64,j/22)for i in range(64)],.00165,reed,False,True)
 for a in [-1,1]:h.lathe('竹罩口',cx,cy,z+a*.271,[(-.014,.089),(.015,.09),(.022,.094)],reed,48)
 h.rod('灯线',(cx,cy,z+.278),(cx,cy,3.461),.008,'焦')
def soft(h,room,x):
 cx=x+4.33;y=5.007
 lower=room=='lower'
 top=mat('素白夹棉'if lower else '靛青缎面','DCCCB0'if lower else '536578',.86,style='linen')
 line=mat('细棉封条'if lower else '绀色包边','C0AB90'if lower else '354355',.792,style='linen')
 def field(a,b):
  return (cx-.982+1.939*a+.004*sin(b*15),y-.714+b*1.394,.714+.008*cos(29*a+3*b)*exp(-6*b)+.005*sin(17*b+a*5)+.002*cos(62*a+7*b)+.007*sin(9*a+4*b)+.011*exp(-400*(a-.272-.12*b)**2)-.135*exp(-31*b)+.009*sin(a*47)*exp(-22*b))
 h.sheet('铺床夹被',field,top,126,96,.083)
 h.sheet('被口窄边',lambda a,b:V(field(a,.009+b*.021))+V((0.,-.004,.003)),line,115,7,.003)
 for t in [.039,.051]:
  h.thread('回针绲口',[V(field(i/103,t))+V((0,-.003,.005))for i in range(104)],.0014,line,True)
 if lower:
  cover=mat('松软麻枕','CCB699',.791,style='linen')
  def border(a,b):
   return cx+.696+a*(.228+.031*b*b),y+.049+.431*b+.009*cos(5*a+3*b),.815+.009*cos(a*3+b*4)
  def pillow(u,v):
   a,b=u*2-1,v*2-1
   xx,yy,zz=border(a,b)
   return xx,yy,zz+.117*max(0.,(1-a*a)*(1-b*b))**.307+.007*sin(21*b+5*a)*a**8
  h.sheet('西端 · 布枕',pillow,cover,53,64,.071)
  h.sheet('西端 · 枕下胆',lambda u,v:(*border(u*2-1,1-v*2)[:2],.813-.088*max(0.,(1-(2*u-1)**2)*(1-(2*v-1)**2))**.342),cover,48,48,.004)
  for a in (-1,1):
   h.thread('枕边',[border(a,b/30)for b in range(-30,31)],.0047,line,True)
   h.thread('枕边',[border(b/30,a)for b in range(-30,31)],.0047,line,True)
 for o in list(h.root.all_objects):
  if o.type!='MESH' or o.name.split('.')[0]not in ('掖起的帐幔','两侧幔纱'):continue
  # Tie the curtains to the bedposts, maintain the bottom hem.
  for v in o.data.vertices:
   u=v.co+o.location
   if abs(u.x-cx)>1.20 or abs(u.y-y)>1.21:continue
   v.co.y+=.008*sin(57*u.x+6*u.z)*sin(u.z*.99)
def drawers(h,room,low,orig,which):
 # The cabinet's original reference is retained on the back of the new frame.
 side=which=='壁柜'
 x,y,z=orig.location
 caseH=1.038 if side else 1.088
 a,b=(1.14,.578)if side else(.886,.703)
 B=h.box
 def pos(u,v,t):return (x-v if side else x+u,y+u if side else y+v,t)
 def slot(n,u,v,t,w,d,g,m='柜'):
  return B(n,*pos(u,v,t),d if side else w,w if side else d,g,m,.0021)
 # Replace a solid box with an open shell. Keep the anchor and measured bounds.
 vecs=[];faces=[]
 def shell(u,v,t,width,depth,height):
  count=len(vecs)
  for k in [-1,1]:
   for j in [-1,1]:
    for i in [-1,1]:vecs.append(V(pos(u+width*i*.5,v+depth*j*.5,t+height*k*.5))-orig.location)
  faces.extend(tuple(count+i for i in g)for g in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)))
 width=a-.05;depth=b-.02
 shell(0,(depth-.034)/2,z,width,.034,caseH-.15)
 for sign in [-1,1]:shell(sign*(width-.042)/2,-.017,z,.042,depth-.034,caseH-.15)
 new=bpy.data.meshes.new('穿带屉柜');new.from_pydata(vecs,[],faces);new.update()
 new.materials.append(timber('老榉木柜身','673F29',2));orig.data=new
 alloy=mat('旧铜双花钉','946637',.388,.661,'stone')
 pitch=(caseH-.219)/3
 for i in range(4):
  slot('穿带',0,-.021,.127+pitch*i,width-.084,.85*depth,.018,'旧')
 for i in range(3):
  t=.126+pitch*(i+.51)
  origin=pos(0,-b*.5,t)
  assembly=control(h,room+' · '+which+' · '+('下中上'[i])+'屉',origin,0 if side else 1,.299 if side else -.345)
  pre=set(h.cur.objects[:])
  w=width-.102;hh=pitch-.035;span=b-.103
  slot('屉面',0,-b*.5,t,width-.061,.039,hh,'柜')
  slot('屉芯',0,-b*.5-.021,t,w-.064,.013,hh-.062,'沿')
  slot('杉木屉底',0,-b*.5+.022+span*.5,t-hh*.5+.02,w,span,.023,'暖')
  slot('薄背板',0,-b*.5+.009+span,t,w,.021,hh-.032,'暖')
  for sign in [-1,1]:
   slot('屉侧',sign*(w-.02)*.5,-b*.5+.009+span*.5,t,.02,span-.022,hh-.033,'栗')
  for u in ([0.] if not side else [-.229,.229]):
   h.rod('老铜花钉',pos(u,-b*.5-.032,t+.029),pos(u,-b*.5-.055,t+.029),.017,alloy,N=20)
   h.thread('提环',[pos(u+.03*cos(i*pi/16),-b*.5-.054,t+.03*sin(i*pi/16))for i in range(32)],.0047,alloy,False,True)
  parent(assembly,set(h.cur.objects[:])-pre)
def light(h,room,x,old,mode):
 origin=x+.609
 sun=h.light(room+' · 窗外斜阳',(origin,8.57,3.166),(x+2.906,2.317,.109),12900 if mode=='warm'else 9490,(1.,.793,.586),.021,kind='SPOT',angle=1.141)
 sun.data.spot_blend=.52
 h.light(room+' · 窗格漫射',(x+1.52,5.698,1.918),(x+2.87,1.113,.406),388.,(1.,.915,.855),2.075,1.21)
 h.light(room+' · 纸窗反照',(x+1.657,6.612,1.853),(x+1.519,5.521,1.421),192.,(1.,.879,.748),1.774,.797)
 for o in old:
  if o.type!='LIGHT':continue
  n=o.name.split('.')[0]
  if n=='窗前软光':
   o.location.x=x+1.753;o.data.energy=263
   o.data.color=(1.,.931,.844)
  if n=='近门回光':o.data.energy=201.
  if n=='床头回光':o.data.energy=62.
  if n=='纸罩下光':o.data.energy=18
def alter(s,layout,room,mode):
 assert room in ('lower','annex')
 roomlib.BASE=V((0.,0.,0.));lodge.BASE=roomlib.BASE
 x,d,half=setting(room)
 refs=layout[room]['anchors']
 h=lodge.Theatre(s,s.name=='yuhang_after');h.card=room
 h.root=next(c for c in s.collection.children if c.name.split('.')[0]=='房间 · '+room)
 h.roots[room]=h.root;h.anchors[room]={}
 h.group(room,'北窗、活动格门、织物与实木屉柜')
 B=h.box
 old=list(h.root.all_objects)
 keep={k:s.objects[v[0]]for k,v in refs.items()}
 erase=set()
 def clear(names):erase.update(o for o in old if o.name.split('.')[0]in names.split())
 clear('红格裙板 格扇绦环板 扇心棉纸 扇边 抹头 如意花格 折门下板 折门纸 扇挺 门边横梃 折门花棂 叶铰')
 clear('灯榫 灯吊线 笼骨 笼口 锦被 衾边 衾脚 抽屉芯 铜环 铜扣')
 if room=='lower':clear('床头圆枕 枕缘 枕芯')
 clear('透色绵纸 窗棂 窗槛 窗竖棂 窗横棂 如意回折 回纹格心 窗间')
 assert keep['窗格']in erase
 assert (set(keep.values())&erase)=={keep['窗格']}
 lamp=keep['竹灯']
 print('PREPARE',room,len(old),len(erase),lamp.name,flush=True)
 if len(erase)<100:raise ValueError('未命中原始陈设')
 bpy.data.batch_remove(ids=tuple(erase))
 old=list(h.root.all_objects)
 left=walls(h,room,x)
 left.name=refs['窗格'][0]
 assert left.name==refs['窗格'][0]
 refs['窗格'][1:]=[round(q,6)for q in left.location]
 lamp=keep['竹灯']
 lantern(h,room,x,lamp)
 south(h,room,x,d,half)
 # Retain all floor-board centres and heights. A deep, bevelled edge catches the grazing light.
 floorpal=[timber('上蜡枞木'+str(i),tone,0,.406)for i,tone in enumerate(['81563C','76503A','825944','71452E','80553C','80533A'])]
 for j,o in enumerate(old):
  if o.name.split('.')[0]=='枞木':
   assert o.data.users==1
   o.data.materials[0]=floorpal[(j*13+j//5)%len(floorpal)]
   for v in o.data.vertices:v.co.y*=.986
   for mod in o.modifiers:
    if mod.type=='BEVEL':mod.width=.0023
  if o.name.split('.')[0]=='苇席':o.data.materials[0]=mat('素边褥里' if room=='lower'else '靛色衬褥','D1BC9C'if room=='lower'else '616776',.874,style='linen')
  if o.name.split('.')[0]=='床背':o.data.materials[0]=timber('床头衬板','503329',2)
 soft(h,room,x)
 for which in ['壁柜','抽屉柜']:drawers(h,room,x,keep[which],which)
 light(h,room,x,old,mode)
 bpy.context.view_layer.update()
 print('MODIFIED',room,len(h.root.all_objects),len(h.cur.objects),flush=True)
 for k,(tag,*pos)in refs.items():
  assert (s.objects[tag].location-V(pos)).length<.001,(tag,pos)
 # Construction handoff uses explicit degrees and units.
 return {o.name:[list(o.location),o['轴'],o['极限']]for o in h.cur.objects if '极限'in o}
def inspect(ver,mode,*keys):
 from setup_room import render
 d=R/ver;file=d/'yuhang_689.blend'
 assert mode in ('warm','clear','check')
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False);s=bpy.context.scene
 layout=read(d/'yuhang_layout.json')
 ctr={k:alter(s,layout,k,mode)for k in ('lower','annex')}
 print('CONTROLS', {k:len(a)for k,a in ctr.items()},flush=True)
 if mode=='check':return
 cams={key:read(d/('yuhang_'+key.split('_')[0]+'views.json'))[key.split('_')[1]] for key in keys}
 out=d/'diagnostics'/('guests_'+mode)
 render(s,cams,out,list(cams),1056,14)
if __name__=='__main__':inspect(*sys.argv[sys.argv.index('--')+1:])

