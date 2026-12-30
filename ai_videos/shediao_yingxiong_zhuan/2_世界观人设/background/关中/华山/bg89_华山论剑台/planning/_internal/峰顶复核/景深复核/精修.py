import bpy,math,sys,json,random,hashlib,numpy as np
from mathutils import Vector,Matrix,noise
from math import pi,sin,cos,sqrt
from pathlib import Path
root=Path(__file__).resolve().parent
stage=root/'新稿';stage.mkdir(exist_ok=True)
src=root.parent/'新稿/bg89.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='0d8f671d2efbe64f527dc8e52b2d6ca181a560b407ebc56c25076c295377baf1'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;night=bpy.data.scenes['华山论剑台 · 月隐']
t=(root.parent/'峰顶.py').read_text('utf8')
exec(t[t.index('def rgb'):t.index('floor=rockmat')]+t[t.index('def obj'):t.index('def coords')])
random.seed(14663);R=random.uniform;C=random.choice
def col(n):return next(c for c in s.collection.children if c.name.startswith(n))
edge=col('02');trees=col('04');hills=col('05');extra=col('08');cams=col('06')
stone=bpy.data.materials['山壁 · 淡黄苔与灰麻'];slate=bpy.data.materials['深岩 · 断层']
exec(t[t.index('def rock('):t.index('# Bare')])
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
# Broken granite flanks, linked terrain shared by the three scenes
def xyz(o):
 a=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def put(o,a):
 o.data.vertices.foreach_set('co',np.ascontiguousarray(a,dtype=np.float32).ravel());o.data.update()
def blur(a,width):
 x=np.arange(a.shape[1]);f=np.minimum(x,len(x)-x)
 return np.fft.ifft(np.fft.fft(a,axis=1)*np.exp(-.5*(2*pi*width*f/len(x))**2),axis=1).real
for o in list(hills.objects):
 if o.name.startswith('云岭'):
  a=xyz(o).reshape(43,1570,3);rad=int(o.name.split()[2])
  z=a[:,:,2];q=blur(z,4.1);w=blur(z,17)
  z[:]=.13*z+.31*q+.56*w-rad*(.056 if rad>350 else .013)+rad*.016*np.sin(np.linspace(0,pi*12,1570,endpoint=False)+rad*.8)
  put(o,a)
 elif o.name.startswith(('冠峰','山腰','危峰')):
  a=xyz(o);x,y,z=a.T
  d=.48*np.sin(x*1.62+y*.78+z*.071)+.51*np.sin(x*.4+y*.83-z*.057)+.35*np.sin(y*1.59-z*.15)
  zz=z.max()
  z[:]=zz+(z-zz)*.98+1.5*d-2+.15*x.mean()*sin(.3*y.mean())+R(-3.4,1.4)
  x+=.67*d;y-=.35*d
  put(o,a)
# Air perspective with increasing brightness down into the gorge
def haze(mat):
 global tree
 tree=mat.node_tree
 g=node('NewGeometry');pos=g.outputs['Position'];sp=node('SeparateXYZ');setv(sp,0,pos);z=sp.outputs[2]
 wave=tex(vec('MULTIPLY',pos,(.067,.066,.113)),.62,6,.61,.24)
 h=mathn('MULTIPLY_ADD',wave,17,z);h=mathn('MULTIPLY_ADD',h,.013,.34)
 fac=colour(h,[(0,'ebebeb'),(.17,'bcbcbc'),(.39,'555555'),(.64,'000000')])
 v=tex(vec('MULTIPLY',pos,(.75,1,.15)),.7,6,.63,.38)
 depth=node('CameraData').outputs['View Distance']
 tint=colour(mathn('MULTIPLY',depth,.0014),[(0,'506078'),(.24,'70839a'),(.86,'b8bdc9')])
 bright=mix(tint,'fcf6ee',fac)
 out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
 old=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
 rock=old.inputs['Base Color'].links[0].from_socket
 glints=colour(v,[(.26,'30323c'),(.46,'69717b'),(.67,'aba396'),(.78,'e8e1c9')])
 strip=colour(tex(vec('MULTIPLY',pos,(.37,.44,.077)),.9,5,.58),[(.35,'171717'),(.64,'ececec')])
 setv(old,'Base Color',mix(rock,glints,mathn('MULTIPLY',strip,.77)))
 f=mathn('SUBTRACT',1,mathn('MULTIPLY',mathn('POWER',2.71828,mathn('MULTIPLY',depth,-.0021)),mathn('SUBTRACT',1,mathn('MULTIPLY',.86,fac))))
 bs=node('MixShader');setv(bs,0,f);setv(bs,1,old.outputs[0]);setv(bs,2,emit(bright,1.07));setv(out,0,bs.outputs[0])
 layout(tree)
