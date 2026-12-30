import bpy,math,sys,json,hashlib,os
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi,radians
base=Path(__file__).resolve().parent
drama=base.parents[2]
def read(p):return json.loads(p.read_text('utf8'))
allshots=read(base/'timeline.json')
places=read(base/'places.json')
idx={r['key']:r for r in read(drama/'2_世界观人设/_internal/asset_index.json')}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rgba(h):
 return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
def mat(h):
 n='cloth_'+h
 if n not in bpy.data.materials:
  m=bpy.data.materials.new(n);m.diffuse_color=rgba(h);m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=m.diffuse_color
 return bpy.data.materials[n]
def add(n,obj=None,P=None,xyz=(0,0,0)):
 o=bpy.data.objects.new(n,obj);s.collection.objects.link(o);o.parent=P;o.location=xyz
 return o
def loft(n,P,c,rings,h,seg=16,flat=False):
 vs=[];fs=[]
 for j,ring in enumerate(rings):
  z,x,y,*shift=ring
  for k in range(seg):
   a=2*pi*k/seg;vs.append((x*cos(a),y*sin(a)+(shift[0]if shift else 0),z))
   if j:
    b=(j-1)*seg+k;e=(j-1)*seg+(k+1)%seg;fs.append((b,e,e+seg,b+seg))
 fs.extend([tuple(reversed(range(seg))),tuple(range(len(vs)-seg,len(vs)))])
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.materials.append(mat(h))
 if not flat:me.polygons.foreach_set('use_smooth',[True]*(len(fs)-2)+[False,False])
 return add(n,me,P,c)
def oval(n,P,pt,siz,h):
 x,y,z=siz
 return loft(n,P,pt,[(z*sin(j*pi/10),x*cos(j*pi/10),y*cos(j*pi/10))for j in range(-5,6)],h)
def rod(n,P,a,b,r,h,end=None,N=12):
 v=Vector(b)-Vector(a);end=r if end==None else end
 o=loft(n,P,a,[(0,r,r),(v.length,end,end)],h,N)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def block(n,P,c,whd,h):
 a,b,z=whd;o=loft(n,P,c,[(-z/2,a/1.414,b/1.414),(z/2,a/1.414,b/1.414)],h,4,True)
 for v in o.data.vertices:
  x,y=v.co.x,v.co.y;v.co.x=a/2*(1 if x>0 or y>b*.1 else -1);v.co.y=b/2*(1 if y>b*.1 or x<-.1*a else -1)
 # corners in increasing azimuth
 for j,v in enumerate(o.data.vertices):v.co.x=[1,1,-1,-1][j%4]*a/2;v.co.y=[-1,1,1,-1][j%4]*b/2
 return o
def key(o,f,xyz=None,rot=None,sc=None):
 if xyz!=None:o.location=xyz;o.keyframe_insert('location',frame=f)
 if rot!=None:o.rotation_euler=tuple(map(radians,rot));o.keyframe_insert('rotation_euler',frame=f)
 if sc!=None:o.scale=(sc,sc,sc);o.keyframe_insert('scale',frame=f)
def bone(n,P,v):return add(n,None,P,v)
def horse(P):
 H=bone('坐骑',P,(0,0,0))
 col='57392E';mane='231B21'
 oval('马身',H,(0,0,1.13),(.34,.85,.39),col)
 oval('马鞍',H,(0,.05,1.45),(.38,.43,.083),'784A2D')
 rod('马颈',H,(0,-.55,1.21),(0,-.97,1.84),.27,col,.165)
 face=oval('马头',H,(0,-1.1,1.81),(.18,.36,.215),col);face.rotation_euler.x=radians(26)
 for i in [-1,1]:
  rod('竖耳',H,(i*.095,-1,1.95),(i*.133,-.968,2.165),.064,col,.009)
  oval('马眼',H,(i*.158,-1.19,1.86),(.023,.03,.03),mane)
  for j in [-1,1]:
   a=(i*.172,.54*j,1.1);b=(i*.194,.59*j,.58)
   rod('马腿',H,a,b,.133,col,.069);rod('马腿',H,b,(i*.19,.63*j,.079),.071,col,.043)
   oval('马蹄',H,(i*.19,.63*j,.077),(.074,.099,.077),mane)
 rod('马尾',H,(0,.78,1.33),(0,1.202,.34),.114,mane,.049)
 for j in range(9):oval('鬃毛',H,(0,-.77+.045*j,1.88-.069*j),(.087,.14,.12),mane)
 return H
