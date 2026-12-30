# Run with Blender --factory-startup in repo root
from pathlib import Path
path=Path(__file__).resolve()
exec(compile((path.parents[1]/'build.py').read_text('utf-8-sig').split("if __name__")[0],'build.py','exec'))
import numpy as np
refs=json.loads((out/'refs.json').read_bytes())
images={}
def photo(key,source,rect,metal=0,rough=.55,strength=.14):
 if source not in images:
  images[source]=bpy.data.images.load(str(Path(refs[source]).resolve()))
  images[source].pack()
 mat=bpy.data.materials.new(key);mat.use_nodes=True;mats[key]=mat
 mat['ref']=source;mat['rect']=rect
 tree=mat.node_tree;p=tree.nodes.get('Principled BSDF');t=tree.nodes.new('ShaderNodeTexImage');t.image=images[source]
 tree.links.new(t.outputs[0],p.inputs['Base Color']);tree.links.new(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=strength
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 b=tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.33;b.inputs['Distance'].default_value=.021
 tree.links.new(t.outputs[0],b.inputs['Height']);tree.links.new(b.outputs[0],p.inputs['Normal'])
 tree.links.new(t.outputs[0],p.inputs['Coat Roughness'])
 p.inputs['Coat Weight'].default_value=.18
 return mat
def uvmap(o,fn=None):
 m=o.data.materials[0]
 if 'rect' not in m:return
 mesh=o.data;uv=mesh.uv_layers.new();left,top,right,bottom=m['rect']
 dims=[max(.000001,max(abs(v.co[i]) for v in mesh.vertices)*2) for i in range(3)]
 for face in mesh.polygons:
  skip=max(range(3),key=lambda i:abs(face.normal[i]))
  a,b=[i for i in range(3) if i!=skip]
  if m.name in ['timber','darkwood','plank'] and dims[a]>dims[b]:a,b=b,a
  for l in face.loop_indices:
   j=mesh.loops[l].vertex_index;v=mesh.vertices[j].co
   if fn:u,t=fn(j,v)
   else:u,t=v[a]/dims[a]+.5,v[b]/dims[b]+.5
   uv.data[l].uv=((left+u*(right-left))/960,1-(bottom+t*(top-bottom))/540)
def figure(x,main):
 zone('02 · 造像 • 轮廓放样与正面投影')
 if main:
  profile=[(15,475,485),(19,471,490),(31,464,495),(34,462,497),(41,456,501),(58,456,503),(78,460,500),(84,458,500),(91,443,513),(102,432,527),(123,422,534),(140,414,536),(154,409,539),(174,405,546),(183,402,551),(190,392,560),(203,387,566),(216,387,568),(228,392,563),(231,393,563)]
  key='gilt';factor=.0147
 else:
  profile=[(44,270,277),(48,267,280),(59,264,282),(62,261,284),(81,261,286),(90,256,291),(106,250,297),(118,248,299),(145,254,297),(171,253,296),(187,247,293),(193,252,293),(208,256,299),(217,249,302)]
  if x>0:profile=[(h,a+413,b+410) for h,a,b in profile]
  key='jadeL' if x<0 else 'jadeR';factor=.0154
 photo(key,'palace',(0,0,960,540),.13 if main else .01,.72,.31)
 cx=480 if main else 273 if x<0 else 684
 coords=[];v=[];f=[];N=100;end=profile[-1][0]
 for j,h in enumerate(range(end,profile[0][0]-1,-1)):
  l,r=[np.interp(h,*[np.array(profile)[:,i] for i in [0,k]]) for k in [1,2]]
  for i in range(N):
   ang=2*pi*i/N;xx=(l+r)/2+sin(ang)*(r-l)/2
   radius=min((r-l)*.49,48 if main else 22)
   depth=-cos(ang)*radius
   if main:
    depth-=max(0,cos(ang))*(13*math.exp(-((h-207)/22)**2)+17*math.exp(-((xx-442)/14)**2-((h-136)/38)**2)+4*math.exp(-((xx-480)/5)**2-((h-64)/9)**2))
   depth+=.58*sin(ang*18+h*.043)
   v.append(((xx-cx)*factor,depth*factor,1.59+(end-h)*factor))
   coords.append((xx/960,1-h/540))
   if j:
    a=(j-1)*N+i;b=(j-1)*N+(i+1)%N;f.append((a,b,b+N,a+N))
 f.extend((tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))))
 o=geo('古铜坐像' if main else '白石侍像',(x,4.34,0),v,f,key)
 back=mats['bronze' if main else 'white'];o.data.materials.append(back)
 for p in o.data.polygons:
  p.use_smooth=True
  if p.normal.y>.18:p.material_index=1
 uvmap(o,lambda i,v:coords[i])
 a=1.33 if main else .51
 lathe('莲座',x,4.34,1.31,[(0,a),(.05,a*1.03),(.14,a*.97),(.23,a*1.03),(.29,a)],'bronze' if main else 'white',.63 if main else .86)
 for i in range(32):
  ang=i*pi/16;ball('莲瓣',x+cos(ang)*a,4.34+sin(ang)*a*(.62 if main else .83),1.46,.098*a,.086*a,.122,'bronze' if main else 'white')