for name in ['远山 · 空气透视','远山 · 林带']:haze(bpy.data.materials[name])
# Thin veils, broken up along view distance to keep the lower layers from stacking as hard shelves.
m=bpy.data.materials['谷雾 · 随地势断开'];tree=m.node_tree;tree.nodes.clear()
g=node('NewGeometry');pos=g.outputs['Position'];wa=tex(pos,.029,5,.67,.15);wb=tex(pos,.14,6,.6,.28)
u=mathn('MULTIPLY_ADD',wb,.41,wa);den=colour(u,[(.42,'000000'),(.7,'7f7f7f'),(.87,'c6c6c6')])
tint=colour(u,[(.4,'728598'),(.74,'cdd4dc'),(.92,'fff7e4')])
sh=node('MixShader');setv(sh,0,den);setv(sh,1,node('BsdfTransparent').outputs[0]);setv(sh,2,emit(tint,1.29));setv(node('OutputMaterial'),0,sh.outputs[0]);layout(tree)
# Dense rock islands around the far crests, small windswept pines with irregular multilevel branches
far=bpy.data.materials['远山 · 空气透视'];forest=bpy.data.materials['远山 · 林带']
for x,y,z,w in [(-30,58,1.8,8),(37,65,3,10),(-55,73,5,11),(72,106,11,12),(53,21,-3,9),(-19,37,-8,4),(-41,50,-3,5),(-59,-86,5,8),(48,-61,-4,9)]:
 for j in range(6):
  r=w*R(.23,.55);dx=R(-1,1)*w;dy=R(-1,1)*w;top=z-abs(dx)*.57+R(-2.8,1.2)
  o=rock('峰林 · 花岗岩节理',x+dx,y+dy,-48,r,r*.83,48+top,far,hills,n=32,rings=35,lean=R(-.51,.51))
 a=xyz(o);xx,yy,zz=a.T;xx+=.11*np.sin(yy*6+zz*.22);yy+=.087*np.sin(xx*7-zz*.37);put(o,a)
for o in list(hills.objects):
 if o.name.startswith(('峰林','山腰','危峰','冠峰')):
  a=xyz(o);x,y,z=a.T
  if x.mean()>0 and y.mean()/x.mean()<.68:
   cy=y.mean();cx=x.mean()
   y[:]=cy+1.55*(y-cy);x[:]=cx+1.43*(x-cx)
   z[:]-=min(22,max(0,x.mean()*.27))+.5*(x-cx)
   put(o,a)
for side in [-1,1]:
 for j in range(13):
  x=side*R(42,150);y=R(138,215)
  rock('层峦 · 远岫',x,y,-132,R(25,53),R(29,50),R(117,135),forest,hills,n=42,rings=26,lean=R(-.6,.6))
vv=[];ff=[]
for o in list(hills.objects):
 if not o.name.startswith(('峰林','冠峰','山腰','危峰')):continue
 a=xyz(o);Z=a[:,2].max()
 idx=np.flatnonzero(a[:,2]>Z-4.3)
 for j in random.sample(list(idx),min(19,len(idx))):
  x,y,z=a[j];ht=R(.5,2.15)
  lean=R(-.33,.13)
  for q in range(3):
   b=len(vv);r=R(.17,.31)*ht*(1-q*.21)
   for i in range(6):
    phi=i*pi/3+R(-.18,.18)
    vv.append((x+lean*q*.3+r*cos(phi),y+r*sin(phi),z+(.23*q+R(-.12,.12))*ht))
   vv.append((x+lean*(q+1)*.31,y,z+ht*(.58+.21*q)))
   for i in range(6):ff.append((b+i,b+(i+1)%6,b+6))
mesh('岩脊 · 侧柏林带',hills,vv,ff,[forest])
# Striated crags at the entry and outside the playing area
save=random.getstate()
for x,y,z,w,r,h,lean in [(-2.86,-7.54,-.42,1.07,.71,2.32,-.42),(-2.64,-7.18,-.3,.64,.63,1.44,.39),(-2.39,-7.9,-.38,.77,.55,1.1,-.38),(3.68,-7.03,-.33,1.41,1.21,1.83,.25),(3.03,-7.69,-.29,.61,.83,1.06,.19),(-3.55,7.87,-.53,.75,.69,1.2,.32)]:
 o=rock('入口 · 层裂岩',x,y,z,w,r,h,stone,edge,n=57,rings=41,lean=lean)
 if x<0 and y<0:o.location.y+=2.78;o.location.x-=.48
 a=xyz(o);xx,yy,zz=a.T;xx+=.016*np.sin(yy*25+zz*8);put(o,a)