cloth=['','526B7A','A25432','43564C','5D4634','5F7472','BACDBB','344759','48586E','702E25','363D4B','344355','302E38','323346','966438','747F60','80706A']
trim=['','A99D80','43291D','BBA37B','9F8760','38433C','517674','B9BDB3','A8844D','B79455','813D30','773931','645664','895B31','524435','534631','55453E']
def person(k):
 root=bone('演员%02d'%k,None,(0,0,0));body=bone('躯干',root,(0,0,.89))
 head=bone('头颈',body,(0,-.003,.583))
 skin=['DCA37E','C18A65','C78B65','DDA980','C18D68','D6A182','F0C1A4','C58C68','E6B18B'][min(k,8)]
 female=k in (5,6,16);hair='201C1D' if k!=1 else '48423E';coat=cloth[k];edge=trim[k];boot='322725';steel='BCB8A6'
 if k==2 and pl in ['bank','inn','grove']:coat='374969';edge='B8AD91'
 if k==6 and pl in ['stop','last']:coat='CFD6CD';edge='758689'
 W=.9 if female else (1.12 if k==2 else 1)
 loft('交领袍',body,(0,0,0),[(-.115,.202*W,.14),(0,.175*W,.122),(.135,.148*W,.117),(.354,.208*W,.146),(.467,.218*W,.12),(.509,.134,.086),(.524,.094,.08)],coat)
 for a in (-1,1):
  rod('滚边',body,(a*.091,-.071,.51),(-a*.013,-.139,.39),.024,edge,.023)
  rod('袍缘',body,(a*.109,-.075,.5),(-a*.01,-.145,.39),.008,'D7C7A4')
 loft('腰封',body,(0,0,0),[(.052,.182*W,.138),(.139,.169*W,.133)],boot)
 block('铜扣',body,(0,-.141,.101),(.083,.014,.049),'B48B4E')
 rod('颈',body,(0,0,.47),(0,0,.615),.068,skin)
 loft('面部',head,(0,0,0),[(-.049,.038,.048,-.05),(-.034,.064,.073,-.032),(.008,.09,.091,-.019),(.063,.102,.105,-.012),(.121,.103,.11,-.002),(.174,.094,.104),(.214,.071,.076),(.23,.012,.021)],skin,24)
 oval('后发',head,(0,.053,.119),(.111,.106,.125),hair)
 oval('发冠',head,(0,.013,.192),(.111,.136,.069),hair)
 oval('髻',head,(0,.066,.254),(.067,.067,.079),hair)
 rod('发箍',head,(0,.066,.243),(0,.066,.267),.069,edge)
 rod('发簪',head,(-.095,.076,.267),(.103,.076,.256),.008,'B99865')
 loft('鼻梁',head,(0,-.111,.045),[(-.012,.015,.014),(.008,.018,.031),(.069,.009,.007)],skin,10)
 oval('唇',head,(0,-.112,.007),(.032,.006,.0065),'924940')
 for a in [-1,1]:
  oval('耳',head,(a*.101,.007,.046),(.018,.021,.036),skin)
  eye=oval('眼白',head,(a*.043,-.108,.084),(.023,.007,.008),'E8D7BD');eye.rotation_euler.z=a*.34
  oval('瞳',head,(a*.041,-.115,.084),(.007,.005,.007),'271F21')
  rod('眉',head,(a*.019,-.115,.105),(a*.074,-.09,.115),.0075,hair,.004)
  rod('鬓',head,(a*.088,-.053,.181),(a*.099,-.031,.053),.02,hair,.009)
  if female:
   rod('耳坠',head,(a*.11,.003,.022),(a*.11,.003,-.023),.004,'AC7544')
   oval('珠',head,(a*.11,.002,-.024),(.008,.008,.011),'CDDDD7')
 if female or k in (4,7):
  oval('长发',head,(0,.109,-.075),(.092,.057,.266),hair)
 if k in (1,2,4,7,9):
  for a in (-1,1):rod('髭',head,(0,-.115,.028),(a*.057,-.104,.007),.009,hair,.006)
  loft('须',head,(0,-.073,-.028),[(-(.025 if k==2 else .114),.013,.01),(0,.057,.034),(.013,.046,.029)],hair)
 if k in (9,10,11,12,13):
  loft('盔',head,(0,0,.125),[(0,.15,.16),(.034,.12,.139),(.13,.072,.085),(.15,.02,.026)],'35343B')
 if k==6 and pl in ('stop','last'):
  for a in range(6):oval('白花',head,(.099,-.031+.027*cos(a),.192+.027*sin(a)),(.022,.022,.022),'FFF4E3')
 if k==2 and pl not in ('bank','inn','grove'):
  oval('围脖',body,(0,0,.51),(.171,.166,.072),'503832')
  rod('巾尾',body,(.114,-.082,.504),(.146,-.152,.212),.052,'503832',.041)
 # 肩口、斜襟与腰下合襟
 for a in (-1,1):
  rod('领缘',body,(a*.087,-.092,.518),(-a*.014,-.154,.398),.017,edge,.015)
  rod('内襟',body,(a*.067,-.094,.515),(-a*.005,-.153,.399),.009,'EBD5B0',.008)
 loft('合襟',body,(0,0,0),[(-(.23 if female else .18),.241,.19),(-.039,.211,.16),(.067,.177,.139)],coat)
 oval('束带',body,(-.169,-.098,.066),(.056,.053,.061),edge)
 for a in [-1,1]:
  rod('眉骨',head,(a*.017,-.115,.107),(a*.069,-.088,.119),.009,hair,.004)
  rod('眼线',head,(a*.02,-.114,.089),(a*.066,-.104,.092),.003,hair,.002)
  oval('眼光',head,(a*.041-.003,-.12,.087),(.002,.0018,.002),'FFFBEC')
  for j in range(4):
   rod('鬓角',head,(a*(.091+j*.004),-.044,.151),(a*.093,-.042-j*.004,.035+.016*j),.006,hair,.001)
 if k==4 or k==1 or k==7:
  for a in range(-4,5):
   rod('髯',head,(a*.012,-.086,-.013),(a*.006,-.106,-.124-.017*cos(a)),.011,hair,.002)
 if k==7 and pl=='snow':
  loft('斗笠',head,(0,0,.17),[(.012,.312,.312),(.031,.301,.301),(.174,.043,.043)],'9E773A',32)
 if k in (9,10,11,12):
  for j in range(4):loft('甲片',body,(0,0,.147+.054*j),[(0,.203,.157),(.042,.2,.153)],'383940')
  oval('护心镜',body,(0,-.16,.353),(.075,.016,.075),'AD8A56')
 limbs=[]
 for a in (1,-1):
  u=bone('肩',body,(a*.203*W,0,.433));v=bone('肘',u,(0,0,-.305));p=bone('掌根',v,(0,0,-.3))
  h=edge if k==2 and pl in ('bank','inn','grove')else coat
  oval('肩线',u,(0,0,-.027),(.096,.099,.099),h)
  loft('袖',u,(0,0,0),[(-.34,.087,.09),(-.258,.102,.104),(-.04,.094,.093),(0,.085,.086)],h)
  loft('小袖',v,(0,0,0),[(-.275,.067,.071),(-.21,.092,.09),(-.083,.095,.099),(.026,.083,.091)],h)
  rod('袖缘',v,(0,0,-.283),(0,0,-.249),.077,edge)
  oval('手',p,(0,0,-.027),(.043,.056,.067),skin)
  for dgt in range(4):oval('指',p,((dgt-1.5)*.018,-.016,-.072),(.011,.02,.038),skin)
  th=bone('膝上',root,(a*.099,0,.89));sh=bone('胫',th,(0,0,-.43))
  loft('下摆',th,(0,0,0),[(-(.65 if female else .49),.177,.19),(-.21,.154,.164),(0,.105,.125)],coat)
  rod('靴筒',sh,(0,0,-.392),(0,0,.04),.065,boot,.089)
  oval('鞋',sh,(0,-.059,-.385),(.081,.143,.061),boot)
  limbs.append((u,v,p,th,sh))
 return root,body,head,limbs
