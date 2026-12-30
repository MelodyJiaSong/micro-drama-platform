"""第一集 · 旅舍与病榻动作重拍。另存工程，不改上一版。"""
from pathlib import Path
import bpy,sys,json,os,math,hashlib,shutil
from mathutils import Quaternion as Quat,Vector as Vec,Matrix as Mat
base=Path(__file__).resolve().parent
def code(p):return (base/(p+'.py')).read_text('utf8')
def read(p):return json.loads(p.read_text('utf8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
exec(compile(code('renderS').split('def render(pl):')[0],'renderS.py','exec'))
exec(compile(code('touchU').split('def manual(s,pl):')[0].replace('rgb={2:','rgb={8:(.378,.19,.117),14:(.484,.270,.156),2:'),'touchU.py','exec'))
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
def architecture(pl):
 # The former decorative ribbons were placed 25 cm off the mattress. Reattach them.
 bed=O['床架'];pad=O['被褥']
 if pl=='stop':
  bed.scale.z*=.711;bed.location.z=.154
  pad.location.z=.339
  O['枕头'].location.z=.422
  bed.location.x-=.093;pad.location.x-=.093
  O['枕头'].location.x-=.18
  for o in s.objects:
   if o.name.startswith(('帐子','帐缝')):o.location.x-=.103
 for o in s.objects:
  if o.name.startswith('绣带'):
   o.location.x=pad.location.x-.29 if pl=='stop'else pad.location.x-.201
   o.location.z=.379 if pl=='stop'else .473
   o.scale.z=.26
   o['织物']='褥面暗纹'
 for o in s.objects:
  if o.name.startswith('纸窗'):
   o.data=o.data.copy()
   mm=stitchmat('受光窗纱',(.15,.134,.093),.83,.19);o.data.materials.clear();o.data.materials.append(mm)
 # Real colour-temperature contrast changes at cuts. Neutral window paper in sun.
 mm=bpy.data.materials['受光窗纱'];pr=mm.node_tree.nodes.get('Principled BSDF')
 for q in meta['cuts']:
  sid=q['sid'];fr=q['start'];to=q['end']
  night=sid in ('f03','f04','f05','f06','e23','e24');low=sid=='f06'
  for f in (fr,to):
   s.frame_set(f)
   for name,col in [('Base Color',(.026,.062,.119)if night else(.56,.423,.269)),('Emission Color',(.038,.132,.386)if night else(.72,.69,.54))]:
    ins(pr.inputs[name],'default_value',(*col,1.),f)
   ins(pr.inputs['Emission Strength'],'default_value',.4 if night else .85,f)
   pwr={'格窗':18 if low else 26,'顶返':4,'反光板':7,'轮廓':51 if not low else 22,'窗光':37 if not low else 16,'烛影':24 if not low else 9}
   for name,w in pwr.items():
    o=O[name].data
    ins(o,'energy',w if night else {'格窗':85,'顶返':21,'反光板':19,'轮廓':82,'窗光':106,'烛影':4}[name],f)
    if name in ('格窗','轮廓','窗光'):
     ins(o,'color',((1,.446,.144)if name=='窗光'else(.29,.55,1.))if night else ((1,.77,.53)if name=='窗光'else(.655,.739,1.)),f)
def parcel():
 fr=381;to=502;sid='f07';hands={};prev={};gap=[]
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
  hint=Vec(((1-2*j)*(.82+rolled),.12,-.856));side=(hint-nose*hint.dot(nose)).normalized()
  u=(length**2+.305**2-.3**2)/(2*length)
  mid=origin+nose*u+side*math.sqrt(max(0,.305**2-u**2))
  ar=Z.rotation_difference(mid-origin);vr=Z.rotation_difference(origin+nose*length-mid)
  rot(a,ar);rot(v,ar.inverted()@vr);rot(w,vr.inverted()@inv.to_quaternion()@q)

 # Rake the straw on two alternating sweeps. Look back up and indicate the bed.
 fr=169;to=294;sid='straw'
 for j in (0,1):
  ob=makeHand(8,j);reach_hand(ob,8,'open')
 straw=[o for o in s.objects if o.name.startswith('稻草')]
 for f in range(fr,to+1):
  t=(f-fr)/125;s.frame_set(f)
  gaze=sc(t,.39,.6);point=sc(t,.52,.69)*(1-sc(t,.8,.99))
  spin(O['躯干.001'],(54+5*math.sin(19*t)-29*gaze,0,6*gaze),f)
  spin(O['头颈.001'],(-11-12*gaze,3,-4+19*gaze),f)
  s.frame_set(f)
  for j in (0,1):
   body,up,elbow,wrist=hands[8,j][1];origin=up.matrix_world.translation
   sweep=sc(t,.02+.132*j,.201+.133*j)*(1-sc(t,.284+.094*j,.471+.094*j))
   where=Vec((.72-.093*sweep,.217-.018*sweep+j*(.378+.115*sweep),.102+.065*(1-sweep)))
   where=where.lerp(Vec((.707 if not j else .66,.18 if not j else .52,.42 if not j else .373)),gaze)
   if not j:where=where.lerp(Vec((.31,.261,.674)),point)
   ray=where-origin
   if ray.length>.594:where=origin+ray.normalized()*.594
   q0=Quat((0,0,1),math.radians(-161 if j==0 else 173))@Quat((0,1,0),(.42 if j else .44)-(.64*point if not j else .02))@Quat((1,0,0),math.pi if j else math.pi*(1-.81*point))
   place(hands[8,j][0],where,q0);ik(8,j,where,q0,.03)
  # Individual stalks spread in front of his knees and settle at separate times.
  if f in (169,194,221,258,294):
   for num,o in enumerate(straw):
    mag=math.sin(7.134*num);ins(o,'delta_location',(-.068*sc(t,.01,.35)*(.61-.43*mag),.061*mag*sc(t,.02,.414),0),f)
 print('铺草伸长',max(gap),flush=True)
 hands={};prev={};gap=[]
 # Hold the hands just over the linen. Both wrists stay attached throughout.
 fr=169;to=380;sid='waiting'
 for j in (0,1):
  ob=makeHand(6,j);reach_hand(ob,6,'open')
 for f in range(fr,to+1):
  s.frame_set(f);a6=O['演员06'];basis=a6.matrix_world.to_quaternion();c=a6.matrix_world.translation
  for j in (0,1):
   k=6;t=(f-169)/211;sgn=1-2*j
   dx=.023*math.sin(7*t+.4*j)
   w=Vec((c.x,c.y,0))+basis@Vec((sgn*(.145+dx),-.222,.668-j*.034+.002*math.cos(10*t)))
   qv=basis@Quat((0,0,1),math.radians(-90-sgn*(44+3*math.sin(t*8))))@Quat((0,1,0),.12)@Quat((1,0,0),math.pi+sgn*.19)
   place(hands[k,j][0],w,qv);ik(k,j,w,qv,.007)
 print('坐姿伸长',max(gap),flush=True)
 fr=381;to=502;sid='f07';hands={};prev={};gap=[]
 for k in [6,14]:
  for j in [0,1]:
   ob=makeHand(k,j);reach_hand(ob,k,'open')
 pkg=O['素服包'];pkg.parent=None;pkg.matrix_parent_inverse.identity();pkg.animation_data_clear()
 show(pkg,fr,to)
 for f in range(fr,to+1):
  t=(f-fr)/(to-fr);s.frame_set(f)
  present=sc(t,.03,.49);accept=sc(t,.31,.64);hold=sc(t,.71,.95);lean=present*(1-hold)
  a6=O['演员06'];a14=O['演员14']
  move(a6,(-.595+.027*accept,.336+.042*accept,0),f);spin(a6,(0,0,98+10*accept),f)
  move(a14,(.096-.058*present,.997-.046*present+.075*hold,0),f);spin(a14,(0,0,-25+5*present),f)
  spin(heads[6],(8+14*accept+5*hold,2,24-31*sc(t,.16,.5)-13*hold),f)
  spin(heads[14],(10+7*present+2*math.sin(t*20),-2,-10),f)
  spin(heads[14].parent,(4+4*lean,0,-2),f)
  spin(heads[6].parent,(3+6*accept-3*hold,0,-4),f)
  s.frame_set(f)
  center=Vec((.018-.161*present-.133*hold,.645-.138*present-.1*hold,1.107-.054*present-.038*hold+.012*math.sin(t*8)))
  pw=Quat((0,0,1),-.13-.082*present-.29*hold)
  place(pkg,center,pw)
  for j in (0,1):
   sign=1-2*j
   r14=center+pw@Vec((sign*.13,.131,-.051))+Vec((.103*hold,.143*hold,-.069*hold))
   # Shopkeeper's two hands present the parcel from below. The woman takes the front edge.
   q14=pw@Quat((0,0,1),math.radians(-91+sign*4))@Quat((0,1,0),.23*hold+.22)
   r6a=Vec((-.417,.477 if not j else .227,.918 if not j else .889))
   r6b=center+pw@Vec((-.224 if not j else -.112,.029 if not j else -.155,-.04 if not j else -.053))
   r6=r6a.lerp(r6b,accept);r6.z+=.059*math.sin(math.pi*accept)
   q6=pw@Quat((0,0,1),math.radians(-4 if not j else 51))@Quat((0,1,0),.21+.73*(1-accept))
   for k,w,qv in [(6,r6,q6),(14,r14,q14)]:
    place(hands[k,j][0],w,qv);ik(k,j,w,qv,.016)
  lens(f,(.063-.093*t,-2.05+.192*t,1.42-.075*t),(-.211-.041*present,.552,1.276-.042*accept),50+3*t)
 print('递衣伸长',max(gap),flush=True)
def waiting():
 a=O['演员06']
 for f,delta in [(168,(0,0,0)),(169,(.098,.006,.017)),(294,(.098,.006,.017)),(295,(.098,.006,.017)),(380,(.098,.006,.017)),(381,(0,0,0))]:ins(a,'delta_location',delta,f)
 for f in range(169,381):
  s.frame_set(f);t=(f-169)/211
  for j in ('','.001'):
   spin(O['肩'+j],(-13,(-1 if not j else 1)*11,-3 if not j else 3),f)
   spin(O['肘'+j],(-68+3*math.sin(t*5.1),0,-25 if not j else 21),f)
   spin(O['掌根'+j],(21,-8,8 if not j else -11),f)
  spin(O['头颈'],((15+11*smooth(t,.45,1)) if f>=295 else 13+2*math.sin(t*10),-3,12 if f<295 else -9+14*smooth(t,.62,.77)),f)
 # Gentle drift to the figure on the floor, within one shot.
 for f in range(295,381):
  t=(f-295)/85
  lens(f,(.54+.04*t,-3.14-.22*t,1.594-.146*t),(.039+.14*t,.365,.559),37+.4*t)
def folds():
 rng=random.Random(2707)
 for obj in list(s.objects):
  nm=obj.name.split('.')[0]
  if nm not in ('袖','小袖','下摆','肩线','交领袍')or obj.type!='MESH':continue
  obj.data=obj.data.copy();mesh=obj.data
  if nm=='肩线':
   obj.scale*=.91
   continue
  sleeve=nm in ('袖','小袖');cuff=nm=='小袖'
  for v in mesh.vertices:
   x,y,z=v.co;a=math.atan2(y,x)
   if sleeve:
    u=max(0,min(1,-z/(.26 if cuff else .349)))
    factor=.962+.029*math.sin(7.3*a+9.8*u)+.037*math.cos(5*a-4*u)
    # Shoulder seam, hang on underside, a small cloud of compression folds near the elbow.
    fold=math.cos(7.1*u*math.pi+1.72*math.cos(a)+.31*math.sin(3*a-9*u))
    nearElbow=(1-u)**.55 if cuff else u**1.46
    factor+=.107*fold*nearElbow+.028*math.sin(a+3.54)*math.sin(u*math.pi)
    if cuff:factor+=.103*math.sin(u*math.pi)
    v.co=(factor*x,y*factor +.007*nearElbow,z+.005*math.sin(5*a+u))
   elif nm=='下摆':
    r=.923+.039*math.cos(5*a+z*.85)+.019*math.sin(8*a-2*z);v.co=(x*r,y*r,z)
   else:
    r=1+.021*math.sin(8*a+z*8)+.018*math.sin(12*a+z);v.co=(x*r,y*r,z)
  mesh.update()
 # Replace the blunt tube behind the hair knot by a graduated lock and individual wisps.
 head=O['头颈'];chains=[]
 for ob in list(head.children):
  if not ob.name.startswith('垂发')or ob.type!='CURVE':continue
  ob.data=ob.data.copy()
  for v in ob.data.splines:
   for j,p in enumerate(v.bezier_points):p.radius=[1.03,.987,.68,.014][min(j,3)]
  ob.data.bevel_depth=.024;ob.data.bevel_resolution=3
 hair=[stitchmat('乌发'+str(i),col,.53,.045)for i,col in enumerate(((.008,.005,.004),(.018,.011,.01),(.027,.019,.016),(.037,.027,.021)))]
 for i in range(485):
  dx=rng.uniform(-.075,.075);y0=rng.uniform(.103,.139);x0=rng.uniform(-.027,.015)
  lx=rng.uniform(.294,.397);off=rng.uniform(-.035,.033);p=[]
  for j in range(11):
   t=j*.1
   x=dx*(.69+.33*math.sin(3.4*t))-.004*x0+t*off+.008*math.sin(t*5+dx*38)
   y=y0+.05*t*t+off*.16+math.cos(dx*48+4*t)*.004
   z=.17-t*lx
   p.append((x,y,z))
  chains.append((p,rng.uniform(.00052,.00146),rng.choice([0,0,1,1,1,1,2,2,3])))
 escutcheon(chains,'发尾 · 散丝',head,hair,True)
def quilt():
 # Multi-layer linen with narrow stitched bands, folded side and an irregular hem.
 linen=stitchmat('素缎外被',(.244,.148,.074),.86,.17)
 underlay=stitchmat('麻被里衬',(.466,.358,.223),.9,.21)
 thread=stitchmat('缎被灰青锁边',(.024,.069,.068),.65,.25)
 n,m=82,97;v=[];poly=[];grp=[]
 for i in range(n):
  u=i/(n-1);p=-1+2*u
  for j in range(m):
   q=j/(m-1);x=-.72+.526*p
   z=.491+(.387+.033*q**2)*math.exp(-((abs(p)/.8)**6))+.016*math.cos(21*p+8*q)+.012*math.sin(16*q+11*p)+.008*math.cos(25*p-46*q)
   z+=.029*math.exp(-((q-.91)/.048)**2)
   y=-.472+1.411*q+.052*math.cos(8*p)*q**6+.098*math.exp(-((p+.51)/.36)**2)*q**6
   if q<.081:z-=.183*(1-q/.081)**1.31
   v.append((x,y,z))
   if i and j:
    s0=i*m+j;poly.append((s0-m-1,s0-1,s0,s0-m));grp.append(2 if j in (86,87,90,93,94)or i in (3,5,76,77)else 1 if j>=85 else 0)
 me=bpy.data.meshes.new('褶面');me.from_pydata(v,[],poly)
 me.polygons.foreach_set('use_smooth',[True]*len(poly))
 for ma in [linen,underlay,thread]:me.materials.append(ma)
 me.polygons.foreach_set('material_index',grp)
 o=add('被子 · 翻边',me);cutscale(o,1,177)
def sickroom():
 # The speaker in the doorway is a retainer. Remove the government's armour, livery and plume.
 ten=O['演员10'];attire=[]
 for o in list(s.objects):
  p=o
  while p.parent:p=p.parent
  if p!=ten:continue
  if o.name.startswith(('盔','铜钉','护颊','甲片','护心镜','领甲','肩铠','肩甲')):
   o.hide_render=True;o.hide_viewport=True
  if o.name.startswith(('交领袍','袍缘','小袖','袖','肩线','滚边','合襟','系带','领缘','护臂','绶','内襟','颈甲')):
   o.data=o.data.copy();o.data.materials.clear()
   o.data.materials.append(stitchmat('随从 · 靛蓝衣',(.019,.032,.058),.72,.12))
 a=O['头颈.002'];oval3('执事黑巾',a,(0,.016,.204),(.124,.133,.083),(.012,.019,.034,1),30)
 oval3('帽结',a,(0,.091,.252),(.067,.066,.063),(.014,.018,.029,1),26)
 for j in (1,-1):
  arc1('巾尾',a,[(0,.143,.256),(.042*j,.167,.143),(.086*j,.144,.087),(.052*j,.178,.011)],.023,stitchmat('衣带蓝灰',(.023,.038,.054)),[1,1,.84,.68])
 h=O['头颈'];a=O['演员06'];t0=O['躯干']
 face=next(x for x in h.children if x.get('portrait',''))
 lid=face.data.shape_keys.key_blocks['闭眼']
 quilt()
 extra=lamp('榻前 · 低灯',(-.208,.417,1.409),0,(1,.51,.23),.31,kind='POINT')
 for a1,u in ((1,10),(40,9),(79,11),(80,4),(177,4),(178,0)):ins(extra.data,'energy',u,a1)
 for f in range(1,178):
  s.frame_set(f)
  # The pivot is the waist. The head rests on the cushion. Feet point towards the door.
  t=(f-1)/78
  move(a,(-.732,.604,-.18),f);spin(a,(0,0,-3),f)
  spin(t0,(-83-.6*math.sin(t*5.1),0,0),f)
  spin(h,(4+2*math.sin(4*t),2,14+7*smooth(t,.312,.65)),f)
  ins(lid,'value',.977+.023*math.cos(9.4*t),f)
  for j in ('','.001'):
   spin(O['膝上'+j],(-89,0,0),f);spin(O['胫'+j],(-.5,0,0),f)
   spin(O['肩'+j],(-6,(-1 if j else 1)*3,0),f)
   spin(O['肘'+j],(-4,0,0),f)
  if f<=79:
   a8=O['演员08']
   move(a8,(.168+.1*smooth(t,.73,1),1.057-.183*smooth(t,.68,1),0),f)
   spin(a8,(0,0,-77+21*smooth(t,.74,1)),f)
   spin(O['躯干.001'],(34-18*smooth(t,.65,.98),0,0),f)
   spin(O['头颈.001'],(20-9*smooth(t,.66,.94),-4,18*smooth(t,.62,.98)),f)
   lens(f,(-.082+.21*t,-1.047+.025*t,2.902-.138*t),(-.32+.145*t,1.104,1.022+.174*smooth(t,.619,1)),41-t*1.4)
  else:
   lens(f,(.103,-2.86+.11*(t-1),1.36),(-.06,-.21,1.317),49+.5*t)
def reshoot(pl):
 global s,O,meta
 root=base/'sets'/pl;prev=root/'cinema';old=read(prev/'scene_binding.json');meta=read(root/'scene.json')
 master=prev/old['file'];assert old['digest']==sha(master)
 batch=read(prev/'batch.json')
 assert all(sha(base/k)==h for k,h in batch['hashes'].items())
 assert batch['model']==old['binding']['model']==meta['model']
 bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False)
 s=bpy.context.scene;O=s.objects;s.frame_set(1)
 architecture(pl);folds()
 if pl=='stop':
  waiting();parcel()
 else:sickroom()
 s.frame_set(1)
 d=root/'nuit';d.mkdir(exist_ok=True)
 if mode=='seal':
  dest=d/'cinema';dest.mkdir(exist_ok=True);file=dest/(pl+'_夜戏重排.blend')
  assert not file.exists()
  shutil.copyfile(root/'scene.json',d/'scene.json')
  s['源工程']=old['digest'];s['重拍']='床褥与灯色。病榻对白和店内递包袱重新表演。'
  bpy.context.preferences.filepaths.save_version=0
  s.render.filepath='//夜戏输出/'
  spp=int(os.environ.get('SPP','14'));s.cycles.samples=spp
  bpy.ops.wm.save_as_mainfile(filepath=str(file),copy=True,compress=True,relative_remap=True)
  nsig=old['binding']|dict(parent=old['digest'],source_script=sha(Path(__file__)),spp=spp)
  save(dest/'scene_binding.json',dict(binding=nsig,file=file.name,digest=sha(file),meshes=sum(o.type=='MESH'for o in s.objects)))
  batch['spp']=spp;batch['hashes'].update({k:sha(base/k)for k in ['cabins.py','touchU.py','renderS.py']})
  save(dest/'batch.json',batch);return
 assert mode=='test'
 gpu();batch_mesh(s)
 out=d/os.environ['TAKE'];out.mkdir(exist_ok=True)
 sel=([39,115,189,256,342,382,415,440,471,502]if pl=='stop'else[4,41,77,91,133,221,731,1109,1399])
 for f in (map(int,os.environ['SHOW'].split(','))if os.environ.get('SHOW')else sel):
  s.frame_set(f);s.render.filepath=str(out/('%04d.jpg'%f))
  bpy.ops.render.render(write_still=True)
for pl in places:reshoot(pl)