for o in trees.objects:
 if o.name in ['松 · 枝干','松 · 针簇']:
  a=xyz(o);a[:,1]=(a[:,1]+5.82)*.70-4.15;a[:,0]=(a[:,0]+5.82)*.91-5.72;put(o,a)
for o in s.objects:
 if o.name=='崖石 · 分景.006':o.location.y+=1.03
 if o.name.startswith('前景 · 碎岩') and o.location.z<-.2:o.location.z-=.36
for o in extra.objects:
 if o.name=='素幡 · 可选':o.location.x-=.82;o.location.y+=.58
 if o.name=='素幡 · 可选.001':o.location.y-=.44
 if o.name=='素幡 · 可选.002':o.location.x-=.72
# Quartz veins and areas of lichens in stone, slightly more reflective on the weathered floor
for mat in [stone,slate,bpy.data.materials['风磨石坪 · 石英裂隙']]:
 tree=mat.node_tree;bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
 g=node('NewGeometry');p=g.outputs['Position'];stretch=vec('MULTIPLY',p,(1.13,.37,.28));n=tex(stretch,3,5,.56,.24)
 cut=colour(n,[(.1,'000000'),(.468,'000000'),(.475,'eeeeee'),(.48,'777777'),(.492,'000000')])
 dep=tex(p,1.85,6,.66,.37)
 patina=colour(dep,[(.29,'ffffff'),(.41,'929292'),(.475,'000000')])
 orig=bs.inputs[0].links[0].from_socket
 cl=mix(orig,mix('525143','a0a068',tex(p,22,6)),mathn('MULTIPLY',patina,.55))
 setv(bs,0,mix(cl,'babcc0',mathn('MULTIPLY',cut,.325)))
 setv(bs,'Roughness',colour(dep,[(.24,'969696'),(.54,'dfdfdf'),(.71,'ffffff')]))
 layout(tree)
# Morning skylight and dusk 
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.34
sun.data.energy=6.85;sun.data.angle=.020
night.view_settings.exposure=-1.05
tree=night.world.node_tree
bg=tree.nodes.get('Background')
v=vec('SCALE',node('TexCoord').outputs['Normal'],-1);sp=node('SeparateXYZ');setv(sp,0,v)
grad=colour(mathn('ADD',sp.outputs[2],.2),[(.1,'8c96af'),(.2,'c9b3a2'),(.31,'5a7895'),(.57,'203854'),(.84,'172039')])
cl=colour(tex(vec('MULTIPLY',v,(3,2.5,11)),1.6,6,.59,.44),[(.38,'000000'),(.74,'cccccc')])
setv(bg,'Color',mix(grad,'748394',cl))
night.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.94
for o in night.objects:
 if o.type=='LIGHT'and o.data.type=='AREA':o.data.energy=2750
for sc in [s,night]:
 sc.cycles.samples=24;sc.cycles.transparent_max_bounces=9
lamps=next(c for c in night.collection.children if c.name.startswith('10 '))if any(c.name.startswith('10 ')for c in night.collection.children)else night.collection
light=obj('将晓 · 散射补光',bpy.data.lights.new('曙蓝','AREA'),lamps)
light.location=(1,1.2,8);light.data.energy=1520;light.data.size=12;light.data.color=(.5,.66,1.)
a=next(o for o in s.objects if o.name.startswith('A ·'))
j=next(o for o in s.objects if o.name.startswith('J ·'))
s.camera=a
# Same camera as the artistic version. Separate scene, no edits to global visibility on the user's side.
extra.hide_viewport=extra.hide_render=False
art=s.copy();art.name='华山论剑台 · 亭旗备选';art.camera=j;art.use_fake_user=True
art.render.filepath='//../bg89_亭旗备选.jpg'
for sc in [s,night]:
 sc.view_layers[0].layer_collection.children[extra.name].exclude=True
 sc['用途']='第40回空间预演，无亭旗。选场景「华山论剑台 · 亭旗备选」查看美术推定。'
art['用途']='与无亭旗版共用 J 机位和地形。观峰亭和素幡均为美术推定。'
bpy.context.window.scene=s
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.clip_end=3500;space.shading.color_type='MATERIAL';space.region_3d.view_perspective='CAMERA'
   space.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(stage/'bg89.blend'),compress=True)
