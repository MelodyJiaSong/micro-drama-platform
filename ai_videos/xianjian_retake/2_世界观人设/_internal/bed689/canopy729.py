"""余杭南巷与东口。灯光仅补到街口，取景外留足天空和树冠的层次。"""
from pathlib import Path
import sys,math,json,random,bpy
from math import sin,cos,pi
from mathutils import Vector as V
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
import roomlib
import weather729 as w
from finish729 import root,tag,centre
def paint(s,h):
 cache={};counts={}
 well={'木桶','汲水桶','洗衣桶','洗衣盆','院东木桶','桶把','提梁手握'}
 dark={'前柱','堂门直板','门梃','贯柱','南山墙柱','廊外前柱','堂前护柱','门面挑檐','墙裙','墙腰','窗间','大门上板','墙间','格扇绦环板','转柱','厅额','檐口','南檐梁'}
 bars={'檐下门楣','槛枋','额枋','门面压条','门头挑梁','大门额枋','灯榫','抱柱雀替','栱底','斗拱昂头','挑出椽头','外墙挑枋','木搁栅','穿闩横枋','小挂落','门楣','斑驳檐枋'}
 sticks={'窗棂','窗槛','窗横棂','窗竖棂','回纹格心','如意回折','西廊格扇抱框'}
 bark={'西侧老樟','东边垂柳','井旁垂柳','檐外新柳','树梢','主枝','根须','曲木','侧枝'}
 bamboo={'竹篱立竿','口沿横竹甲','口沿横竹乙','小屋篱笆','南篱收头','东口收头','横竹','编篱竹'}
 slab={'青石街砖','门前青石','南口路面','东口路面','东街压口条石','横街接缝青石','巷后横街石','庭前灰缝','东街续砖','东街横铺','东街边条'}
 def material(o,kind):
  if not o.data.materials or o.data.library or not o.data.materials[0]:return
  m=o.data.materials[0];key=(m.as_pointer(),kind)
  if key not in cache:
   if not m.node_tree or not any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes):return
   if kind=='纸':out=w.paper(m)
   elif kind in ('井','院'):out=w.stones(m,kind=='井')
   else:out=w.timber(m,kind)
   cache[key]=out
  if o.data.users>1:
   o.material_slots[0].link='OBJECT';o.material_slots[0].material=cache[key]
  else:o.data.materials[0]=cache[key]
  counts[kind]=counts.get(kind,0)+1
 # Iterate only relevant tags. Position tests keep inner partitions on their original shader.
 for o in list(s.objects):
  if o.type!='MESH' or o.hide_render or o.library:continue
  t=tag(o)
  if t in slab:material(o,'院')
  elif t=='叠砌井砖':material(o,'井')
  elif t in dark|bars|sticks|{'透色绵纸'}:
   p=centre(o)
   if -13.81<p.y<-12.276 and -14.3<p.x<12.82:
    material(o,'纸' if t=='透色绵纸'else '门面旧杉' if t in dark else '横梁旧木' if t in bars else '窗格')
  elif t in bark or t.startswith('巷尾乔木'):material(o,'深色树皮')
  elif t in well and centre(o).y<-13.12:material(o,'湿桶木')
  elif t in bamboo:material(o,'旧竹')
  elif t.startswith('西舍')and t in ('西舍外墙板','西舍山墙板','西舍穿枋','西舍檐柱','西舍门板')or t=='西门厚板':material(o,'西舍板壁')
  elif t in ('庭门地槛','门石'):material(o,'皂边踏板')
 print('FINISH',counts,len(cache),flush=True)
 assert counts['门面旧杉']>=57 and counts['纸']>=9 and counts['井']==68 and counts['湿桶木']>=5 and counts['院']>520
 return counts
