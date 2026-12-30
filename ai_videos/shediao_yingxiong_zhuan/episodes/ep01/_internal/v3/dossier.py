"""第一集 · 临安驿舍动作重拍。另存工程，不改上一版。"""
from pathlib import Path
import bpy,sys,json,os,math,hashlib,shutil
from mathutils import Quaternion as Quat,Vector as Vec,Matrix as Mat
base=Path(__file__).resolve().parent
def code(p):return (base/(p+'.py')).read_text('utf8')
def read(p):return json.loads(p.read_text('utf8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
exec(compile(code('renderS').split('def render(pl):')[0],'renderS.py','exec'))
exec(compile(code('touchU').split('def manual(s,pl):')[0].replace('rgb={2:','rgb={9:(.411,.184,.098),8:(.378,.19,.117),14:(.484,.270,.156),2:'),'touchU.py','exec'))
def ins(o,key,v,f):
 setattr(o,key,v);o.keyframe_insert(key,frame=f)
def move(o,x,f):ins(o,'location',x,f)
def spin(o,a,f):ins(o,'rotation_euler',tuple(math.radians(x)for x in a),f)
def smooth(x,a=0,b=1):
 t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def cutscale(o,fr,to):
 for f in [fr-1,fr,to,to+1]:ins(o,'scale',((1 if f in (fr,to)else 1e-5),)*3,f)
def lens(f,eye,aim,mm):
 cam=s.camera
 move(cam,eye,f);ins(cam,'rotation_euler',(Vec(aim)-Vec(eye)).to_track_quat('-Z','Y').to_euler(),f)
 ins(cam.data,'lens',mm,f);ins(cam.data.dof,'focus_distance',(Vec(aim)-Vec(eye)).length,f)
def under(o,stem):return next(x for x in o.children if x.name.startswith(stem))

def fixture(o):
 o['location_asset']=True
 return o
def quad(label,top,ext,ma,par=None):
 x,y,z=ext;f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(3,2,6,7),(1,3,7,5),(2,0,4,6)]
 v=[((2*j-1)*x,(2*i-1)*y,(2*k-1)*z)for k in range(2)for i in range(2)for j in range(2)]
 me=bpy.data.meshes.new(label);me.from_pydata(v,[],f);me.materials.append(ma)
 return add(label,me,par,top)
def inkpaper():
 # All lettering describes a scrap used by the two characters. It is not a historical document.
 for o in list(s.objects):
  if o.name.startswith(('公文小字','印信')):
   bpy.data.objects.remove(o,do_unlink=True)
 paper=O['公文'];paper.scale.z=.26;paper.location=(.004,-.103,.731)
 ink=stitchmat('题签墨',(.025,.013,.009),.86,0)
 cinnabar=stitchmat('朱批',(.246,.017,.017),.73,0)
 fd=Path('C:/Windows/Fonts/simkai.ttf');assert fd.exists()
 typeface=bpy.data.fonts.load(str(fd))
 def hand(ch,origin,scale,m=ink):
  cu=bpy.data.curves.new('墨稿','FONT');cu.font=typeface;cu.body=ch;cu.size=scale;cu.resolution_u=3
  q=add('排字',cu);cu.align_x='CENTER';cu.align_y='CENTER'
  bpy.context.view_layer.update();ev=q.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=bpy.data.meshes.new_from_object(ev)
  bpy.data.objects.remove(q,do_unlink=True);bpy.data.curves.remove(cu)
  assert len(mesh.vertices)>8,(ch,len(mesh.vertices))
  mesh.materials.append(m);letter=fixture(add('纸上 · '+ch,mesh,None,origin));letter.rotation_euler.z=.03*math.cos(29*origin[1]+63*origin[0])
 def line(x,y,text,scale,gap,col):
  for j,ch in enumerate(text):hand(ch,(x+.0004*math.sin(2*j+1),y-j*gap,.73279),scale,col)
 line(.081,.021,'臨安府',.022,.0275,ink)
 line(.059,-.018,'牛家村',.019,.023,ink)
 line(.022,-.038,'郭嘯天',.034,.036,ink)
 line(-.021,-.038,'楊鐵心',.034,.036,ink)
 line(-.073,-.107,'郭楊二戶',.017,.019,ink)
 for xx in [-.097,-.093,.099,.103]:
  fixture(quad('朱丝栏',(xx,-.102,.7327),(.00041,.142,.00004),cinnabar))
 for yy in [-.244,.04]:
  fixture(quad('朱丝栏',(.003,yy,.7327),(.1,.00047,.00004),cinnabar))
 for xx in [-.081,-.055]:fixture(quad('朱批',(xx,-.205,.7327),(.00084,.014,.00007),cinnabar))
 for yy in [-.192,-.218]:fixture(quad('朱批',(-.068,yy,.7327),(.013,.0008,.00007),cinnabar))
 hand('查',(-.068,-.205,.73282),.023,cinnabar)
 bpy.data.fonts.remove(typeface)
def tray():
 for o in list(s.objects):
  if o.name.startswith('银锭'):bpy.data.objects.remove(o,do_unlink=True)
 stack=add('私银 · 交接盘')
 lacquer=stitchmat('剔红旧漆',(.095,.014,.007),.298,.021)
 trim=metal_u('木胎铜口',(.248,.139,.039),.41,.54);steel=metal_u('雪花足银',(.663,.625,.56),.297,.93)
 silverDark=metal_u('银錾字',(.225,.192,.171),.385,.917)
 q=quad('漆盘底',(0,0,.007),(.119,.091,.007),lacquer,stack)
 for side in [-1,1]:
  for ma,z,w in [(lacquer,.021,.013),(trim,.035,.0011)]:
   quad('雕盘长沿',(0,side*.089,z),(.122,.004,w),ma,stack)
   quad('雕盘短沿',(side*.118,0,z),(.004,.088,w),ma,stack)
 for j in range(4):
  a=add('元宝座',None,stack,((1-2*(j%2))*.054,(1-2*(j//2))*.042,.014));a.rotation_euler.z=.049*math.cos(19*j)
  v=[];f=[];n=64
  for i,(x,y,z,high)in enumerate([(0,0,0,0),(.031,.022,.001,0),(.032,.022,.006,0),(.036,.028,.024,.006),(.048,.031,.034,.022),(.049,.031,.036,.023),(.046,.029,.037,.022),(.03,.024,.034,.009),(.024,.019,.029,.004),(.019,.014,.033,.003),(.012,.011,.036,.002),(.004,.004,.037,.001),(0,0,.036,0)]):
   for k in range(n):
    c=math.cos(k*math.tau/n);d=math.sin(k*math.tau/n);wrinkle=.00071*math.sin(3*k+2*j)*math.cos(52*k/n)
    v.append((x*(1 if c>=0 else -1)*abs(c)**.771,(y+wrinkle)*d,z+high*abs(c)**2.1+wrinkle*.41))
    if i:
     a0=(i-1)*n+k;a1=(i-1)*n+(k+1)%n;f.append((a0,a1,a1+n,a0+n))
  me=bpy.data.meshes.new('元宝 · 锤揲');me.from_pydata(v,[],f);me.materials.append(steel);me.polygons.foreach_set('use_smooth',[True]*len(f))
  add('银宝',me,a)
  ring1(a,silverDark,.037,.0052,.00062,24,'银戳')
 return stack
def candle():
 paper=stitchmat('雨夜 · 窗纸',(.048,.057,.09),.813,.1)
 for ob in s.objects:
  if ob.name.startswith('纸窗'):
   ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(paper)
  if ob.name.startswith('束口袋'):
   if not ob.parent:ob.location.x-=.106;ob.location.y+=.067
   ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(stitchmat('靛青袋面',(.03,.024,.032),.731,.14))
 ch=paper.node_tree.nodes.get('Principled BSDF')
 ch.inputs['Emission Color'].default_value=(.032,.119,.316,1);ch.inputs['Emission Strength'].default_value=.34
 lamp=O['灯芯']
 lamp.scale=(.72,.73,.88)
 for f in range(1,511,3):
  v=.958+.047*math.sin(f*.47)+.036*math.sin(.247*f)+.019*math.sin(f*.32)
  ins(lamp,'scale',(.72,.74,.82*v),f);spin(lamp,(.43,5+8*math.sin(.36*f),-4),f)
  ins(O['夜灯'].data,'energy',26*v,f)
 for cu in meta['cuts']:
  for f in (cu['start'],cu['end']):
   for n,w in {'窗光':48,'格窗':28,'轮廓':69,'顶返':8,'反光板':12}.items():
    ins(O[n].data,'energy',w,f)
   for n,col in {'窗光':(1,.47,.21),'轮廓':(.314,.613,1)}.items():ins(O[n].data,'color',col,f)
def tableplay(stack):
 fr=1;to=510;sid='silver';hands={};prev={};gap=[]
 heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 def sub(o,tag):return next(x for x in o.children if x.name.startswith(tag))
 def insert(o,key,v,f):
  setattr(o,key,v);o.keyframe_insert(key,frame=f)
 def scale(o,x,f):insert(o,'scale',(x,)*3,f)
 def hideBetween(o,fr,to):
  for v in [fr-1,to+1]:
   s.frame_set(v);insert(o,'scale',o.scale.copy(),v)
  for v in range(fr,to+1):scale(o,.00001,v)
 def show(o,fr,to):
  for g,t in [(fr-1,1e-5),(fr,1),(to,1),(to+1,1e-5)]:scale(o,t,g)
 def rot(o,q):
  e=q.to_euler('XYZ',prev.get(o,o.rotation_euler))
  insert(o,'rotation_euler',e,f);prev[o]=e.copy()
 def place(o,pos,q):
  insert(o,'location',pos,f);rot(o,q)
 def sc(t,a=0,b=1):
  t=max(0,min(1,(t-a)/(b-a)));return t*t*(3-2*t)
 def pose(k,j):
  h=heads[k];b=h.parent
  a=sorted([o for o in b.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda t:-t.location.x)[j]
  v=sub(a,'肘');w=sub(v,'掌根')
  return b,a,v,w
 def makeHand(k,j,r=0):
  rig=pose(k,j)
  hideBetween(sub(rig[-1],'指掌'),fr,to);hideBetween(sub(rig[-1],'握持位'),fr,to)
  shell=add('接触掌_%02d_%s_%d'%(k,sid,j));show(shell,fr,to)
  shell.empty_display_size=.023
  if r:wrap(shell,k,j,r)
  hands[k,j]=shell,rig
  return shell
 def ik(k,j,goal,q,rolled=0.):
  shell,(body,a,v,w)=hands[k,j]
  Z=Vec((0,0,-1));inv=body.matrix_world.inverted_safe()
  origin=a.location;d=inv@goal-origin
  mag=d.length;gap.append((max(0.,mag-.604),f,k,j))
  nose=d.normalized();length=min(.604,max(.063,mag))
  hint=Vec(((1-2*j)*(1.12+rolled),.28,-.22));side=(hint-nose*hint.dot(nose)).normalized()
  u=(length**2+.305**2-.3**2)/(2*length)
  mid=origin+nose*u+side*math.sqrt(max(0,.305**2-u**2))
  ar=Z.rotation_difference(mid-origin);vr=Z.rotation_difference(origin+nose*length-mid)
  rot(a,ar);rot(v,ar.inverted()@vr);rot(w,vr.inverted()@inv.to_quaternion()@q)


 for k in (8,9):
  for j in (0,1):
   ob=makeHand(k,j);reach_hand(ob,k,'open')
   body,a,v,w=hands[k,j][1]
   for p in (sub(w,'掌腕'),sub(v,'腕骨')):
    p.hide_render=True;p.hide_viewport=True
   sk=bpy.data.materials['掌色'+str(k)]
   caps=oval3('掌腕 · 衔接',v,(0,0,-.284),(.032,.03,.042),tuple(sk.diffuse_color),24)
   caps.data.materials.clear();caps.data.materials.append(sk)
 def set_wrist(k,j,w,angle,pitch,roll):
  r=Quat((0,0,1),math.radians(angle))@Quat((0,1,0),math.radians(pitch))@Quat((1,0,0),math.radians(roll))
  place(hands[k,j][0],Vec(w),r);ik(k,j,Vec(w),r,.042)
 for f in range(1,511):
  s.frame_set(f)
  # The official does not have the silver at the beginning. His fingertips cross the two names at frame 115.
  offer=sc(f,3,29);setdown=sc(f,4,18);leave=sc(f,31,59);lift=sc(f,58,91)*(1-sc(f,136,185))
  cover=sc(f,214,241)*(1-sc(f,300,346));point=sc(f,221,253)*(1-sc(f,299,320))
  ask=sc(f,89,114);slide=sc(f,115,130);money=sc(f,130,139)
  withdraw=sc(f,147,177);reached=sc(f,404,442);grab=sc(f,442,458);release=sc(f,467,498)
  enter=sc(f,5,24)*(1-sc(f,34,82));speak=sc(f,160,184)*(1-sc(f,403,450))
  body9=O['躯干.001'];body8=O['躯干']
  bend=ask*(1-withdraw);want=reached*(1-grab)
  spin(body8,(8+7*enter+8*sc(f,318,348)-4*sc(f,393,420),0,13+5*enter),f)
  spin(body9,(10+11*bend+6*want,0,-17-5*want+6*bend),f)
  spin(heads[9],(11+10*ask-29*speak+6*grab-41*sc(f,452,493),3,-16+7*bend),f)
  spin(heads[8],(9-18*sc(f,35,63)+8*sc(f,235,255)-12*sc(f,295,323),-2-4*point,22-3*point),f)
  if f>=437:
   face=next(x for x in heads[9].children if x.get('portrait',''))
   ins(face.data.shape_keys.key_blocks['眉峰'],'value',.45*sc(f,447,479),f)
   ins(face.data.shape_keys.key_blocks['展颜'],'value',.565*sc(f,457,487),f)
   ins(face.data.shape_keys.key_blocks['嘴角'],'value',.51*sc(f,473,493),f)
  s.frame_set(f)
  cx=-.132+.168*offer+.156*grab
  cy=.192+.016*grab
  zz=.728+.053*(1-setdown)+.0019*math.sin((f-18)*2.64)*(1-sc(f,18,23))*int(f>18)
  traypos=Vec((cx,cy,zz))
  place(stack,traypos,Quat((0,0,1),0))
  # Left of the screen. The plate clears the wrist before the palm withdraws.
  for j in (0,1):
   sign=1-2*j
   w=traypos+Vec((-.282,.044*sign,.087))
   end=Vec((-.36,.29 if j==0 else .066,.835 if not j else .797))
   v=w.lerp(end,leave);v.z+=.06*math.sin(math.pi*leave)
   if j==1:
    v=v.lerp(Vec((-.255,.009,.817)),point)
    set_wrist(8,j,v,3-19*point,10+5*point,132+38*point)
   else:
    v=v.lerp(Vec((-.286,.284,.811)),cover)
    set_wrist(8,j,v,-7+10*cover,10-5*cover,-140-21*cover)
  # First finger crosses the paper, then the nearest corner of the silver before it is pulled in.
  v=Vec((.355,.016,.805)).lerp(Vec((.184,-.075,.806)),ask)
  v.x-=.039*slide;v=v.lerp(Vec((.233,.148,.836)),money)
  v.z+=.014*math.sin(math.pi*money)
  v=v.lerp(Vec((.328,.037,.804)),withdraw)
  for j in (0,1):
   old=v if not j else Vec((.311,.307,.809))
   face=traypos+Vec((.234,.084*(2*j-1),.077))
   face=face.lerp(Vec((.315,.33 if j else -.006,.803)),release)
   w=old.lerp(face,reached)
   w.z+=.057*math.sin(math.pi*reached)
   q=Quat((0,0,1),math.radians(180+(j*2-1)*17*(1-reached)*(1-bend if not j else .3)))@Quat((0,1,0),math.radians(14-7*money*(1-withdraw)))@Quat((1,0,0),math.radians((1 if j else -1)*(172-48*reached)))
   place(hands[9,j][0],w,q);ik(9,j,w,q,-.07)
  if f<=108:
   t=(f-1)/107
   lens(f,(-.751+.14*t,-2.39+.19*t,1.407),(-.042,.235,.851),42+2*t)
  elif f<=218:
   t=(f-109)/109
   lens(f,(-.025-.148*t,-.355+.114*t,1.61-.054*t),(.024+.058*t,-.013+.173*smooth(t,.109,.324),.757+.032*t),50+6*t)
  elif f<=316:
   t=(f-219)/97
   lens(f,(.399+.05*t,-.744+.023*t,1.259),(-.405,.16,1.117-.019*point),48+1.6*t)
  elif f<=436:
   t=(f-317)/119
   lens(f,(.234-.036*t,-.405+.093*t,1.174),(-.428,.165,1.101+.009*t),62+3*t)
  else:
   t=(f-437)/73;up=sc(t,.232,.799)
   lens(f,(-.383-.174*t,-.684-.039*t,1.308-.082*t),(.189+.202*up,.193,.835+.231*up),58-12*up)
 if mode=='test':
  from mathutils import Vector
  for f in [4,18,59,115,125,139,221,254,337,442,458,510]:
   s.frame_set(f);results=[]
   for (k,j),(ob,(b,a,el,w)) in hands.items():
    toWorld=w.matrix_world.translation;meas=ob.matrix_world.translation
    ext=(toWorld-meas).length
    sample=ob.matrix_world@Vec((.168,-.01,.025))
    results.append((k,j,round(ext,4),tuple(round(v,3)for v in sample),round(el.matrix_world.translation.z,3)))
   print('接触核对',f,results,flush=True)
 print('银盘伸长',max(gap),flush=True)
 print('每只手',[(k,j,max(t for t in gap if t[2:]==(k,j)))for k,j in hands],flush=True)
def reshoot(pl):
 global s,O,meta
 root=base/'sets'/pl;prev=root/'cinema';old=read(prev/'scene_binding.json');meta=read(root/'scene.json')
 master=prev/old['file'];assert old['digest']==sha(master)
 batch=read(prev/'batch.json')
 assert all(sha(base/k)==h for k,h in batch['hashes'].items())
 assert batch['model']==old['binding']['model']==meta['model']
 bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False)
 s=bpy.context.scene;O=s.objects;s.frame_set(1)
 assert pl=='deal'
 inkpaper()
 stack=tray()
 candle()
 tableplay(stack)
 s.frame_set(1)
 d=root/'nuit';d.mkdir(exist_ok=True)
 if mode=='seal':
  dest=d/'cinema';dest.mkdir(exist_ok=True);file=dest/(pl+'_夜戏重排.blend')
  assert not file.exists()
  meta['anchors']=[o for o in meta['anchors']if o in O]+[o.name for o in O if o.get('location_asset',False)]
  save(d/'scene.json',meta)
  s['源工程']=old['digest'];s['重拍']='银盘滑动和交接两组关键帧。公文为本集美术拟写的道具。'
  bpy.context.preferences.filepaths.save_version=0
  s.render.filepath='//夜戏输出/'
  spp=int(os.environ.get('SPP','14'));s.cycles.samples=spp
  bpy.ops.wm.save_as_mainfile(filepath=str(file),copy=True,compress=True,relative_remap=True)
  nsig=old['binding']|dict(parent=old['digest'],source_script=sha(Path(__file__)),spp=spp)
  save(dest/'scene_binding.json',dict(binding=nsig,file=file.name,digest=sha(file),meshes=sum(o.type=='MESH'for o in s.objects)))
  batch['spp']=spp;batch['hashes'].update({k:sha(base/k)for k in ['dossier.py','touchU.py','renderS.py']})
  save(dest/'batch.json',batch);return
 assert mode=='test'
 gpu();batch_mesh(s)
 out=d/os.environ['TAKE'];out.mkdir(exist_ok=True)
 sel=[4,20,63,111,125,141,179,231,254,337,390,437,448,460,480,510]
 for f in (map(int,os.environ['SHOW'].split(','))if os.environ.get('SHOW')else sel):
  s.frame_set(f);s.render.filepath=str(out/('%04d.jpg'%f))
  bpy.ops.render.render(write_still=True)
for pl in places:reshoot(pl)