def arc(n,points,r,m):
 v=[];f=[]
 for i,a in enumerate(points):
  d=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])).normalized()
  u=d.orthogonal().normalized();w=d.cross(u)
  for j in range(10):
   v.append(Vector(a)+r*(u*cos(j*pi/5)+w*sin(j*pi/5)))
   if i:
    k=10*(i-1)+j;l=10*(i-1)+(j+1)%10;f.append((k,l,l+10,k+10))
 return geo(n,(0,0,0),v,f,m)
def incense():
 zone('03 · 供案及香炉')
 for o in list(group.objects):
  if o.name.split('.')[0] in ('三足香炉','鎏金','炉耳','足','线香'):bpy.data.objects.remove(o,do_unlink=True)
 photo('taotie','palaceincense',(0,0,960,540),.28,.42,.24)
 y=-2.23;N=96
 profile=[(.2,.21),(.24,.32),(.305,.38),(.355,.41),(.425,.41),(.48,.385),(.515,.35),(.53,.34),(.54,.352),(.553,.326),(.626,.323),(.633,.35),(.663,.36),(.67,.315),(.59,.30),(.576,.273)]
 o=lathe('饕餮纹鼎',0,y,0,profile,'taotie',1,N)
 uvmap(o,lambda j,v:((477+v.x*365)/960,1-(441-(v.z-.2)*352)/540))
 lathe('香灰',0,y,.577,[(0,.29),(.01,.282)],'shadow',1,64)
 for h,r in [(.293,.372),(.321,.396),(.472,.395),(.531,.351),(.629,.344),(.66,.36)]:
  lathe('错金',0,y,h,[(0,r),(.005,r+.003),(.01,r)],'bronze',1,80)
 for i in range(3):
  t=i*2*pi/3;dx,dy=sin(t),-cos(t)
  arc('兽足',[(dx*r,y+dy*r,z) for r,z in [(.35,.035),(.31,.051),(.295,.135),(.32,.23),(.32,.28)]],.047,'patina')
  ball('兽首',dx*.33,y+dy*.33,.216,.085,.085,.079,'bronze')
  lathe('香',i*.046-.046,y,.596,[(0,.003),(.184,.003)],'oak')
 for sign in [-1,1]:
  arc('云耳',[(sign*r,y,h) for r,h in [(.326,.496),(.414,.55),(.39,.61),(.41,.71),(.479,.71),(.49,.68),(.463,.666)]],.031,'patina')
  ball('卷云',sign*.409,y,.682,.052,.05,.052,'bronze')
 for x in [-2.59,2.59]:
  for j in (1.48,2.02):box('包脚',x,j,.088,.21,.21,.176,'bronze')
 for i in range(4):
  box('石台线脚',0,3.48,.075+i*.075,11.77,.05,.07,'stone')
 for side in [-1,1]:
  for j in range(5):box('柱础',5.33,2.83,.05+.065*j,1-j*.019,1-j*.019,.063,'stone')
def sunray(pos,target,energy,angle):
 zone('91 · 布光')
 l=bpy.data.lights.new('日光','SPOT');l.energy=energy;l.spot_size=angle;l.spot_blend=.76;l.color=(1,.72,.46);l.shadow_soft_size=.22
 o=put('日光',l,pos);o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()