def kit(k,figure):
 root,body,head,limbs=figure
 if k==1:
  for a in [-1,1]:block('梨花板',limbs[1][2],(a*.021,0,-.064),(.022,.057,.245),'794224')
  rod('鼓槌',limbs[0][2],(0,0,0),(.09,-.08,.19),.012,'9F693D')
 if k==4:
  for u,v,p,th,sh in limbs:
   rod('木拐',p,(0,0,-.76),(0,0,.26),.027,'60412A');rod('拐柄',p,(0,-.11,.23),(0,.11,.23),.03,'47301D')
 if k==7:
  rod('佩剑',body,(-.28,.155,-.34),(.27,.166,.68),.027,'665347')
  rod('黄绦',body,(.253,.159,.64),(.317,.152,.39),.016,'D19C35')
 if k==6 and pl in ['last','shed']:
  block('坐凳',None,(-.6,.17 if pl!='shed' else -.25,.205),(.48,.47,.41),'83573B')
 if k==8 and pl in ['last','shed']:
  block('坐凳',None,(.55,.33 if pl!='shed' else .06,.205),(.49,.48,.41),'795538')
 if pl=='road' and k in [3,6,8]:
  horses[k]=horse(None)
def prop(r,k,fig,fr,to):
 root,body,head,limbs=fig;mv=r['moves'].get(str(k),'idle')
 for ix,(_,_,p,_,_)in enumerate(limbs):
  use=''
  if mv in ['thrust','return','guard','slash','order','drop','halberd','pair'] and(k==2 or ix==1 or mv=='pair'):use='短戟' if k==2 and pl!='grove' else '猎叉'if pl=='grove'and k in(2,3)else '枪' if k==3 else '短剑' if mv=='pair' else '刀'
  if mv in ['paper','offer','bowl']and ix==1:use=mv
  if not use:continue
  b=bone(use,p,(0,0,-.036));props.append((b,fr,to))
  if use=='paper':block('密令',b,(0,-.04,.07),(.23,.02,.28),'E1CDA0')
  elif use in ['bowl','offer']:
   loft('碗盏',b,(0,0,.047),[(0,.049,.049),(.082,.115,.115),(.091,.115,.115),(.084,.1,.1)],'A9C7B7' if use=='bowl'else 'DBAE56')
  else:
   L={'猎叉':1.05,'短戟':.52,'枪':1.75,'短剑':.34,'刀':.78}[use]
   q=-.71 if L>1 else -.36 if use=='短戟' else -.105
   rod('兵器柄',b,(0,0,q),(0,0,L-.15),.019 if L>1 or use=='短戟' else .032,'915538' if L>1 else 'CBD5C8')
   rod('刃尖',b,(0,0,L-.15),(0,0,L+.02),.038,'D1D8D8',.001,6)
   for a in [-1,1]:
    if use in ['猎叉','短戟']:
     rod('侧刃',b,(0,0,L-.23),(a*.115,0,L-.19),.021,'BCBDA8')
     rod('侧刃尖',b,(a*.115,0,L-.19),(a*.1,0,L-.049),.026,'D0CDC2',.001)
    if use in ['刀','短剑']:rod('护手',b,(0,0,.12),(a*.103,0,.12),.017,'CCA258')
   if use=='枪':rod('红缨',b,(0,0,L-.16),(0,-.058,L-.4),.047,'B02622',.012)
   for f,v in [(fr,0),(int(fr+.32*(to-fr)),.35),(int(fr+.61*(to-fr)),1),(to,0)]:
    strike=mv in ['thrust','return','slash','halberd','order']
    key(b,f,rot=((76*v+7 if strike else 12),(-1 if ix else 1)*(14+24*v),0))
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def animate(k,fig,r,fr,to):
 root,body,head,limbs=fig
 a=r['actors'].get(str(k))
 if not a:
  for f in (fr,to):key(root,f,(0,0,-42),sc=.0001)
  if k in horses:
   for f in (fr,to):key(horses[k],f,(0,0,-48),sc=.0001)
  return
 x,y,yaw,*aux=a;state=aux[0]if aux else '';prop(r,k,fig,fr,to)
 mv=r['moves'].get(str(k),'idle')
 sz=.69 if k==15 else .94 if k in [1,5,6,16]else 1.025 if k==2 else 1
 if mv=='drag':
  board=block('门板',root,(0,-.86,-.064),(.76,2.04,.115),'815137')
  board.parent=None;props.append((board,fr,to))
 if mv=='throw' and k==4:
  disk=rod('铁八卦',None,(0,0,0),(0,0,.04),.182,'282932')
  for j,c in [(fr,(.2,.31,1.2)),(fr+29,(.2,.31,1.2)),(fr+51,(2.37,1.72,1.34)),(fr+68,(2.8,2,.05)),(to,(2.8,2,.05))]:key(disk,j,c)
  props.append((disk,fr,to))
 for f in [*range(fr,to,5),to]:
  t=(f-fr)/(to-fr);p=sin(pi*t)**2;b=sin(t*9.36+.3*k);turn=ease((t-.17)*2)
  phase=sin(t*pi*5);attack=sin(pi*ease((t-.25)*1.71))
  sit=1 if state in ['sit','ride']else 0
  if mv=='stand':sit=1-turn
  lean=3+1.3*b;twist=0;nod=2.2*b;look=4*b;dz=0;dx=dy=0;fall=0
  if r['who']==k:nod+=3*sin(t*16);look+=5*sin(9*t)
  if mv in ['turn','look','reveal']:look=37*turn;twist=14*turn;nod+=-16*turn if mv=='look' else 0
  if mv in ['bow','bend','faint']:lean+=(19*p if mv=='bow' else 41*turn);nod+=14*turn
  if mv in ['swing','return','thrust','order','slash','throw','halberd']:
   lean+=15*attack;twist=(130 if mv=='return'else 40)*sin(2*pi*t)*p
  if mv=='walk':dx=(t-.5)*1.13;dz=.035*abs(phase)
  if mv=='leave':dx=-1.35*turn;twist=-144*turn
  if mv=='recoil' or mv=='dodge':dx=.32*attack;lean-=20*attack;twist=-42*attack
  if mv in ['down','drag','fall']:fall=ease((t-.36)*2.32) if mv=='fall'else 1
  if mv in ['pull','drag']:dx=-1.12*turn;lean-=13*p
  if mv=='drag':key(board,f,(x+dx-.58,y+.63,.082),rot=(0,0,yaw));dz=.085
  if state=='ride':dz=1.02+abs(sin(t*18))*.059;dx=1.31*(t-.45);lean+=13
  if state=='up':dz=.72
  if k in horses:key(horses[k],f,(x+dx,y,dz-.92 if state=='ride'else -43),rot=(0,0,yaw),sc=1 if state=='ride'else .0001)
  if r['n']==41 and k==3:sit=.82;lean=46+7*p
  if mv=='kick':dz=.54*attack;twist=29*sin(6*t)*p;lean-=24*attack
  if mv=='slam':lean+=20*attack
  z=dz-.43*sit*sz+.18*fall
  key(root,f,(x+dx,y+dy,z),(-89*fall,0,yaw),sz)
  key(body,f,rot=(lean,0,twist));key(head,f,rot=(nod,2*b,look))
  for j,(u,v,w,q,sh) in enumerate(limbs):
   side=1 if not j else -1
   up=10+5*b;el=18+4*b;out=6;leg=0;bend=3
   if sit:leg=88*sit;bend=86*sit;up=19;el=48
   if mv in ('walk','leave','pull'):
    leg=side*26*phase;bend=6+max(0,side*phase*29);up=11-side*24*phase
   if mv in ('talk','ask','invite','open','point','beckon','reveal','turn','bow','stand')and(j or mv in ['bow','open','stand']):
    up=min(68,up+p*(35 if mv!='point' else 52));el=24+26*p if mv!='point' else 14;out+=p*26 if mv in ['open','invite']else 0
   if mv in ['clap','reach','rescue','break','pair','paper','offer','bowl','pull','guard']:
    up=36+22*p;el=38+8*phase;out=-10 if mv in ['clap','pair','reach','offer','bowl']else 13
   if mv=='pair':up=42;el=51+12*p;out=5
   if mv=='clap':out=-18+8*phase
   if mv=='flower' and not j:up=68*turn+22;el=40+98*turn;out=-15
   if mv=='slam'and j:up=24+55*sin(pi*ease((t-.08)*2.48));el=23;out=-11
   if mv in ['kick','bound']:up=-27;el=-29;out=-11
   if mv=='kick':
    kick=sin(pi*ease((t-(.29 if j==0 else .445))/.34));leg=38*attack+(86 if not j else 66)*kick;bend=59*attack*(1-kick)
   if mv in ['thrust','return','swing','slash','order','throw','halberd','drop']:
    up=33+54*attack+side*12*sin(5*t);el=35-30*attack;out=14
    if mv in ['slash','swing','halberd','throw','order']:up+=34*sin(2*pi*t);out=24+25*side*phase
    if mv=='drop':up=42-33*turn;el=27-18*turn
   if k==4 and mv not in ['swing','offer','throw']:up=5;el=11;out=6
   if mv=='bend':up=10+15*p;el=13
   if mv=='bow':up=23+9*p;el=51;out=-9
   key(u,f,rot=(-up,-side*out,0));key(v,f,rot=(-el,0,0));key(w,f,rot=(up+el-lean,side*out,0))
   key(q,f,(side*.099,0,.89),(-leg,-side*(4+15*(state=='ride')),0));key(sh,f,rot=(bend,0,0))
