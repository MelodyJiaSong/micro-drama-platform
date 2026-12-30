from code import *
d=Path(__file__).resolve().parents[4]/'2_世界观人设/_internal/stages'
s=(d/'refine04.py').read_text('utf-8-sig')
s=s[:s.index(" if base=='yuhang':")]+""" if base=='shuiyue':
  aim('pill',(-9,4.81,1.65),29,(-.87,-4.15,1.06))
  aim('pillclose',(-9.4,5,1.59),34,(.78,-2.17,.49))
  aim('vow',(9,-1.91,.85),27,(-.75,-3.13,1.74))
 if base=='yuhang':
  aim('annex',(7.52,-3.81,1.06),24,(-.11,-1.78,.79))
  aim('middle',(-7.5,.18,4.46),25,(.17,-1.69,.86))
 if base in ('garden','tomb','cemetery','hill','wildinn'):
  for k in report:aim(k,(0,2,1.24),30,(.67,-12,6.42))
  for o in list(sc.objects):
   if o.name.startswith('乡野 ·'):
    o.hide_render=False;o.hide_set(False)
   if o.name.startswith(('树冠','树干','灌木','花丛')) and o.location.y<2:
    o.hide_render=True;o.hide_set(True)
  if base=='garden':
   for i in (-1,1):
    for j in range(6):
     x=i*2.58;y=j*1.37-2
     box('汉白',x,y,.51,.16,.16,1.02);pot('汉白',x,y,1.04,.13,.18)
     if j<5:box('汉白',x,y+.68,.82,.1,1.36,.12)
   for j in range(7):box('脊',0,-1.94+j*.95,.086,3.69,.931,.092)
   flush('园林')
 if base=='lin':aim('env-7f754d4f113e',(1,-10,1.41),25,(3.5,-4.1,2.46))
 if base in ('jade','mount','tower'):
  for o in list(sc.objects):
   if o.name.startswith(('地面','层峦风雪')) and base=='tower':
    for p in o.data.polygons:p.use_smooth=True
  for j in range(5 if base=='tower' else 1):
   w=13-j*1.7;y=1+.37*j;z=7+3.2*j
   for side in [-1,1]:
    for i in range(17):
     x=side*(i+.5)*w/34
     for a in range(3):
      box('铜金' if a==1 else '乌木',x,y-.186-a*.077,z-.71+a*.167,w/36,.31,.081)
     if j or i>5:
      box('栗木',x,y-.18,z-1.86,.068,.13,1.38)
      for a in range(5):box('铜金',x,y-.19,z-2.37+a*.252,w/34,.053,.032)
    for i in range(3):
     box('乌木',side*w*(.476-.131*i),y-.29,z-1.7,.187,.21,2.86)
   if j:
    for i in range(2):box('墨瓦',0,y-.19,z-2.58+i*.19,w+.37,.49,.17)
  if base=='tower':
   aim(next(iter(report)),(0,4,11.63),27,(-14,-37,1.63))
   for i in range(140):
    a=i*2.4;u=U(20,31);x=u*cos(a);y=u*sin(a);r=U(.95,3)
    rod('雪',(x,y,-.13),(x+.3,y,U(.21,1.26)),r,r*.33,10)
  flush('塔楼 · 窗格梁托')
 if base=='general':aim('env-8eb54fd89a95',(0,-5,.13),28,(1,-5,3.91))
 if base=='rice_store':
  for j in range(4):
   for k in range(3):
    x=2.88+j*.47;y=2.37+.46*k
    pot('米',x,y,.08,.239,.73)
    rod('汉白',(x,y,.81),(x,y,.89),.154,.01)
  flush('米仓')
 if base in ('mount','jade'):
  for n in report:aim(n,(0,3,3.56),27,(-4.22,-18.6,6.31))
"""+s[s.index(' bpy.context.preferences.filepaths.save_version'):]
(d/'final04.py').write_text(s,'utf8')
s=(d/'views04.py').read_text('utf-8-sig').replace("   dest=", "   if role!='wide' and base in ('yuhang','shuiyue','general','lin'):continue\n   dest=").replace("    o.hide_render=hide","""    if base in ('garden','tomb','cemetery','wildinn','hill') and role!='plan' and n.startswith(('乡野 ·','竹林')):hide=True
    if name in ('annex','middle') and role=='wide' and n.startswith(('格扇','棂','框','栏','门','腰','板墙','柱')) and v.dot(p)>.91:hide=True
    if base in ('mount','jade') and n.startswith(('椽木','横梁')):hide=True
    if name in ('map184','map176','env-505f776ee6df') and n.startswith('红漆'):hide=True
    o.hide_render=hide""")
(d/'finalviews.py').write_text(s,'utf8')
