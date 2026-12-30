def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def spent(r,k,fr,to):
 mv=r['moves'].get(str(k),'idle')
 def imp(t):
  duration=(to-fr+1)/24;speed=duration if mv not in attacks else min(duration,.94)
  start=max(0,(duration-speed)*(.29 if mv not in ('throw','shoot')else .4))
  return min(1,max(0,(t*duration-start)/max(.01,speed)))
 return imp
attacks={'swing','throw','thrust','return','catch','order','shoot','dodge','kick','recoil','slam','halberd','break','slash','spill','fall','drop'}
def reveal(o,l,r,at=None):
 l=int(l);r=int(r)
 props.append((o,l,r));return o
def arrow(P,a,b,th=.009):
 v=Vector(b)-Vector(a);o=bone('羽箭',P,a);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 L=v.length
 rod('箭杆',o,(0,0,0),(0,0,L),th,'B29768')
 for g in range(3):
  h=oval('箭羽',o,(cos(g*2*pi/3)*.011,sin(g*2*pi/3)*.011,.103),(.012,.006,.084),'E7DED2')
  h.rotation_euler.z=g*2*pi/3
 rod('箭镞',o,(0,0,L-.055),(0,0,L+.02),.021,'6F7372',.001,5)
 return o
def dagger(p,orig):
 q=bone('绿鞘短剑',p,orig)
 rod('鞘',q,(0,0,-.116),(0,0,.161),.026,'213F36',.034)
 rod('剑柄',q,(0,0,.162),(0,0,.311),.021,'392B24')
 for z in [-.126,.157,.175,.311]:rod('短剑吞口',q,(0,0,z),(0,0,z+.019),.037,'BB9351',.038)
 rod('护手',q,(-.077,0,.162),(.077,0,.162),.011,'AB8249')
 return q
def weapon(p,use,pre=True):
 b=bone(use,p,(0,0,-.073));L={'猎叉':.88,'短戟':.56,'枪':1.45,'矛':1.39,'刀':.76,'狼牙棒':.75,'匕首':.21}[use]
 q=-.59 if L>1 else -.33 if use in ('猎叉','短戟')else -.093
 rod('兵器柄',b,(0,0,q),(0,0,L-.126),.017 if L>1 or use=='短戟'else .022,'6B412C' if use not in ['刀','匕首']else 'CED5D3')
 if use=='狼牙棒':
  rod('铁棒',b,(0,0,.23),(0,0,.691),.086,'48392F',.073)
  for z in range(5):
   for a in range(5):
    x=cos(a*1.256);y=sin(a*1.256)
    rod('铁刺',b,(x*.062,y*.062,.29+.083*z),(x*.151,y*.151,.321+.083*z),.024,'868381',.002,5)
 else:rod('刃尖',b,(0,0,L-.16),(0,0,L+.025),.035,'B9C7CE',.001,6)
 for a in [-1,1]:
  if use in ['猎叉','短戟']:
   if use=='猎叉':
    rod('侧刃',b,(0,0,L-.26),(a*.122,0,L-.201),.016,'BCBDA8')
    rod('侧刃尖',b,(a*.122,0,L-.201),(a*.116,0,L-.01),.016,'D0CDC2',.001)
   else:
    cable('侧刃',b,[(.002,0,L-.261),(.095*a,0,L-.23),(.088*a,0,L-.14)],.014,'ADAEAA')
    cable('侧刃尖',b,[(.104*a,0,L-.337),(.127*a,0,L-.207),(.089*a,0,L-.086)],.027,'CBD1CC',[.031,1,.02])
  if use in ['刀','匕首']:rod('护手',b,(0,0,.065),(a*.083,0,.065),.013,'CCA258')
 if use=='枪' and pre:
  for j in range(9):
   a=2*pi*j/9;rod('红缨',b,(sin(a)*.017,.017*cos(a),L-.145),(sin(a)*.045,-.061+.021*cos(a),L-.375-.041*cos(a)),.021,'A82117'if j%2 else 'B92F24',.005,6)
 return b