def surfaceground(s,h):
 U=random.Random(23644).uniform
 for name in ('庭前灰缝','南口路芯'):
  ob=s.objects[name];z=max((ob.matrix_world@V(p)).z for p in ob.bound_box)
  assert z<-.04;ob.location.z+=(-.0147-z)
 old=[x.data.materials[0]for x in s.objects if tag(x)=='东口路面']
 assert len(old)==28
 b=h.box
 for j in range(4):
  for i in range(7,17):
   b('东街续砖',15.41+i*.662,-15.351-j*.621,-.064+U(-.001,.001),.653,.614,.111,old[(j+2*i)%len(old)],.007,(0,0,U(-.007,.007)))
  for i in range(17):
   for sign in (-1,1):
    y=(-15.039+.18 if sign>0 else -17.524-.18)
    if j==0:b('东街边条',15.41+i*.662,y,-.071,.65,.34,.105,old[(i+sign)%len(old)],.007)
 for j in range(4):
  for i in range(19):
   if 6<=i<12:continue
   b('东街横铺',23.901+j*.559,-12.058-i*.551,-.063+U(-.001,.001),.553,.543,.109,old[(j*3+i)%len(old)],.008)
 # Timber gate and a low silhouette behind the plaster wall stand back from the handoff point.
 B=h.box;wood='旧';stone=h.C['tile']
 for side in (-1,1):
  Y=-16.284+side*1.138
  B('远巷门墩',26.107,Y,.178,.372,.334,.388,stone,.018)
  B('远巷门柱',26.106,Y,1.392,.241,.224,2.721,wood,.011)
  for j in range(7):
   B('远巷板门',26.144,-16.284+side*(.081+.145*j),1.251,.122,.139,2.452,'柜',.004)
  B('远巷穿带',26.057,-16.284+side*.537,.266,.086,.964,.063,wood,.006)
  B('远巷门华',26.024,-16.284+side*.157,1.345,.034,.141,.164,h.bronze,.013)
  h.thread('远巷门环',[(25.984,-16.284+side*.157+.061*sin(i*pi/15),1.313+.069*cos(i*pi/15)) for i in range(30)],.009,h.bronze,False,True)
  B('远巷两坡瓦',26.208+side*.439,-16.284,3.069,.997,3.202,.157,stone,.013,(0,side*.361,0))
  for i in range(17):h.rod('远巷筒瓦',(26.212,-17.81+i*.192,3.367),(26.208+side*.951,-17.81+i*.192,2.996),.053,stone,N=8)
 B('远巷下槛',25.866,-16.284,.048,.54,2.541,.115,stone,.012)
 B('远巷门楣',26.071,-16.284,2.569,.251,2.841,.192,wood,.011)
 B('远巷压脊',26.212,-16.284,3.337,.146,3.316,.187,stone,.018)
 # The east street and the south lane look into the same return wall.
 plaster=s.objects['巷口侧墙.001'].data.materials[0]
 B('东南回墙',19.388,-28.317,1.489,13.918,.239,3.147,plaster,.02)
 B('东南压瓦',19.388,-28.317,3.091,13.994,.577,.125,stone,.016,(.133,0,0))
 for j in range(6):
  B('东南灰壁柱',12.576+j*2.706,-28.177,1.504,.173,.213,3.037,plaster,.014)
 # Low eaves beyond the plaster wall break the sky line. These do not extend the walkable set.
 for yc,width,base in [(-11.968,4.484,3.895),(-21.472,5.657,3.523),(-25.883,2.864,3.776)]:
  ridge=base+1.023
  B('巷远灰墙',29.369,yc,base*.487,3.82,width-.669,base+.197,plaster,.018)
  B('巷远檐下',27.349,yc,base-.148,.156,width-.302,.268,wood,.009)
  B('巷远灰脊',29.33,yc,ridge,.236,width+.116,.218,stone,.017)
  for sign in (-1,1):
   B('巷远坡瓦',29.332+sign*1.211,yc,base+.514,2.647,width,.151,stone,.023,(0,sign*.402,0))
  n=round(width/.169)
  for j in range(n):
   row=yc+width*((j+.5)/n-.5)
   h.rod('巷远瓦垄',(29.31,row,ridge+.081),(26.923,row,base+.102),.041,stone,N=7)
   if j%2==0:h.rod('巷远椽头',(27.544,row,base-.051),(26.889,row,base-.115),.048,wood,N=8)
