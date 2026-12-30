from mathutils import Euler
voice_list=read(base/'voices.json')
def rig_arm(u,v,w,side,f,point,hold=(-2,0,0),roll=0):
 # solve shoulder to wrist with stable outward/downward elbow pole, lengths in metres
 a=Vector(u.location);d=Vector(point)-a;dist=max(.056,min(.602,d.length));direction=d.normalized()
 hint=Vector((side*(.68+roll),.21,-1.003))
 axis=(hint-direction*hint.dot(direction)).normalized()
 d1=(dist*dist+.305**2-.3**2)/(2*dist)
 b=a+direction*d1+axis*math.sqrt(max(.0001,.305**2-d1**2));e=a+dist*direction
 z=Vector((0,0,-1))
 urot=z.rotation_difference(b-a);vrot=z.rotation_difference(e-b)
 wrot=Euler(tuple(map(radians,hold))).to_quaternion()
 for bone_,q in ((u,urot),(v,urot.inverted()@vrot),(w,vrot.inverted()@wrot)):
  # Euler compatibility on each take prevents a full wrist spin at 180.
  bone_.rotation_euler=q.to_euler('XYZ',bone_.rotation_euler)
  bone_.keyframe_insert('rotation_euler',frame=f)
def lips(r,k,f,fr,t,b,mv):
 if k not in blinks:return
 sid=r['sid'];blink,jaw,smile,brow,pain=blinks[k]
 fr0=r['frame']+f-fr
 eyes=((fr0+37*k)%92)
 blink.value=max(0,1-abs(eyes-4)/4)
 if mv=='down' or (mv in ('fall','spill','faint')and t>.56):blink.value=1
 talk=0
 for c in active_voices:
  if c['who']==k and c['enter']<=fr0<c['exit']:
   delta=fr0-c['enter'];charlen=max(1,len(c['words']));dt=(c['exit']-c['enter'])/charlen
   word=c['words'][min(int(delta/dt),charlen-1)]
   if word not in '，？！。；…、':
    talk=(.28+.51*(sin(delta*pi/dt)**2))*(.75+.25*sin(.44*delta+4))*min(1,delta*.67,(c['exit']-fr0)*.67)
 jaw.value=talk
 smile.value=(.7 if sid in ('a22','a23','a25','a26','a09','b03','b05','c16','c17','c20','c22','c23','c24','c25','c41','d02','d03','f18')else -.47 if sid>='d09'or mv in ('down','faint','recoil','guard','turn','throw','slash','thrust','order')else -.14)+.09*b
 grieving=sid in ('b17','c31','d26','d35','d36','d37','e04','e05','e06','e07','e12','e16','e17','e23','e28','e30','e33','e35','f12','f19','f20')and k in (2,3,5,6)
 brow.value=(.614 if grieving else .732 if sid in ('b14','b15','b17','c12','c14','c15','c16','d09','e25','e26')else .22 if talk else .1)*(.81+.16*b)
 pain.value=min(.915,(.49 if grieving or mv in attacks else .04)+(.32 if sid>'d07' and sid<'e27'else .07)*(.74+.21*b)+.153*talk)
 if grieving:smile.value=-.83;blink.value=min(1,blink.value+.17+.09*b)
 if sid in ('c13','c19','c24','c31','c32','d05','e30','f20'):lookdown=9
 elif mv in ('bend','ride','turn'):lookdown=5
 elif sid in ('e26','e28','e31','e33','e35','e36','f04','f12','f19')and k==6:lookdown=-7
 else:lookdown=0
 for eye in lick[k]:key(eye,f,rot=(lookdown+1.5*b,0,3.1*sin((fr0+7*k)*.063)+1.67*sin((fr0+6*k)*.111)))
 for obj in (blink,jaw,smile,brow,pain):obj.keyframe_insert('value',frame=f)