def prop(r,k,fig,fr,to):
 root,body,head,limbs=fig;mv=r['moves'].get(str(k),'idle');sid=r['sid']
 scale=spent(r,k,fr,to)
 t0=fr+round((to-fr)*.55)
 if k==8 and sid in ['c05','c06','c29','c30','c31']:
  if sid in ('c05','c06'):reveal(arrow(body,(-.32,.602,.492),(-.16,.028,.416)),fr,to)
  else:reveal(arrow(body,(-.32,-.581,.491),(-.16,-.04,.416)),fr,to)
 if k==3 and sid in ['e16','e16a','e16b','e17']:
  reveal(arrow(body,(-.493,.719,.741),(-.169,.114,.374)),fr,to)
 if k==7 and sid=='c03':
  reveal(arrow(limbs[1][2],(.002,0,-.461),(.001,0,.355)),int(fr+.29*(to-fr)),to)
 if k==7 and sid=='c04':
  a=Vector((-1.11,-1.89,2.08));b=Vector((.953,-2.388,2.014));arrowflight(fr,to,a,b,11)
 if k==12 and sid=='e15':arrowflight(fr,to,Vector((-2,-1,1.41)),Vector((-.706,-.071,2.043)),7)
 if k==4 and sid=='a32':
  disk=reveal(rod('铁八卦',None,(0,0,0),(0,0,.03),.148,'45423A',N=8),fr,to)
  for d,pos in [(0,(.35,.144,1.2)),(.32,(.42,.275,1.26)),(.59,(2.37,1.72,1.36)),(.79,(2.58,1.85,.059)),(1,(2.58,1.85,.019))]:key(disk,int(fr+d*(to-fr)),pos,(27*sin(pi*d),16*sin(pi*d),d*1080))
 if k==6 and sid=='c11a':
  broom=reveal(rod('扫帚',limbs[1][2],(0,.074,-1.093),(0,-.05,.27),.019,'875634'),fr,to)
  for i in range(10):rod('柴束',broom,(0,0,.079),(.021*(i-4),.03*cos(i),-.177),.014,'AC8457')
 if k==8 and sid in ('c32','c33'):
  reveal(rod('裹布',body,(-.174,-.098,.44),(-.076,-.126,.302),.042,'DFD4C6'),fr,to)
  if sid=='c32':reveal(arrow(None,(-.675,-.94,.033),(.069,-.88,.024)),fr,to)
 if k==3 and sid in ('c10','c11'):
  plaque=reveal(bone('腰牌',limbs[1][2],(0,0,-.136)),fr,to)
  rod('丝绳',plaque,(0,0,.086),(0,0,-.041),.004,'862F24')
  block('铜扣',plaque,(0,0,-.092),(.095,.014,.142),'A37E42')
  for v in range(4):block('铭文',plaque,(0,-.009,-.047-v*.026),(.048,.004,.012),'473627')
 if k==6 and sid=='c39':reveal(tea(None,(-.066,-.141,.729),'8F8568',False),fr,to)
 if k==3 and sid=='c41':reveal(tea(None,(-2.091,1.376,.809),'8F8568',2),fr,to)
 if sid in ('c24','c26')and k in (2,3,5):
  q=reveal(dagger(limbs[0][2],(.001,-.007,-.277)),fr,to);q.rotation_euler.y=.011
 if k==2 and sid=='a41':
  q=reveal(bone('金器',None,(-.133,-2.332,.011)),fr,to)
  loft('金壶',q,(0,0,0),[(.001,.063,.063),(.093,.081,.081),(.147,.06,.06),(.182,.023,.023),(.189,.034,.034)],'C79742',24)
  c=tea(q,(.176,0,0),'CE993D',False);c.scale=(.7,.7,.85)

 if k==9 and sid in ('d16','d23','d28'):
  reveal(block('公文',limbs[0][2],(0,0,-.114),(.148,.02,.287),'E8CAA5'),fr,to)
 if k==6 and sid=='f20':
  bowl=reveal(tea(None,(-.1,.043,.729),'93735C',False),fr,to)
  for i,o in enumerate([0,.28,.5,.67,.79,1]):
   lift=ease((o-.27)*2.34)
   key(bowl,round(fr+(to-fr)*o),(-.1+.03*lift,.043-.193*lift,.729+.087*lift+.125*sin(pi*lift)),(0,180*lift,0))
  return
 if k in (2,3) and mv=='drop':
  for j,c in enumerate([-1,1]if k==2 else [1]):
   w=weapon(None,'短戟'if k==2 else '枪')
   reveal(w,fr,to)
   x,y,ang=r['actors'][str(k)][:3];start=fr+int((to-fr)*(.13+.37*(k==3)+.09*j));length=min(11,to-start)
   for f in [fr,*range(start,start+length,2),start+length,to]:
    h=min(1,max(0,(f-start)/length));lift=h*h
    key(w,f,(x+.29+.167*h,y-.25*c-.29*h,1.09-1.038*lift),(23+67*h,12*c*(1-h),ang+19*h))
  return
 if mv=='shoot':
  b=reveal(bone('角弓',limbs[1][2],(0,-.014,-.058)),fr,to)
  cable('弓背',b,[(0,.13,-.63),(0,.116,-.49),(0,-.061,-.35),(0,0,0),(0,-.061,.35),(0,.116,.49),(0,.13,.63)],.019,'7E4B2E',[.33,.74,1,1.07,1,.74,.33])
  # Each limb tip follows the string's anchor, the central nock follows the draw hand.
  ends=[]
  for a in (-1,1):
   limb=rod('弓弦',b,(0,0,0),(0,0,1),.0024,'DDC79F')
   ends.append((a,limb))
  missile=reveal(arrow(b,(0,0,0),(0,-.819,.008),.0069),fr,to)
  last=to
  for f in range(fr,to+1):
   t=(f-fr)/(to-fr);h=scale(t)
   drawn=ease((h-.02)/.36)*(1-ease((h-.415)/.116))
   release=ease((h-.415)/.113)
   nock=Vector((.02+.117*drawn,.178+.329*drawn,.046+.063*drawn))
   for a,obj in ends:
    tip=Vector((0,.126,.628*a));d=nock-tip
    obj.location=tip;obj.rotation_euler=d.to_track_quat('Z','Y').to_euler('XYZ',obj.rotation_euler);obj.scale=(1,1,d.length)
    for field in ('location','rotation_euler','scale'):obj.keyframe_insert(field,frame=f)
   missile.location=nock+Vector((0,-.188*release,.001));missile.keyframe_insert('location',frame=f)
   if h>.491 and last==to:last=f
  props[-1]=(missile,fr,last)
  if sid=='c02':
   xx,yy,an,*rest=r['actors'][str(k)]
   a=Vector((xx+.542*sin(radians(an)),yy-.542*cos(radians(an)),2.01 if rest else 1.387))
   dst=Vector((-1.311+(k%3-1)*.202,-1.587+.273*sin(k),2.188+.12*sin(k*.39)))
   direction=(dst-a).normalized()
   ar=reveal(arrow(None,a-.512*direction,a+.24*direction,.007),last,min(to,last+8))
   key(ar,last,a-.512*direction);key(ar,min(to,last+8),dst-.695*direction)
  return
 if k==7 and sid=='c19':
  # Two scabbards are supported by the tabletop.
  for num in (0,1):
   d=reveal(dagger(None,(-2.075,1.609+.136*num,.847)),fr,to)
   d.rotation_euler.y=pi*.5
   for i in range(6):
    rod('金错纹',d,(-.012,-.028,-.09+i*.036),(.012,-.028,-.09+i*.036),.00165,'B28D5C')
  knife=reveal(weapon(limbs[1][2],'匕首'),fr,to)
  knife.rotation_euler.y=-2.844
 if mv=='pair':
  for j in [0,1]:
   if mv=='pair' or not j:
    d=reveal(dagger(limbs[j][2],(0,-.013,-.047)),fr,to);d.rotation_euler.x=.54 if mv=='pair' else .29
   else:
    d=reveal(weapon(limbs[j][2],'匕首'),fr,to);d.rotation_euler.y=1.47
 if mv in ['bound','kick','break']:
  for u,v,p,th,sh in limbs:
   b=reveal(rod('绳缚',v,(0,0,-.301),(0,0,-.26),.079,'8C602D'),fr,t0 if mv=='break' else to)
 if k==6 and sid in ('a24','a25'):
  ck=reveal(bone('受伤的小鸡',body,(.019,-.401,.293)),fr,to)
  oval('小鸡',ck,(0,0,0),(.116,.084,.092),'736353')
  for j in [-1,1]:
   for l in range(12):
    a=.031*sin(l*1.3)
    oval('翅羽',ck,(-.038+l*.011,.06*j+sin(l*.369)*.016,-.036-.0031*l+a),(.028,.011,.056 if j==-1 else .038),['483628','694939','402721','9A7154'][l%4]).rotation_euler.y=-.435
   for l in range(4):
    oval('尾羽',ck,(.092+l*.014,j*.026,.029+l*.016),(.028,.012,.073),'382E21').rotation_euler.y=.817
  cable('护翅布',ck,[(-.071,-.066,.014),(-.03,-.095,-.002),(.011,-.103,-.023),(.039,-.091,-.063),(.012,-.043,-.077)],.015,'E7DBBC')
  for j in range(4):oval('鸡冠',ck,(-.113+j*.018,-.01,.149+.005*sin(j)),(.014,.012,.017),'A33C24')
  oval('鸡头',ck,(-.083,0,.101),(.048,.047,.056),'857665')
  rod('鸡喙',ck,(-.121,-.012,.106),(-.165,-.016,.097),.018,'BD9251',.002)
  oval('鸡眼',ck,(-.105,-.04,.114),(.007,.007,.007),'251E17')
  return
 if k==7 and sid=='b16':
  packet=reveal(oval('圆包',None,(-1.99,1.781,.93),(.145,.164,.119),'603832'),fr,to)
  for j in range(14):
   a=pi*j/7
   cable('帛褶',packet,[(.146*cos(a),.165*sin(a),-.008),(.124*cos(a),.134*sin(a),.067),(.052*cos(a+.18),.053*sin(a+.18),.111),(.019,.007,.144)],.0089,['5B302B','4F241F','6F3E32'][j%3],[.18,.76,1,.32])
  oval('结扣',packet,(.017,.007,.136),(.044,.035,.027),'452523')
  for i in (-1,1):cable('帛结',packet,[(.017,.007,.14),(.065*i,.019,.19),(.105*i,.03,.177),(.051*i,.031,.14),(.018,.012,.14)],.0147,'713C34',[1,1,.76,.65,.54])
  hat=bone('乌纱',packet,(-.101,.143,.03));hat.rotation_euler.y=-.517
  loft('乌纱帽',hat,(0,0,0),[(-.08,.123,.119),(-.038,.153,.136),(.04,.147,.134),(.09,.129,.101),(.099,.062,.071)],'1B181B',44)
  for i in (-1,1):oval('帽翅',hat,(i*.18,.044,.031),(.151,.024,.011),'262326')
  for f,p in [(fr,(-2.134,1.79,1.31)),(fr+8,(-2.06,1.75,1.03)),(fr+15,(-2,1.6,.991)),(to,(-1.933,1.53,.976))]:key(packet,f,p)
 if k==4 and sid in ('a36','a38','a39')or k==3 and sid=='a39':
  pot=reveal(bone('金壶',limbs[0][2],(0,0,-.061)),fr if k==4 else t0+1,t0 if sid=='a39'and k==4 else to)
  loft('金壶',pot,(0,0,0),[(0,.045,.045),(.022,.057,.057),(.083,.072,.072),(.131,.046,.046),(.166,.025,.025),(.18,.043,.043)],'D39C46',32)
  cable('壶嘴',pot,[(.06,0,.049),(.087,0,.083),(.098,0,.144),(.132,0,.17)],.016,'DCB85A')
 for ix,(_,_,p,_,_) in enumerate(limbs):
  use=''
  if k==2 and pl!='home'and (mv in ('halberd','guard','thrust','swing','slash')or sid in ('b22','b23','b24','d23','d24')):use='猎叉' if pl in ('grove','yard')else '短戟'
  if k==2 and sid=='a26'and ix==0:use=''
  if k==3 and ix==1 and pl not in ('yard','home')and (mv in ['guard','return','thrust','swing','feint','slash']or sid in ('b25','b26','d23','d24')):use='猎叉' if pl=='grove'else '枪'if sid<'d32'else'矛'
  if k>=9 and ix==1 and mv in ('guard','slash','thrust','order','swing'):use='狼牙棒'if sid=='e14'and k==10 else '矛'if mv in ('thrust','guard')else '刀'
  if k==7 and ix==1 and mv=='slash':use='刀'
  if mv in ['paper','bowl','drink']and ix==1:use=mv
  if not use:continue
  if k==9 and sid=='d30' and ix==1:use='刀'
  if use=='paper':
   b=reveal(block('密令',p,(.081,-.049,.009),(.214,.004,.245),'E2D2B8'),fr,to)
   for v in range(6):
    for j in range(7 if v else 4):
     if j==3 and v==1:continue
     block('墨字',b,(-.064+.026*v,-.0035,.081-j*.023),(.009+.002*sin(v+j),.002,.009+.003*cos(j)),'473D32')
   block('印泥',b,(-.071,-.004,-.067),(.04,.002,.042),'8B2818')
   block('印白',b,(-.071,-.0052,-.067),(.033,.001,.036),'D7AD8C')
  elif use in ('bowl','drink'):
   b=reveal(tea(p,(.045,-.036,-.109),'83705C'),fr,to)
   if use=='drink':
    for j in range(5):key(b,round(fr+j*(to-fr)/4),rot=(-39*sin(pi*j/4)**2,0,0))
  else:
   b=reveal(weapon(p,use),fr,to)
   for f in [*range(fr,to,3),to]:
    t=(f-fr)/(to-fr);h=scale(t);v=sin(pi*ease((h-.04)/.905));side=1 if ix==0 else -1
    if mv in ['return','thrust','feint'] and k==3:
     rot=(80+10*v,3*cos(h*pi),-8+12*v)
     if sid=='b24':rot=(90,0,0)
     if mv=='feint':rot=(99+13*t,8,-172)
    elif mv in ('swing','slash','halberd','order','thrust'):rot=(15+66*v,side*(21-39*v),side*39*sin(2*pi*h))
    else:rot=(17+8*sin(4*t),side*9,0)
    if sid=='d30'and k==9:rot=(20+61*v,-44+69*v,0)
    key(b,f,rot=rot)
def arrowflight(fr,to,a,b,d):
 start=fr+int((to-fr)*.38);end=min(to,start+d)
 v=(b-a).normalized()
 o=reveal(arrow(None,a-.65*v,a+.04*v),start,end+2 if end+2<=to else end)
 key(o,start,a-.65*v);key(o,end,b-.65*v)
