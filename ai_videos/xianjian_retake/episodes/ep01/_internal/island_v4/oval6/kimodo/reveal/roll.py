import bpy as bp,json,math,os,sys,numpy as np,random
from mathutils import Vector as V,Quaternion as Q
from math import sin,cos,pi,radians
from pathlib import Path
K=Path(__file__).parent;sc=bp.context.scene;bp.context.preferences.filepaths.save_version=0
sc.frame_set(1)
X,Y,Z=[V(u)for u in [(1,0,0),(0,1,0),(0,0,1)]]
src=Path('C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/ovalopen.py').read_text('utf8')
exec(src[src.index('def collection('):src.index("collection('01  •")])
exec(src[src.index('def leaf('):src.index('def dryad(')])
# Clear the small gap behind the rock. Move the original cliff foliage back with its tree.
for o in list(sc.objects):
 if not o.users_collection[0].name.startswith('03') or o.type!='MESH' or o.parent:continue
 if o.name.startswith(('Wet moss','Broken rock')):
  o.hide_render=True;o.hide_viewport=True;continue
 a,b=[V([fn(v[j]for v in [o.matrix_world@V(z) for z in o.bound_box])for j in range(3)]) for fn in (min,max)]
 c=(a+b)*.5
 if o.name.startswith(('Talus','Shrub','Hill')) and c.x>7.42 and -.5<c.y<6.10:
  o.location.x+=3.85;continue
 if o.name.startswith(('Buttress','Shrub','Crook','Aerial root','Banyan','Canopy','Haze','Talus','Leaf','Hill')) and 3.75<c.x<10.86 and c.y>2.4 and a.y<5.55:o.location.y+=2.11
collection('07 • Stone at the turn')
r=random.Random(194)
origin=V((7.76,1.42,0));A=V((.8,-.6,0));B=V((.6,.8,0))
def pos(x,y,z):return origin+A*x+B*y+Z*z
def stone(dx,dy,w,h,z,base):
 ring=[(-.91,-.43),(-.48,-.98),(.56,-.96),(.99,-.41),(.93,.61),(.54,.96),(-.53,1),(-.98,.49)]
 pts=[];faces=[];n=len(ring)
 for i,(m,q)in enumerate([(1,-.155),(.986,.44),(.812,.89),(.59,1)]):
  for j,(x,y)in enumerate(ring):pts.append(pos(dx+w*(x*m+r.uniform(-.043,.043))+i*.024,dy+h*(y*m+r.uniform(-.067,.067)),z*(q+r.uniform(-.038,.038)-.043*x)))
  if i:
   for j in range(n):
    u=(i-1)*n+j;v=(i-1)*n+(j+1)%n
    faces.extend([(u,v,u+n),(u+n,v,v+n)])
 faces.extend([list(range(7,-1,-1)),list(range(24,32))])
 o=mesh('Slate',pts,faces,base)
 for name in ['485E64','5D6D72','637E56','849749','5E7840']:o.data.materials.append(mat(name))
 for f in o.data.polygons:
  f.material_index=(r.choice([0,0,1,2]) if f.index<32 else r.choice([3,4,5]) if f.index!=48 else 0)
stone(0,0,1.545,.695,2.10,'3B515A')
stone(1.4,-.1,.668,.55,1.39,'344A51')
stone(-1.34,-.01,.446,.416,.94,'374E5B')
stone(-.32,-.75,.733,.267,.49,'394C4D')
for i in range(15):
 x=r.uniform(-1.33,1.66);v=pos(x,-.90,r.uniform(.018,.04))
 ball('Stone chip',v,(r.uniform(.08,.29),r.uniform(.09,.21),r.uniform(.07,.19)),r.choice(['475763','3B515C','61735F']),n=1)
for j in range(8):
 p=pos(-1.61+j*.473,-.795,0)
 for i in range(6):leaf(None,p,r.uniform(0,6.3),r.uniform(.12,.43),r.uniform(.12,.49),.085,.068,r.choice(['34775A','91AF52','597D47','517F35']),.19)
# A small fern sways before the horns come over the rim.
fern=obj('Stir before the crown')
for i in range(11):leaf(fern,(0,0,0),i*.61,r.uniform(.16,.53),r.uniform(.05,.26),.117,.073,r.choice(['608239','97BB53','7AA257']),.11)
for t,k in [(0,0),(468,0),(472,32),(476,-25),(479,18),(483,-9),(490,7),(498,0)]:
 point(fern,round(1.6*t)+1,pos(-.67,-.1,2.052),Q(Y,radians(k)))
boss=bp.data.objects['Thorn crown'];sh=bp.data.objects['Crown shadow']
for horn in boss.children:
 if horn.name.startswith('Curled horn'):
  horn.data=horn.data.copy();horn.data.materials[0]=mat('699A6A')
path=np.load(K/'emerge.npy');cams=np.load(K/'cams.npz')
d=json.loads((K.parent/'choice'/'action.json').read_text('utf8'))
c1=bp.data.objects['Action coverage'];c2=bp.data.objects['Body mechanics']
for o in [boss,sh]:o.animation_data_clear()
for j,row in enumerate(d):
 t=row['src'];f=j+1
 if t<=540:
  x,y,z,yaw,lean=path[j];loc=V((x,y,z));s=2.12
  ori=Q(Z,radians(yaw))@Q(Y,radians(lean))
 else:
  old=float(2.12*(1+.031*sin(t*.226))*(1-.319*ease((t-1058)/24)))
  loc=V(row['boss'])-Z*old*.337
  w=ease((t-540)/8)
  s=2.12+(old-2.12)*w
  weight=lambda t,a,b,c,e:ease((t-a)/(b-a))*(1-ease((t-c)/(e-c)))
  tilt=.065*sin(t*.163)-.23*weight(t,943,956,964,978)+.325*ease((t-1058)/20)-1.576*ease((t-1142)/27)
  ori=Q(Z,radians(6*(1-w)+w*11*sin(t*.084)))@Q(Y,radians(-1)*(1-w)+w*tilt)
 point(boss,f,loc,ori,s)
 point(sh,f,(loc.x,loc.y,0),None,(.41*s,.344*s,.008))
 row['boss']=list(loc+Z*(s*.337))
 for typ,camera in [('main',c1),('side',c2)]:
  if not ((typ=='main'and 750<=j<872)or(typ=='side'and 388<t<604)):continue
  parm=cams[typ][j];c,e=V(parm[:3]),V(parm[3:6])
  point(camera,f,e,(c-e).to_track_quat('-Z','Y'))
  if typ=='main'and j==750:camera.data.lens=parm[-1];camera.data.keyframe_insert('lens',frame=f)
(K/'action.json').write_text(json.dumps(d),'utf8')
for m in sc.timeline_markers:
 if m.name.startswith('F15'):m.name='F15 · From behind the stone'
sc.frame_set(1);sc.render.filepath='//frames/'
bp.ops.wm.save_as_mainfile(filepath=str(K/'Exchange.blend'),compress=True)
sc.render.resolution_percentage=60;sc.display.render_aa='FXAA'
for n in (751,780,796,813):
 sc.frame_set(n);sc.render.filepath=str(K/f'f{n}.jpg');bp.ops.render.render(write_still=True)