def treatments():
 global mats
 house=folder.name=='yuhang'
 if house:
  photo('timber','hall',(5,19,54,230),0,.49,.1)
  photo('darkwood','hall',(439,207,469,274))
  photo('plank','inn',(184,356,255,393))
  photo('paving','hall',(387,457,458,497),.04,.51)
  photo('panel','hall',(327,210,408,340))
  photo('facade','inn',(181,277,264,400))
  photo('window','inn',(190,283,257,336),0,.45,.64)
  photo('sign','inn',(428,242,527,268))
  photo('roofing','inn',(315,82,481,117))
  photo('rock','inn',(730,449,886,514))
 else:
  photo('slate','palace',(334,89,387,216),0,.44,.12)
  photo('relief','palace',(151,71,235,230),0,.45,.13)
  photo('lightwash','palacereverse',(8,47,91,207),0,.4,.19)
  photo('paving','palace',(596,473,656,511),0,.45,.12)
  photo('timber','palace',(259,320,268,349))
  photo('brocade','palace',(220,377,304,434))
  photo('lacquer','palace',(270,294,681,310))
  photo('tablet','stonegate',(429,145,530,204))
  photo('darkwood','palacereverse',(179,298,427,306))
 for o in list(s.objects):
  if o.type=='LIGHT' and o.data.type=='AREA':
   o.data.energy*=.48 if house else .37
  if o.type!='MESH' or o.data.uv_layers:continue
  key=o.data.materials[0].name;n=o.name.split('.')[0]
  if house:
   r={'wood':'timber','oak':'plank','beam':'darkwood','sand':'paving','paper':'window','tile':'roofing'}.get(key)
   if n in ['格','棂']:r='darkwood'
   if n in ['柱','支柱','柜','门框','桌脚','扶手','栏杆','栏']:r='timber'
   if n=='院':r='rock'
  else:
   r={'stone':'slate','edge':'slate','red':'brocade','sand':'paving','oak':'darkwood','beam':'timber'}.get(key)
   if n=='石墙' and o.dimensions.x<.5:r='lightwash'
   if n in ('供案','牙板','翘头'):r='lacquer'
   if n=='门匾':r='tablet'
  if n in ['砂岩','石板']:o.rotation_euler.z=random.randrange(4)*pi/2
  if r:
   o.data.materials[0]=mats[r];uvmap(o)
 if not house:
  zone('01 · 主供殿')
  for x in [-4.7,-1.76,1.76,4.7]:
   uvmap(box('刻框',x,5.299,2.86,1.38,.048,2.45,'relief'))
  for x in [-4.28,-1.24,2.7]:sunray((x+2,-1,5.23),(x,-2.2,0),720,.72)
  for x in [-2.12,0,2.12]:
   zone('91 · 布光');l=bpy.data.lights.new('灯影','POINT');l.color=(1,.35,.09);l.energy=13;l.shadow_soft_size=.35;put('灯影',l,(x,1.59,1.49))
 else:
  zone('04 · 大堂及柜台')
  uvmap(box('客栈匾额',0,-6.32,3.427,2.97,.22,.79,'sign'))
  for x in [-1,1]:
   uvmap(box('门扇',x*1.53,-6.53,1.476,1.02,.18,2.94,'timber',x*.77))
   ball('铺首',x*1.64,-6.88,1.42,.098,.08,.123,'bronze')
   for j in range(5):
    uvmap(box('前柱',x*(1.14+2.17*j),-6.18,3.54,.234,.35,7.08,'timber'))
   for j in range(3):
    uvmap(box('花窗门',x*(1.46+j*1.36),5.78,4.97,1.28,.074,2.72,'panel'))
  uvmap(box('客房门',-2.32,5.77,1.46,1.87,.11,2.91,'panel'))
  for z in [.21,.4,.62,.86]:
   uvmap(box('门槛',0,-6.27-z,.04-z*.08,4.95,.206,.12,'paving'))
  for x in [-3,1,4]:
   sunray((4.9,x,3.18),(1,x-1.7,0),1100,1.22)
  for pos in [(-3,-1.5,1.34),(2.34,-3.4,.88),(2.33,-.45,.88)]:
   x,y,z=pos
   arc('壶把',[(x+.137*cos(j*pi/16),y,z+.16+.18*sin(j*pi/16)) for j in range(17)],.012,'bronze')
   for k in [-.38,.38]:lathe('茶盏',x+k,y-.09,z,[(0,.045),(.085,.066),(.09,.06),(.025,.033)],'white')
  for j in range(27):
   t=random.uniform(-.19,.19);u=random.uniform(-.19,.19);ball('红枣',-2.85+t,-2.33+u,1.36+.07*random.random(),.049,.045,.048,'red')
  lathe('果盘',-2.85,-2.33,1.31,[(0,.21),(.085,.32),(.09,.28),(.04,.21)],'wood')
  for j in range(7):
   x=-2.33-j*.34
   lathe('酒瓮',x,1.28,0,[(0,.115),(.27,.158),(.38,.098),(.41,.119)],'bronze')
  for j in range(18):
   uvmap(box('柜面板',-2.38,-2.77+j*.248,.644,.06,.234,1.154,'timber'))
  for i in range(2):
   uvmap(box('梯梁',0,2.91+i*1.5,1.78,7.71,.11,.26,'timber'))
   list(group.objects)[-1].rotation_euler.y=math.atan(.18/.34)
  for i in range(9):
   uvmap(box('梁',i*1.2-4.8,0,6.99,.2,12,.29,'darkwood'))
  for j in range(10):
   uvmap(box('腰枋',0,-6.16,3.11+j*.061,19.62,.197,.056,'darkwood'))
  for j in range(90):
   x=-10.38+j*.233
   for side in [-1,1]:
    arc('筒瓦',[(x,side*6.78*t,7.339+1.65*(1-t)**2) for t in (0,.2,.4,.6,.8,1)],.079,'tile')
   ball('瓦当',x,-6.8,7.318,.094,.073,.093,'tile')
  s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.61,.76,.96,1);bg.inputs['Strength'].default_value=1.23
  zone('05 · 井台与院墙')
  for o in list(s.objects):
   if o.name=='院':bpy.data.objects.remove(o,do_unlink=True)
  for j in range(16):
   for k in range(24):
    uvmap(box('青砖',k*1.22-14+(j%2)*.61,-6.51-j,-.139,1.217,.996,.263,'rock',pi*random.randint(0,1)))
  for side in [-1,1]:
   uvmap(box('院墙',side*11.8,-11.3,1.2,.32,11,2.4,'paving'))
   box('檐',side*11.8,-11.3,2.49,.54,11,.2,'tile')
   uvmap(box('山墙',side*10,-6.13,3.54,.65,.55,7.08,'paving'))
   for z in [1.96,5.56]:
    for i in range(4):
     uvmap(box('格扇',side*(2.22+i*2.18),-6.157,z,1.87,.065,1.83,'window'))
  for j in range(14):
   a=pi*j/7
   uvmap(box('井栏',-5.86+.87*sin(a),-12.42+.87*cos(a),.35,.395,.23,.7,'paving',-a))
  lathe('井水',-5.86,-12.42,0,[(0,.8),(.17,.8)],'water')
  lathe('木桶',-6.48,-12.95,.7,[(0,.146),(.37,.21),(.38,.18),(.04,.12)],'oak')
  for j in range(6):
   x=sorted([-9.8,-9.2,9.4,10.6,-10.4,10.6])[j];y=random.uniform(-16.8,-9.8)
   for i in range(5):
    u=x+random.uniform(-.95,.95);z=random.uniform(6.4,10.5)
    arc('竹',[(x,y,0),(x,y,3.5),(u,y+.3,z)],.045,'patina')
    for w in range(4):
     v=(u+random.uniform(-1.34,1.34),y+random.uniform(-1.17,1.17),z+random.uniform(-2,.44))
     arc('枝',[(u,y+.3,z-.83),v],.016,'oak')
     for l in range(5):
      a=l*1.256;r=.35
      leaf=ball('叶',v[0]+cos(a)*r,v[1]+sin(a)*r,v[2]-.12,.42,.086,.018,'patina' if l%3 else 'bronze')
      leaf.rotation_euler=(.45,.47,a)
  light((-4,-9,10),1200,7)
  zone('91 · 布光');l=bpy.data.lights.new('晚照','SUN');l.energy=2.4;l.color=(1,.75,.5);l.angle=.065
  put('晚照',l,(0,0,10)).rotation_euler=Vector((.68,.63,-.64)).to_track_quat('-Z','Y').to_euler()
 for c in cams:
  if c.name=='palace':c.location.y=-6.21;c.rotation_euler=(Vector((0,1.6,1.487))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=23
  if c.name=='hall':c.data.lens=22;c.location.z=1.63
  if c.name=='inn':c.location=(0,-23.2,4.78);c.rotation_euler=(Vector((0,-5,4.04))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=21
  if c.name=='palaceincense':c.data.lens=36;c.data.dof.use_dof=True;c.data.dof.focus_distance=1.47;c.data.dof.aperture_fstop=3.2
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.shading.color_type='TEXTURE'
 s.cycles.samples=10;s.render.resolution_x=1440;s.render.resolution_y=810
 s.view_settings.exposure=-.36 if house else -.45
 (folder/'textures.json').write_text(json.dumps({m.name:m['ref'] for m in mats.values() if 'ref' in m}))
oldfinish=finish
def finish():
 if folder.name=='shuiyue':incense()
 treatments()
 oldfinish()
statue=figure
if 'inn' not in sys.argv:palace()
if 'palace' not in sys.argv:inn()