def animate(k,fig,r,fr,to):
 root,body,head,limbs=fig;sid=r['sid']
 a=r['actors'].get(str(k))
 if not a:
  for f in (fr,to):key(root,f,(0,0,-42),sc=.0001)
  if k in horses:
   for f in (fr,to):key(horses[k],f,(0,0,-48),sc=.0001)
  return
 hold_hands(k,r,fr,to)
 x,y,yaw,*aux=a;state=aux[0]if aux else '';prop(r,k,fig,fr,to);detailed(r,k,fig,fr,to)
 mv=r['moves'].get(str(k),'idle')
 sz=.68 if k==15 else .948 if k in [1,5,6,16]else 1.022 if k==2 else 1
 ride=state in ('ride','pillion')
 impact=spent(r,k,fr,to)
 if mv=='drag':
  board=reveal(block('门板',None,(0,0,.04),(.791,2.04,.111),'815137'),fr,to)
  for j in [-1,1]:rod('系索',board,(j*.28,.887,.041),(j*.076,1.684,.886),.012,'78532A')
 delta=2 if mv in attacks or mv in ('walk','leave','drink','feint')or ride or k in blinks and any(c['who']==k for c in active_voices)else 4
 steps=[*range(fr,to,delta),to]
 for f in steps:
  sec=(f-fr)/24;t=(f-fr)/(to-fr);p=sin(pi*t)**2;h=impact(t);b=sin(3.11*sec+.57*k);turn=ease((sec-.16)/min(.73,(to-fr)/42))
  phase=sin(sec*2*pi*1.19);rush=sin(sec*2*pi*1.91);attack=sin(pi*ease((h-.02)/.933))
  sit=1 if state in ['sit','kneel','ride','pillion']else 0
  if mv=='stand':sit=1-turn
  lean=2.6+1.17*b;twist=0;nod=1.62*b;look=3.2*b;dz=0;dx=dy=0;fall=0;ang=yaw
  if r['who']==k:nod+=2.7*sin(sec*8.3);look+=3.1*sin(sec*4.29)
  if mv in ('turn','look','reveal'):look=(1 if k%2 else -1)*24*turn;twist=(1 if k%2 else -1)*13*turn;nod+=-13*turn if mv=='look'else 0
  if mv in ['bow','bend','faint']:lean+=(21*sin(pi*ease(.61*sec)) if mv=='bow' else (52 if mv=='faint'else 39)*turn);nod+=9*turn
  if mv in attacks:
   lean+=12*attack;twist=(72 if mv=='return'else 25)*sin(2*pi*h)*attack
  if mv=='walk':
   travel=(t-.5)*min(2.19,.98*(to-fr)/24);dx=sin(radians(yaw))*travel;dy=-cos(radians(yaw))*travel;dz=.039*abs(phase);twist=-7*phase
  if mv=='leave':dx=-1.43*turn;twist=-31*turn;ang=yaw-86*turn
  if mv in ['recoil','dodge']:dx=-.28*sin(radians(yaw))*attack;dy=.24*cos(radians(yaw))*attack;lean-=28*attack;twist-=38*attack
  if mv in ['down','drag','fall','crawl','spill']:
   fall=ease((h-.17)/.75)if mv in ('fall','spill')else 1;lean=1;twist*=.37
   if mv=='fall':dx-=.32*sin(radians(yaw))*fall;dy+=.22*cos(radians(yaw))*fall
   if mv=='crawl':dx=-.53*t;lean=14+8*abs(phase);nod=-37;fall=-1
  if mv in ['pull','drag'] and sid!='e17':dx=-1.06*ease(t);lean-=13*p
  if mv=='drag':
   ang=90;key(board,f,(x+dx-.851,y,.077),rot=(0,0,90));dz=.123
  if ride:
   gallop=sin(sec*2*pi*1.84)
   extent=.19 if sid in ('c02','c03','c04','e05','e08','e15','e14')else 2.16 if sid in ('e17','e20','e21','d38')else 1.19
   ang1=radians(yaw)
   dx=extent*(t-.5)*sin(ang1);dy=-extent*(t-.5)*cos(ang1)
   if sid in ('e15','e16','e11a','e11b','e16b','e16a')and state=='pillion':
    # offsets and gait must exactly match the shared saddle
    dx=extent*(t-.5)*sin(radians(71));dy=-extent*(t-.5)*cos(radians(71))
   gait=.055*abs(gallop)*(min(extent,.84)/.84)
   dz=1.008+gait
   if state=='pillion':dz+=.02
   if mv in ('mount','slip'):
    q0=ease((t-.14)/.69)
    if mv=='slip':q0=1-q0
    dy-=.653*(1-q0);dx-=.275*(1-q0);sit=q0;dz*=q0
    lean=18*(1-q0)+11;twist=24*(1-q0)
    if mv=='slip':
     fall=.61*ease((t-.66)/.33);lean-=39*fall
   if mv=='spill':
    dz*=1-fall;sit*=1-fall;dx+=cos(ang1)*fall*.91;dy+=sin(ang1)*fall*.91
   if mv in ('faint','rescue'):lean+=6
   elif mv!='spill':lean+=6+5*gallop
  if state=='up':dz=.72
  if k in horses:
   key(horses[k],f,(x+dx-(cos(ang1)*fall*.91 if ride else 0),y+dy-(sin(ang1)*fall*.91 if ride else 0),.51*gait if ride else -43),rot=(0,0,yaw),sc=1 if state=='ride'else .0001)
   if ride:
    for sa,sb,thigh,shin in horselegs[k]:
     c=sin(sec*2*pi*1.84+sa*1.37+(1.23 if sb>0 else -.69))
     amp=min(extent,.94)
     key(thigh,f,rot=(c*29*amp,0,0));key(shin,f,rot=((.3-.65*c)*33*amp,0,0))
  if mv=='feint':
   ang=yaw-150*turn;dx=-.88*turn;lean+=17*turn;look=58*turn
  if mv in ['thrust','return']and not ride:
   if sid in ('b20','b23','b24'):
    ang=86 if sid!='b23'else -94+182*ease((h-.08)/.42)
    dx+=.27*attack-.47*(1-ease(h*3))*(sid=='b23')
    if sid=='b24':dx=-.01;twist=0;lean=5;ang=91
   else:dx+=.17*sin(radians(yaw))*attack;dy-=.18*cos(radians(yaw))*attack
  if sid=='b24':
   if k==7:ang=-90
   if k==3:ang=90;dx=0
   lean=0;twist=0;nod=3.7*b
  if mv=='sink':lean=-21-8*t;twist=-41;nod=13+8*t;look=-36
  if sid in ('a22','a25','a05','d04','d08','b02','c11a','c33')and mv=='bend':lean=16+11*p
  if pl=='bed'and mv=='faint':lean=18+17*p
  if pl=='home'and mv=='bend':lean=14+8*turn
  if sid in ('c31','c32','c30','c29')and k==6:lean=28+14*p;nod=26
  if sid=='c06':lean=-5-5*abs(phase);nod=-45;dz+=.027;look=-28
  if pl=='bed'and k==8 and mv in ('reveal','turn','talk'):look=7*b;nod=17+4*b;twist=3*b
  if pl=='journey' and k==6 and sid=='f12':lean=18;nod=26
  if sid=='d30'and k==9:twist=attack*-31;lean=19*attack
  if sid=='c05'and k==8:dy-=.58*fall
  if sid=='e16a'and k==3:lean=23;nod=7
  if sid=='e16b'and k==3:lean=51;nod=19
  if sid=='e17'and k==3:lean=57+4*b
  if sid=='c33'and k==6:ang=90;lean=-12+5*b
  if sid in ('c27','c28')and k==6:nod=28+9*turn;lean=16
  if sid=='c13'and k in (6,7):nod=19*p+7;look=11*b
  if sid=='c19'and k==7:lean=7;nod=18+7*p
  if sid in ('c29','c30','c31','c32')and k==6:lean=29+6*b;nod=26+4*p
  if sid=='c31'and k==6:look=-38*turn;nod-=28*turn;lean=26-13*turn
  if sid in ('e11a','e11b','e14','e15','e16','e16a')and k==5:lean=13+4*p
  if sid=='e11a'and k==3:twist=-30+14*t;look=-45+19*t;lean=6+4*b
  if sid=='e30'and k==6:twist=-58*turn;look=-28*turn;lean=27+13*turn
  if sid=='f20'and k==6:lean=9+7*p;twist=-3
  if sid=='e13'and k==5:nod=19+6*b;look=-28*turn;twist=-19*turn
  if sid=='e22'and k==6:lean=32*turn+3
  if sid=='d02'and k in (3,6):lean=6+3*p;nod=13*turn
  if sid in ('e20','e21')and k==6:lean=32+11*turn;nod=11
  if sid=='e22'and k==6:lean=24+11*turn;twist=3
  if sid=='e21'and k==8:twist=-23*turn;look=-18*turn
  if mv=='kick':dz=.308*attack;dx+=.111*attack;twist=22*sin(6*h)*attack;lean-=31*attack
  if sid=='d29'and k==9:dx=-.081+.317*ease((h-.452)*2.86);lean=-21*ease((h-.43)*3.86)
  if mv=='slam':lean+=19*attack
  if mv=='drink':lean-=9*p;nod-=24*p
  if state=='kneel' and mv not in ['fall','down','sink']:lean+=7
  if mv=='down':sit=0
  z=dz-.426*sit*sz+(.18 if mv!='crawl' else .173)*abs(fall)
  key(root,f,(x+dx,y+dy,z),(-89*fall,0,ang),sz)
  key(body,f,rot=(lean,0,twist));key(head,f,rot=(nod,2*b,look))
  lips(r,k,f,fr,t,b,mv)
  for j,(u,v,w,q,sh) in enumerate(limbs):
   side=1 if not j else -1;u0=.203*side
   up=9+3*b;el=16+3*b;out=7;leg=0;bend=3;hold=(-3,0,0);point=None
   if sit:leg=88*sit;bend=86*sit;up=22;el=45
   if state=='kneel'and not fall:leg=6 if not j else 86;bend=86 if not j else 90
   if mv in ('walk','leave','pull','feint'):
    leg=side*28*phase;bend=4+max(0,side*phase*29);up=11-side*23*phase
   if mv in ('talk','ask','invite','open','point','beckon','reveal','turn','bow','stand')and(j or mv in ['bow','open','stand']):
    gesture=sin(pi*ease((sec-.11)/min(1.42,(to-fr)/27)))
    up=min(69,up+gesture*(35 if mv!='point'else 57));el=24+24*gesture if mv!='point'else 13;out+=gesture*23 if mv in ['open','invite']else 0;hold=(-gesture*61,0,0)
   if mv in ['clap','reach','rescue','break','pair','paper','offer','bowl','pull','guard']:
    up=36+22*p;el=38+4*phase;out=-10 if mv in ['clap','pair','reach','offer','bowl']else 13
   if mv in ('offer','bowl','reach','pull','rescue','clap','drink','bow','pair','carve','catch'):
    depth=.32+.211*turn;high=.275+.067*turn
    width=.092
    if mv in ('bow','clap'):depth=.385;high=.394+.073*turn;width=.053+.036*phase if mv=='clap'else .05
    if mv in ('offer','bowl','drink'):width=.097;high=.279+.106*turn;depth=.351+.089*p;hold=(-2,-side*23,0)
    if mv=='drink':depth=.285-.105*p;high=.313+.276*p
    if mv=='pull':width=.084;depth=.51-.133*turn;high=.15
    if mv=='pair':width=.112;high=.286+.181*turn;depth=.343+.084*turn
    if mv=='carve':width=.107+.019*b;high=.348+.08*j+.023*phase;depth=.423;nod+=9
    if mv=='catch':depth=.37+.125*turn;high=.461+.022*b;width=.059
    if mv=='rescue':depth=.545;high=.261;width=.159
    if k==6 and sid in ('a24','a25'):width=.083;high=.29;depth=.336
    point=(width*side,-depth,high)
   if mv=='flower'and not j:point=(.142,-.244+.182*turn,.293+.483*turn);hold=(-136*turn,0,0)
   if mv=='slam'and j:up=28+64*sin(pi*ease((h-.06)*2.4));el=24;out=-11
   if mv in ['kick','bound']:point=(.037*side,.175,.103);hold=(24,0,0)
   if mv=='kick':
    kick=sin(pi*ease((h-(.185 if not j else .335))/.426));leg=38*attack+(79 if not j else 69)*kick;bend=59*attack*(1-kick)
   if mv in ['thrust','return','swing','slash','order','throw','halberd','drop','feint']:
    up=33+54*attack+side*12*sin(5*h);el=36-30*attack;out=14
    if mv in ['slash','swing','halberd','throw','order']:up+=34*sin(2*pi*h);out=24+25*side*phase
    if mv=='drop':up=42-33*turn;el=27-18*turn
    if k==3 and mv in ('thrust','return','feint'):
     drive=ease((h-.21)/.33)*(1-ease((h-.62)/.37))
     if sid=='b24':drive=1
     point=((-.073 if j else -.041),-(.367 if j else .055)-.185*drive,.323+.071*drive+.024*side)
     hold=(4,-3,0)
     if mv=='feint':point=(.181*side,.13-.22*j,.088)
     if not ride:leg=side*19*drive;bend=6+21*drive*(side==1)
   if mv=='shoot':
    draw=ease((h-.02)/.36)*(1-ease((h-.42)/.114));high=.388+.096*turn
    if j:point=(-.085,-.554,high);hold=(0,0,0)
    else:point=(.113,-.37+.335*draw,high+.075*draw);hold=(-61,0,-17)
   if k==4 and mv not in ['swing','offer','throw']:up=4;el=11;out=6
   if mv=='bend':up=10+16*p;el=14
   if ride and mv in ('walk','idle','turn','look','faint','spill'):point=(.11*side,-.477,.227+.023*b)
   if sid=='f20'and k==6 and not j:point=(.165,-.53,.355+.116*p);hold=(2,-144*turn,0)
   if mv=='drink':
    point=(.093*side,-.334+.166*p,.358+.235*p);hold=(0,-18*side,0)
   if mv in ('offer','bowl')and pl in ('home','shed','guo','inn','deal','last','bed'):
    point=(.083*side,-.344-.074*p,.508+.033*turn);hold=(0,-7*side,0)
   if sid in ('c13','c24','c26'):point=(side*.109,-.347,.504+.036*turn)
   if sid=='c13'and k==6 and j:point=(-.121,-.344,.531);hold=(-73,-11,0)
   if sid=='c13'and k==7 and not j:point=(.114,-.477,.657-.087*turn);hold=(-13,-4,-7)
   if sid=='c19':point=(side*.111,-.38,.531+.032*phase*j)
   if sid in ('c10','c11')and k==2 and j:point=(-.125,-.436,.42 if sid=='c10'else .24);hold=(8,-8,54)
   if sid in ('c10','c11')and k==3 and j:point=(-.113,-.463,.583 if sid=='c11'else .4);hold=(0,0,-34)
   if sid=='c03'and k==7 and j:point=(-.247,-.433,.5);hold=(0,91,-29)
   if sid in ('a24','a25')and k==6:point=(side*.111,-.317,.239);hold=(-72,side*4,side*-9)
   if sid in ('a38','a39')and k in(3,4):point=(.093*side,-.428,.303)
   if sid in ('b20','b23')and k==3:hold=(-13,-6,0)
   if mv in ('mount','slip'):
    point=(side*.128,-.409,.285+.176*(1-q0));hold=(-76*turn,0,0)
   if mv=='sink':
    point=(-.131+.17*side,-.248,.222-.178*turn);hold=(-32,0,0)
   if sid=='b24':
    if k==3:point=(-.073 if j else -.049,-.524 if j else -.136,.476);hold=(0,0,0)
    if k==7:point=(.049*side,-.404-.044*turn,.481);hold=(0,side*15,0)
   if sid in ('c24','c26')and not j:point=(.132,-.399,.403);hold=(-31,0,0)
   if sid=='c11a'and k==6:
    if j:point=(-.148,-.321,.33)
    else:point=(.075,-.19,.568);hold=(-78,-31,42)
   if sid=='d30'and k==9 and j:point=(-.129,-.256-.259*attack,.51-.143*attack);hold=(-8,0,0)
   if sid=='c19'and k==7:point=(.099*side,-.391+.014*b,.525+.021*phase*j);hold=(0,0,0)
   if sid=='c20'and k==7:point=(.109*side,-.394-.13*turn,.553+.023*p);hold=(-8,0,0)
   point,hold=contact(sid,mv,k,j,(t,p,b,turn,sec,side,x+dx,y+dy,z,ang,fall,sz,lean,twist,point,hold))
   if point is None:
    key(u,f,rot=(-up,-side*out,0));key(v,f,rot=(-el,0,0));key(w,f,rot=(up+el-lean+hold[0],side*out,0))
   else:rig_arm(u,v,w,side,f,point,hold)
   key(q,f,(side*.099,0,.89),(-leg,-side*(4+21*ride),0));key(sh,f,rot=(bend,0,0))