def setstage(pl):
 if pl in ['inn','home','bed','stop','shed']:
  block('前壁',None,(0,-3.7,1.89),(10.1,.17,3.92),'866548')
  for j in range(8):
   xx=-4.45+1.27*j
   block('檐柱',None,(xx,-3.54,1.86),(.128,.14,3.78),'57331F')
   if j in (2,3,4,5,6):
    block('纸窗',None,(xx+.58,-3.59,1.81),(1,.046,1.38),'E6BC86')
    for t in range(5):block('窗格',None,(xx+.17+.205*t,-3.51,1.81),(.028,.045,1.4),'62402D')
  block('横梁',None,(0,-3.51,2.61),(10,.18,.13),'4B2D1D')
 if pl=='raid':
  for ob in s.objects:
   if ob.type=='MESH':
    for sl in ob.material_slots:
     if sl.material and min(sl.material.diffuse_color[:3])>.51:sl.material=mat('76695A')
  for j in range(10):
   x=(-1 if j%2 else 1)*(2.49+.58*(j//2))
   for bidx in range(6):
    z1=.82+.34*bidx+.13*sin(j);xx=x+.162*cos(j+bidx);rod('火光',None,(xx,-1.12,z1-.47),(xx+.24*sin(j+bidx),-1.32,z1+.42),.21,'EB7330' if bidx%2 else 'A73926',.006,6)
 if pl=='bed':
  block('床架',None,(-.72,.55,.223),(1.16,2,.422),'674635')
  block('被褥',None,(-.72,.58,.437),(1.14,1.94,.094),'A08D78')
 if pl=='pine':
  for j in range(9):oval('痕迹',None,(.21*sin(j),-.67-.217*j,.002),(.04,.061,.008),'882E29')
 if pl=='grove':
  for j in range(7):rod('近林',None,(-4+j*1.53,3.8+cos(j),-.1),(-4+j*1.53+.29,3.4+cos(j),6.1),.19,'443933',.105)
 if pl=='last':
  for x in (-.62,.61):block('椅凳',None,(x,.29,.209),(.5,.5,.42),'754939')
  block('房门',None,(0,2.09,1.5),(3.92,.16,3),'6D4632')
  for x in [-1.5,-.5,.5,1.5]:
   block('窗纸',None,(x,1.98,1.69),(.83,.04,1.21),'E0B677')
   for p in [-.3,0,.3]:block('格条',None,(x+p,1.925,1.69),(.049,.08,1.21),'71412B')
 if pl=='home':
  block('屏风',None,(.87,2.95,1.14),(2.55,.12,2.28),'A67D53')
  for j in range(9):block('木条',None,(-.35+.3*j,2.88,1.14),(.04,.05,2.28),'663F29')
def run(place):
 global pl,s,props,horses
 pl=place;props=[];horses={}
 dest=base/'sets'/pl;dest.mkdir(exist_ok=True,parents=True)
 bg=places[pl][0];path=drama/idx[bg]['path']/'planning'/(bg+'.blend')
 if pl in ('bank','inn'):path=drama/'_internal/preview'/bg/('机位联动.blend' if pl=='inn'else bg+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 bpy.context.preferences.filepaths.save_version=0
 if pl=='inn':
  s=bpy.data.scenes['布景检查'];bpy.context.window.scene=s
  bpy.data.scenes.remove(bpy.data.scenes['同机位几何'])
 else:s=bpy.context.scene
 s.name=places[pl][1]+' · '+pl
 setstage(pl)
 fixed=[o for o in s.objects if o.type=='MESH']
 for o in fixed:o.color=(.48,.5,.52,1)
 relevant=[r for r in allshots if r['place']==pl]
 cam=add('EP01 相机',bpy.data.cameras.new('EP01'));s.camera=cam;cam.data.clip_start=.03
 actors={k:person(k) for k in sorted({int(k)for r in relevant for k in r['actors']})}
 for k,fig in actors.items():kit(k,fig)
 manifest=[];f=1
 for r in relevant:
  fr=f;to=f+r['duration']*24-1;f=to+1
  s.timeline_markers.new(r['key']+' '+r['title'],frame=fr)
  for k,fig in actors.items():animate(k,fig,r,fr,to)
  e=Vector(r['eye']);t=Vector(r['at']);fac=(t-e).normalized();side=fac.cross(Vector((0,0,1))).normalized()
  for frame,progress in [(fr,0),(to,1)]:
   pos=e+(t-e)*.081*progress+side*(.102*progress*(1 if r['n']%2 else -1))
   rot=(t-pos).to_track_quat('-Z','Y').to_euler()
   cam.location=pos;cam.rotation_euler=rot;cam.data.lens=r['lens']
   for name in ('location','rotation_euler'):cam.keyframe_insert(name,frame=frame)
   cam.data.keyframe_insert('lens',frame=frame)
  manifest.append(dict(key=r['key'],n=r['n'],start=fr,end=to))
 for o,a,b in props:
  for f,q in [(a-1,.00001),(a,1),(b,1),(b+1,.00001)]:key(o,f,sc=q)
 for o in s.objects:
  if o.type!='MESH' or o in fixed:continue
  p=o
  while p.parent:p=p.parent
  o.color=rgba('A2BCD0' if p.name.endswith(('01','03','05','07'))else 'D8B796' if p.name.endswith(('02','04','06','08'))else '87929A')
 s.render.engine='BLENDER_WORKBENCH';s.render.fps=24;s.render.resolution_percentage=100;s.render.resolution_x=1280;s.render.resolution_y=720
 sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_specular_highlight=False;sh.show_shadows=True;sh.shadow_intensity=.32
 sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.3;sh.curvature_valley_factor=1.1
 s.display.render_aa='FXAA';s.display.matcap_ssao_samples=8
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 s.frame_start=1;s.frame_end=to;s.frame_set(1)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
 s.render.filepath=str(dest/'film')+'/'
 fp=dest/(pl+'.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(fp),compress=True)
 (dest/'scene.json').write_text(json.dumps(dict(place=pl,source=path.relative_to(drama).as_posix(),origin=digest(path),model=digest(fp),cuts=manifest,anchors=[o.name for o in fixed]),ensure_ascii=False),encoding='utf8')
 print('BUILD',pl,to,len(s.objects),flush=True)
for pl in sys.argv[sys.argv.index('--')+1:]or places:run(pl)
