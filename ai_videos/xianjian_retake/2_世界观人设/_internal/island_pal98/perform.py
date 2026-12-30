"""一套隐藏可开关实尺替身与摄影机。位置和接触坐标来自当前工程的米制空间。"""
from ecology import *
from mathutils import Matrix,Euler
def origin(scene,u,v):return tuple(place(scene,u,v)[:2])
def setups(R):
 persons=[];sequence={};R.zone('blocking','18 · 人体尺度与场面调度（勘景专用）')
 holder=R.areas['blocking']
 hues=[mat('替身 · '+n,c,.564,style='linen')for n,c in [('丹砂','AB352C'),('水蓝','117FAC'),('赭黄','CD8026'),('苍玉','228169')]]
 eye=mat('替身 · 眉心','F1EBCA',.48)
 def use(key,title):
  nonlocal group
  group=key;R.group(key,key+' · '+title)
 def mime(where,angle,cm=174,action='站',num=0,z=.0,mark=None):
  x,y=where;unit=cm/174;hue=hues[num%4]
  heading=math.radians(angle);spin=Matrix.Rotation(heading,3,'Z')
  offset=Vec((x,y,z));M=spin;pose=Euler((0,0,heading))
  if action=='坐':offset.z+=.512-.424*unit
  if action=='卧':
   # Local +z becomes -world X, face upward. The pillow supports the elevated head.
   M=Euler((pi/2,0,pi/2)).to_matrix()
   M=Matrix(((0,0,-1),(-1,0,0),(0,1,0)))
   pose=M.to_euler()
  def world(a):return offset+M@Vec(a)*unit
  pts={}
  def ball(key,xyz,r,material=None):
   p=world(xyz);pts[key]=list(p)
   return R.ball(key,*p,*(Vec(r)*unit),material or hue,pose,16,10)
  def rod(n,a,b,r,t):R.rod(n,world(a),world(b),r*unit,hue,t*unit,N=14)
  sitting=action=='坐';rest=action=='卧';kneel=action=='跪'
  hips=.525 if sitting else .51 if kneel else .918
  neck=hips+.565;head=hips+.695
  hx=.082 if action=='取瓶'else 0
  pitch=.093 if action=='步'else .12 if kneel else .026
  if rest:pitch=.018
  ball('胯部',(0,0,hips),(.152,.119,.134))
  rod('腰',(0,0,hips),(0,pitch*.511,hips+.247),.119,.138)
  ball('上身',(0,pitch*.632,hips+.331),(.171,.111,.246))
  ball('双肩',(0,pitch,hips+.48),(.215,.107,.097))
  rod('颈项',(0,pitch,neck-.086),(0,pitch,neck+.1),.069,.062)
  lift=.102 if rest else 0
  ball('头部',(0,pitch+.015+lift,head),(.088,.102,.127))
  ball('眉心',(0,pitch+.112+lift,head+.012),(.047,.014,.017),eye)
  for side in [-1,1]:
   a='左'if side<0 else'右'
   dx=.092*side;bh=(dx,0,hips)
   if sitting:
    knee=(dx,.398,.444);ankle=(dx,.439,.004)
   elif kneel:
    knee=(dx,.167,.116);ankle=(dx,-.209,.089)
   else:
    dy=.239*side if action=='步'else -.056*side
    knee=(dx,.062+dy*.535,hips-.427);ankle=(1.17*dx,dy,.085)
   ball(a+'膝',knee,(.066,.068,.071));rod(a+'大腿',bh,knee,.086,.063)
   rod(a+'小腿',knee,ankle,.062,.039)
   ball(a+'足',(ankle[0],ankle[1]+(-.067 if kneel else .067),(-.032 if sitting else .05)),(.052,.132,.05))
   shoulder=(.168*side,pitch,hips+.476)
   elbow=(.242*side,pitch+.032,hips+.164);palm=(.223*side,pitch+.158,hips-.136)
   if sitting or kneel:elbow=(.243*side,pitch+.027,hips+.185);palm=(dx,.337,hips+.086)
   if action in ('捧盒','持锤'):
    elbow=(.24*side,.019,hips+.173);palm=(.125*side,.327,hips+.179)
   if action=='步':
    elbow=(.229*side,.024-.142*side,hips+.181);palm=(.217*side,.14-.294*side,hips-.071)
   if action=='取瓶'and side==1:
    elbow=(.201,.318,hips+.421);palm=tuple(M.transposed()@(Vec(mark)-offset)/unit)
   if action=='卧':
    elbow=(.237*side,0,hips+.182);palm=(.21*side,.034,hips-.134)
   ball(a+'肘',elbow,(.048,.052,.056));rod(a+'上臂',shoulder,elbow,.067,.049)
   rod(a+'前臂',elbow,palm,.053,.031);ball(a+'掌',palm,(.044,.056,.068))
  if action=='捧盒':
   c=world((0,.323,hips+.172));R.block('手持小匣',*c,.239*unit,.186*unit,.151*unit,'cedar',.009,pose)
   pts['物品']=list(c)
  if action=='持锤':
   c=world((.12,.512,hips+.573));R.block('破阵锤头',*c,.361,.143,.161,'ore',.02,pose)
   R.rod('锤柄',world((-.145,.29,hips+.117)),c,.034,R.M['cedar'],N=12)
  info=dict(area=group,action=action,height=cm/100,origin=list(offset),degrees=angle,colour=hue.name,joints=pts)
  if mark:info['target']=list(mark)
  persons.append(info);return pts
 group=None
 use('stonegate','宫门内外 · 携匣进门与转身')
 mime((-.276,.164),0,176,'捧盒');mime((.667,-1.58),35,161,'步',1)
 use('hallway','长廊相遇与错身')
 mime((-.444,5.39),-11,176,'步',2,.014);mime((.435,6.652),179,165,'步',1,.014)
 use('palace','三人相遇与拜礼')
 mime((-6.967,14.28),90,163,'跪',1,.158)
 mime((-6.97,16.52),90,176,'跪',2,.158)
 mime((-3.19,16.074),99,168,'站',0)
 mime((.36,13.81),-64,175,'站',2);mime((2.06,14.19),106,161,'站',1);mime((1.37,15.64),163,168,'站',3)
 use('pill','丹房取瓶 · 下层第五列')
 flasks=[o for o in R.scene.objects if o.get('part')=='pill.pharmacy' and o.name.startswith('白玉药瓶')and center(o).z<1.64]
 bottle=min(flasks,key=lambda o:abs(center(o).x+5.04))
 a=center(bottle);grip=(a.x,a.y-.078,a.z+.023)
 mime((a.x-.179,a.y-.633),0,173,'取瓶',0,.0,grip)
 mime((a.x+1.08,a.y-1.96),35,162,'捧盒',1)
 use('clearwell','跨水阶、池侧转身')
 mime((4.276,31.241),178,162,'站',1,.215)
 mime((6.599,29.378),54,174,'站',2)
 use('vow','榻前坐与侧卧 · 同一张实体竹簟')
 mime((-.622,24.774),180,172,'坐',2)
 mime((-.598,23.38),0,163,'站',1,.012)
 use('recline','卧姿单独检查')
 mime((-.527,25.283),0,171,'卧',3,.632)
 use('courtyard','双像间相遇与过桥入宫')
 mime((3.16,-10.677),-9,175,'步',2,-.009)
 mime((3.498,-8.661),168,163,'站',1,.011)
 mime((2.061,-7.966),199,169,'捧盒',0,.012)
 use('lotuslake','长桥反向双人错身')
 mime((3.096,-28.6),1,163,'步',1,.021)
 mime((3.998,-27.2),177,175,'捧盒',0,.021)
 use('tomb','墓道交接与祭奠')
 mime((.897,36.153),0,161,'跪',1,-.01);mime((2.21,35.916),28,176,'站',0,-.013)
 use('landing','泊船携物与双人上岸')
 mime(origin(15,74,30),0,174,'捧盒',0,-.071)
 mime(origin(15,75,26),180,168,'站',1,-.023)
 use('path','山路侧身交会')
 mime(origin(16,116,64),0,172,'步',2,-.0195)
 mime(origin(16,118,62),180,164,'捧盒',1,-.0195)
 use('forest','桃花林中转身')
 mime(origin(17,61,16),-82,176,'步',2);mime(origin(17,63,16),96,162,'站',1)
 use('spark','树桩前的花径 · 雷落前的对面站位')
 mime(origin(17,116,49),-82,176,'步',2);mime(origin(17,119,49),96,162,'站',1)
 use('willow','池岸与老桩 · 掩蔽距离')
 mime(origin(17,123,53),-79,174,'站',0)
 use('mazepost','四格触发处')
 mime(origin(18,89,25),0,174,'站',1,.097)
 if R.state!='shuiyue_after':
  use('guardianward','持锤姿态与守卫雕像距离')
  mime(origin(18,78.5,44.729),0,175,'持锤',2,.027)
  use('mazeleaf','褐叶落脚')
  mime(origin(18,80,12),24,173,'站',2,-.064)
 use('mercy','独立观音周围的观望位置')
 mime(origin(18,38.5,-9.3),180,175,'站',1,.027)
 holder.hide_render=True;holder.hide_viewport=True
 for c in holder.children:
  if c.name.startswith('recline'):c.hide_render=True;c.hide_viewport=True
 return persons
