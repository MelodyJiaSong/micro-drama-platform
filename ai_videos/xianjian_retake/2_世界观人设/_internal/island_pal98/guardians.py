"""六尊分立。按两次实机逐次破像前景修订各自方向、发髻和掌势，尺寸是人物投影比例换算。"""
from surface_pass import *
from mathutils import Matrix
def tableau(R):
 s=R.scene;items={};N=Grove(R);g=N.geo
 for c in list(bpy.data.collections):
  if c.name.startswith('守阵武士 '):items[int(c.name.split()[-1])]=c
 if not items:return
 assert set(items)==set(range(1,7))
 remove=[o for c in items.values()for o in c.objects]
 bpy.data.batch_remove(ids=remove)
 m=goldstone('力士玄武岩','444F54',.611,.093,.318)
 edge=goldstone('棱角积灰','697976',.692,.055,.282)
 hair=goldstone('发髻黑石','2D393E',.634,.051,.29)
 shade=goldstone('背阴凿口','263239',.771,.014,.186)
 drape=goldstone('铁青石帛','4E5B60',.684,.083,.264)
 for t in [m,edge,hair,shade,drape]:
  attach(t,'mossy_rock',.384,.31,(.682,.87,.993),False,.5,.0027,.29)
 R.zone('wardens','13B · 守阵像雕刻底稿')
 R.group('reference','束髻、斜帛与握拳')
 # Perimeter lofting allows the limbs, fabric and facial planes to change taper smoothly.
 def loft(material,rows,count=38,offset=None,caps=True):
  vs,fs=g.bins[material];first=len(vs)
  for row,(z,x,y,rx,ry) in enumerate(rows):
   for j in range(count):
    a=j*T/count
    p=Vec((x+rx*sin(a),y-ry*cos(a),z))
    if offset:p+=Vec(offset(row/max(1,len(rows)-1),a,p))
    vs.append(p)
    if row:
     i=first+(row-1)*count+j;b=first+(row-1)*count+(j+1)%count
     fs.append((i,b,b+count,i+count))
  if caps:
   fs.append(tuple(first+i for i in reversed(range(count))))
   fs.append(tuple(len(vs)-count+i for i in range(count)))
 def peb(mat,p,r,N=22,H=12):
  x,y,z=p;dx,dy,dz=r
  loft(mat,[(z+dz*sin(pi*(k/H-.5)),x,y,dx*max(.01,cos(pi*(k/H-.5))),dy*max(.01,cos(pi*(k/H-.5))))for k in range(H+1)],N)
 def cord(mat,pts,rad=.005):
  pts=[Vec(p)for p in pts]
  v,f=g.bins[mat];k=8;start=len(v)
  for i,p in enumerate(pts):
   q=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
   if i==0:left=(q.cross(Vec((1,0,0)) if abs(q.z)>.9 else Vec((0,0,1)))).normalized()
   else:left=(left-q*left.dot(q)).normalized()
   right=q.cross(left)
   for j in range(k):
    a=j*T/k;v.append(p+(left*cos(a)+right*sin(a))*(rad if not callable(rad)else rad(i/(len(pts)-1))))
    if i:
     n=start+(i-1)*k+j;b=start+(i-1)*k+(j+1)%k;f.append((n,b,b+k,n+k))
 def band(material,x,y,z,rx,ry,w,h):
  loft(material,[(z+q*h,x,y,rx+extra,ry+extra) for q,extra in [(0,0),(.18,w),(.71,w),(.97,.001)]])
 for side in [-1,1]:
  # One knee is slightly bent. Weight on the farther leg.
  t=side
  x=.293*t;y=.14*t
  loft(m,[(.0,x,y-.073,.077,.148),(.021,x,y-.073,.089,.166),(.043,x,y-.064,.087,.16),(.068,x,y-.036,.073,.126),(.104,x,y,.061,.081),(.142,x,y,.058,.064),(.191,x*.98,y*.85,.061,.069),(.277,x*.946,y*.721,.077,.084),(.333,x*.906,y*.595,.089,.098),(.381,x*.878,y*.413,.084,.099),(.449,x*.848,y*.316-.022,.078,.086),(.492,x*.819,y*.243-.033,.076,.088),(.534,x*.789,y*.227-.036,.082,.094),(.618,x*.701,y*.216-.024,.103,.123),(.789,x*.593,y*.124,.124,.135),(.907,x*.439,y*.062,.128,.126)],38)
  peb(m,(x*.829,y*.288-.086,.482),(.064,.038,.065))
  for j in range(5):
   peb(m,(x+t*(j-2)*.026,y-.216+.006*j,.036),(.021-.002*j,.035-.0026*j,.022-.001*j),12,7)
  for z in [.133,.158]:band(edge,x*.99,y*.934,z,.059,.068,.006,.012)
 # Torso, collar and paired ridges of the chisel-followed planes.
 def sculpt(t,a,p):
  z=p.z
  weight=max(0,cos(a))**3
  dy=(.021*math.exp(-((z-1.334)/.086)**2)+.008*math.exp(-((z-1.13)/.112)**2))
  return (.006*sin(6*z),-weight*dy*abs(sin(2*a))**.44,.0)
 loft(m,[(.832,0,0,.191,.145),(.947,0,0,.189,.139),(.989,0,0,.176,.128),(1.032,0,0,.168,.126),(1.091,0,.004,.176,.124),(1.139,0,.01,.187,.136),(1.208,0,.004,.213,.142),(1.262,0,0,.224,.141),(1.324,0,0,.249,.146),(1.384,0,.004,.253,.149),(1.423,0,.011,.251,.135),(1.464,0,.014,.236,.113),(1.486,0,.012,.172,.104),(1.527,0,.01,.101,.098),(1.59,0,.001,.079,.087),(1.646,0,0,.083,.089)],56,sculpt)
 for t in (-1,1):
  # Relaxed closed fists with the right hand just behind the hip.
  dy=t*.064
  loft(m,[(.928,t*.398,dy,.061,.058),(.992,t*.391,dy,.051,.057),(1.051,t*.385,dy,.057,.069),(1.134,t*.376,.008+dy*.762,.071,.081),(1.195,t*.365,.034+dy*.518,.08,.071),(1.238,t*.348,.024+dy*.448,.074,.067),(1.284,t*.331,.017+dy*.227,.085,.084),(1.329,t*.309,.006,.086,.094),(1.391,t*.278,.006,.104,.105),(1.436,t*.264,.018,.097,.095),(1.471,t*.246,.014,.066,.073),(1.49,t*.224,.02,.036,.038)],34)
  for z in (1.006,1.031):band(edge,t*.393,dy,z,.056,.065,.007,.016)
  peb(m,(t*.4,dy-.019,.897),(.072,.078,.092))
  for k in range(4):peb(m,(t*(.36+.003*k),dy-.059+.027*k,.864),(.037,.023,.038-.002*k),13,9)
  peb(edge,(t*.363,dy-.081,.909),(.036,.026,.056),15,9)
  cord(m,[(t*.045,-.127,1.433),(t*.151,-.112,1.462),(t*.221,-.079,1.443)],.009)
  cord(shade,[(t*.071,-.139,1.273),(t*.119,-.144,1.279),(t*.173,-.109,1.296)],.0048)
 # Carved oblique wrap, knot and lifted lower hems. The cloth is part of the standing figure.
 def robe(t,a,p=None):
  pleat=.017*sin(a*14+t*4)+.006*cos(17*a-t*6)
  rad=(pleat+.011*cos(a*9+5*t))*(1-t)**.721
  x=(.321*(1-t)+.196*t+rad)*sin(a)+.048*(1-t)**3
  y=-(.217*(1-t)+.142*t+rad)*cos(a)+.023*sin(2*a)*(1-t)
  z=.559+.46*t+(.054*sin(a+1.3)+.037*cos(3*a-1.3*t))*(1-t)+.033*sin(a-.294)*t
  if p is None:return (x,y,z)
  return Vec((x,y,z))-p
 loft(drape,[(j/39,0,0,1,1)for j in range(40)],128,robe)
 for h,r in [(0,.012),(.028,.004),(.071,.006),(.895,.011),(.945,.015),(.99,.009)]:
  cord(edge,[robe(h,j*T/170)for j in range(171)],r)
 for k in range(3):
  cord(m,[(.217*sin(a),-.159*cos(a),.92+.016*k+.043*sin(a+.5)-.047*cos(2*a+.71))for a in np.linspace(0,T,93)],.017)
 peb(drape,(.125,.126,.951),(.083,.058,.048))
 for k in range(2):
  cord(drape,[(.128+.221*t+.061*sin(t*4.7),.146+(.04+.092*k)*sin(t*pi*.8),.972-t*(.29+.123*k))for t in np.linspace(0,1,26)],lambda t:.023+sin(pi*t)*.023)
 # Lowered brow line, eyelids, lips, ears, bun, and comb marks.
 loft(m,[(1.542,.0,-.043,.052,.058),(1.56,0,-.044,.078,.082),(1.596,0,-.034,.099,.097),(1.631,0,-.018,.108,.111),(1.669,0,-.012,.121,.124),(1.702,0,-.006,.119,.119),(1.743,0,-.004,.125,.129),(1.784,0,0,.121,.119),(1.824,0,.003,.114,.109),(1.868,0,.006,.086,.082),(1.889,0,0,.041,.05)],47)
 peb(hair,(0,.029,1.822),(.124,.123,.083))
 peb(hair,(0,.018,1.928),(.061,.069,.06))
 band(edge,0,.026,1.877,.055,.056,.007,.018)
 for k in range(36):
  a=k*T/36
  cord(m,[(.128*cos(a)*cos(u),.026+.124*sin(a)*cos(u),1.806+.102*sin(u))for u in np.linspace(0,pi*.45,9)],.0032)
 for t in [-1,1]:
  peb(m,(.118*t,0,1.677),(.024,.032,.058))
  peb(shade,(.133*t,-.016,1.674),(.008,.016,.024))
  cord(hair,[(t*.018,-.134,1.702),(t*.05,-.126,1.713),(t*.096,-.093,1.721)],lambda f:.009+.005*sin(pi*f))
  cord(shade,[(t*.019,-.134,1.683),(t*.054,-.13,1.679),(t*.084,-.102,1.687)],.0053)
  cord(m,[(t*.023,-.137,1.692),(t*.05,-.136,1.692),(t*.085,-.107,1.694)],.008)
  peb(m,(t*.019,-.134,1.643),(.015,.022,.011))
 peb(m,(0,-.128,1.669),(.019,.03,.044))
 cord(m,[(-.043,-.125,1.604),(0,-.141,1.61),(.043,-.125,1.604)],.009)
 cord(shade,[(-.046,-.124,1.599),(0,-.142,1.599),(.046,-.124,1.599)],.0038)
 cord(m,[(-.032,-.129,1.588),(0,-.137,1.586),(.032,-.129,1.588)],.008)
 g.flush('玄石力士',True)
 originals=list(R.cur.objects)
 anchors=[(78.92,43,pi*.82),(107,-4,.205),(126,34,pi*1.13),(30,-1,-.166),(44,17,-.166),(63,-29,.17)]
 # All six share the same carved DATA, independently switchable object collections.
 for i,(u,v,az)in enumerate(anchors):
  c=items[i+1]
  c.name='守阵武士 '+str(i+1)+' · 束髻与斜帛'
  for n,org in enumerate(originals):
   p=org.copy();p.data=org.data;c.objects.link(p)
   p.name='守阵像 '+str(i+1)+' · '+org.data.materials[0].name.split(' · ')[-1]
   p.location=place(18,u,v,.026);p.rotation_euler.z=az;p.scale=(1.216,1.211,1.293)
   p['part']='maze.guard'+str(i+1);p['circulation']=True
   p['证据']=str([200,215,219,226,231,238][i])+' · 破阵前后实机中心。高度是基于人物投影的推断。'
 bpy.data.batch_remove(ids=originals)
 print('六像及发髻帛结',flush=True)