def grove(s,h):
 import bmesh
 # Thin the small thatch of bamboo above the east passage. No volume below 2.5 m intrudes on the measured aisle.
 o=s.objects['树后密篁'];m=o.data;mx=o.matrix_world
 bm=bmesh.new();bm.from_mesh(m);marked=set()
 for v in bm.verts:
  x,y,z=mx@v.co
  in_street=9.478<x<12.456 and -37.203<y<-25.431 and 2.274<z<7.21 and sin(y*2.182)+cos(x*2.167)<1.485
  in_plaster=8.927<x<12.98 and -39.869<y<-30.728 and -.12<z<3.828
  if in_street or in_plaster:marked.add(v)
 unchecked=list(marked)
 while unchecked:
  a=unchecked.pop()
  for e in a.link_edges:
   v=e.other_vert(a)
   if v not in marked:marked.add(v);unchecked.append(v)
 assert len(marked)<len(bm.verts)*.52
 bmesh.ops.delete(bm,geom=list(marked),context='VERTS')
 bm.to_mesh(m);bm.free();m.update()
 # A stepped canopy behind the real street walls closes the gray horizon and breaks the spring light.
 rng=random.Random(74037);U=rng.uniform
 mats=[]
 for c in ['223322','29331E','31421D','43562F','6D7827','56692E','45551E','7D8238','48502A','818C42']:
  mat=roomlib.mat('庭外樟叶'+c,c,.625,style='leaf',glow=.049)
  mats.append(mat)
 bark=roomlib.mat('旧樟干','483529',.886,style='wood',axis=2)
 v=[];f=[];ids=[]
 blade_count=len(mats);mats.append(bark)
 # Short sprays on connected, tapered twigs. A folded blade has a broad shoulder and a drooping tip.
 def twig(a,b,r):
  d=(b-a).normalized();x=d.orthogonal().normalized()*r;y=d.cross(x)
  j=len(v)
  for c,t in ((a,1.),(b,.26)):
   v.extend(c+t*q for q in (x,-.51*x+.86*y,-.51*x-.86*y))
  for i in range(3):
   f.append((j+i,j+(i+1)%3,j+3+(i+1)%3,j+3+i));ids.append(blade_count)
 def spray(P,N,r):
  for j in range((N+10)//11):
   a=U(0,2*pi);span=U(.29*r,1.10*r)
   tip=P+V((span*cos(a),span*sin(a),r*U(-.581,.792)))
   mid=P.lerp(tip,.464)+V((U(-.102,.106),U(-.106,.106),U(.036,.237)))
   twig(P,mid,U(.006,.012));twig(mid,tip,U(.004,.008))
   for i in range(11):
    co=mid.lerp(tip,(i+U(.18,.92))/11)
    t=a+(-1 if i%2==0 else 1)*U(.45,1.531)
    length=U(.106,.254);width=length*U(.153,.262)
    axis=V((cos(t),sin(t),U(-.981,.575))).normalized()*length
    lateral=V((-sin(t),cos(t),U(-.537,.625))).normalized()*width
    up=axis.cross(lateral).normalized()*width
    q=len(v)
    v.append(co)
    for h,b,e in ((.241,.679,.051),(.482,1,.071),(.723,.667,-.061)):
     pt=co+axis*h+up*e
     v.extend([pt+lateral*b,pt+up*b*.273,pt-lateral*b])
    v.append(co+axis-up*U(.242,.715))
    f.extend([tuple(q+n for n in face)for face in [(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,8,5),(5,8,9,6),(7,10,8),(8,10,9)]])
    ids.extend([rng.randrange(blade_count)]*8)
 def leaves(P,N,r,w):
  for _ in range(N):
   a=U(0,2*pi);g=U(-1.,1.)
   span=U(.1,r);co=P+V((span*cos(a),span*sin(a),g*r*.659))
   t=U(0,2*pi)
   length=U(.131,.347)*w;wide=length*U(.177,.392)
   axis=V((cos(t),sin(t),U(-.951,.46)))*length
   side=V((-sin(t),cos(t),U(-.4,.45)))*wide
   half=co+axis*.478;j=len(v)
   v.extend([co,half+side,half+V((0,0,.32*wide)),half-side,co+axis])
   f.extend([(j,j+1,j+2),(j,j+2,j+3),(j+1,j+4,j+2),(j+2,j+4,j+3)])
   ids.extend([rng.randrange(blade_count)]*4)
 for ix,(x,y,z,r) in enumerate([(-13.6,-14.11,7.84,2.6),(-14.667,-21.513,6.82,3.277),(-6.417,-30.01,9.137,3.114),(-1.64,-31.491,8.14,2.91),(4.994,-30.748,8.169,2.736),(14.795,-28.585,7.316,2.41),(19.114,-21.843,7.512,3.26),(24.899,-22.171,6.17,2.752),(25.491,-10.257,7.666,2.542),(27.276,-15.039,7.836,3.296),(19.591,-10.728,6.572,2.311),(-14.14,-4.126,8.388,2.39),(16.90,-3.879,8.441,2.622),(-4.682,-41.93,7.058,2.718),(13.634,-45.186,7.481,3.562)]):
  trunk=V((x,y,z*.551));h.rod('街后香樟',(x+.391,y-.124,-.15),trunk,.268,bark,.126,14)
  for j in range(9):
   a=U(-.27,.22)+j*2.394;dist=r*U(.35,1.142)
   end=V((x+cos(a)*dist,y+sin(a)*dist,z+U(-1.317,.294)))
   elbow=trunk.lerp(end,.6)+V((U(-.53,.53),U(-.37,.37),U(-.56,.52)))
   h.rod('街后老枝',trunk,elbow,.094,bark,.057,10)
   h.rod('街后枝梢',elbow,end,.059,bark,.018,8)
   for q in range(5):
    ext=end+V((U(-1.124,1.124),U(-.962,.962),U(-.716,.937)))
    leaves(ext,119,U(.59,1.336),1.49)
 for px,py,pz in ((20.17,-27.471,3.997),(22.269,-26.731,4.551),(21.081,-13.281,4.464),(25.453,-18.151,4.265),(25.801,-14.361,3.794)):
  bottom=V((px,py,-.195))
  apex=V((px+U(-.31,.115),py+.291,pz))
  twig(bottom,apex,.133)
  for j in range(12):
   A=j*2.393+U(-.3,.3)
   start=bottom.lerp(apex,U(.291,.816))
   head=apex+V((cos(A)*U(.427,1.51),sin(A)*U(.327,1.369),U(-1.195,.792)))
   twig(start,head,.033);leaves(head,184,U(.64,1.062),.925)
 # Leaf-bearing boughs project fine, irregular light around the pails and towards the west wall.
 for i,(key,x,y,z,tx,ty,tz)in enumerate([
  ('西樟前挑',-3.96,-21.47,3.52,-.549,-22.664,5.997),
  ('西樟低枝',-4.07,-21.425,3.376,-5.543,-23.811,5.862),
  ('西樟横枝',-4.004,-21.34,3.324,-5.663,-18.826,5.039),
  ('南柳左挑',8.528,-25.967,3.349,4.449,-24.089,6.726),
  ('南柳枝梢',8.545,-25.945,3.489,7.32,-25.084,6.151),
  ('井东垂梢',11.382,-20.357,3.371,10.406,-18.37,5.144)]):
  a=V((x,y,z));b=V((tx,ty,tz))
  c=a.lerp(b,.383)+V((-.118,.397,.365))
  h.rod(key,a,c,.128,bark,.094,13);h.rod(key,c,b,.099,bark,.024,11)
  for j in range(16):
   bb=b+V((U(-2.64,2.772),U(-1.997,2.289),U(-1.114,1.018)))
   h.rod(key+'枝',b,bb,.027,bark,.008,8)
   spray(bb,267,U(.634,1.402))
 o=h.mesh('街后深浅叶团',v,f,mats[0],smooth=False)
 for p in mats[1:]:o.data.materials.append(p)
 for q in o.data.polygons:q.material_index=ids[q.index]
 print('LEAVES',len(marked),len(v),flush=True)
def bounce(s,h):
 # Bounced daylight at street level is deliberately separated from the inn exposure.
 for name,pt,target,watts,color,sz in [
 ('南口墙面漫反射',(10.882,-27.316,3.237),(10.706,-30.311,.472),259,(1,.889,.717),2.64),
 ('南巷天光',(11.311,-32.097,3.218),(10.69,-33.813,.772),396,(.837,.918,1),2.66),
 ('南巷回照',(10.77,-36.529,3.67),(10.04,-31.147,1.043),283,(1.,.826,.621),2.114),
 ('横街墙间反光',(9.27,-39.695,4.591),(10.76,-39.411,.888),578,(1.,.876,.712),3.2),
 ('东口天光',(19.481,-15.992,5.522),(24.442,-16.171,.711),634,(1,.923,.825),3.42),
 ('门内借光',(3.828,-13.921,2.469),(3.465,-9.127,1.782),112,(1,.779,.479),1.568),
 ('西舍墙脚反光',(-5.04,-18.963,2.444),(-8.128,-17.805,1.249),184,(1.,.863,.688),3.283),
 ('老樟树隙天光',(-4.769,-22.613,4.021),(-7.654,-20.271,1.789),126,(.714,.835,1.),2.164),
 ('立桶冷返',(5.829,-19.428,2.284),(6.327,-21.327,.211),33,(.718,.862,1),1.44)]:
  h.light(name,pt,target,watts,color,sz)
 for o in s.objects:
  if o.type!='LIGHT':continue
  if tag(o)=='门前浮光':o.data.energy*=.822
  if tag(o)=='井台树影':o.data.energy*=1.218
  if tag(o)=='檐外柔光':o.data.energy*=.592
  if tag(o)=='地面斜光':o.data.energy*=.827

