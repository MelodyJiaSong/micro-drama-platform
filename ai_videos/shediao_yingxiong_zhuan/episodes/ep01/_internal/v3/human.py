import numpy as np
import random
# Camera-facing source coordinates on 416-square contact proof, in pixels. UV is bound to rotating 3D mesh vertices.
LANDMARKS=[
 (0,0,0,0,0,0),
 (214,143,85,207,242,306),(210,164,88,232,267,333),(212,169,84,237,266,320),
 (208,166,80,227,260,322),(210,178,86,246,274,328),(211,163,88,236,265,320),
 (215,158,84,227,263,331),(211,157,87,229,260,321),(210,153,83,219,253,323),
 (210,168,90,226,270,342),(210,164,88,228,266,326),(212,157,82,221,255,315),
 (210,156,92,221,263,324),(210,155,82,211,249,307),
 (210,178,91,236,277,338),(212,157,85,223,258,316)]
def load_heads():
 global datahead,skinned,ink,blinks,lick,horselegs
 skinned={};ink={};blinks={};lick={};horselegs={}
 with bpy.data.libraries.load(str(base/'source/head-hand.blend'),link=False)as(src,dst):dst.meshes=list(src.meshes)
 datahead={m.name:m for m in dst.meshes}
def tex_skin(k):
 m=bpy.data.materials.new('皮肤 · 角色%02d · 原创面谱'%k)
 m.use_nodes=True
 nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(base/'skin'/str(k)/'face.png'),check_existing=True)
 if not t.image.packed_file:t.image.pack()
 t.extension='EXTEND'
 bs=nt.nodes.get('Principled BSDF')
 attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='皮肤边界'
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=rgba(['','AD7858','A87656','AA775C','AD7860','BD8F78','D5A88F','A2725A','C59378','B17D5F','A77758','AE785B','9D704F','BC8669','BA8968','D6A07E','B38064'][k])
 nt.links.new(attr.outputs[0],mix.inputs[0]);nt.links.new(t.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs[0])
 bs.inputs['Roughness'].default_value=.467
 bs.inputs['Specular IOR Level'].default_value=.34
 if 'Subsurface Weight'in bs.inputs:bs.inputs['Subsurface Weight'].default_value=.103;bs.inputs['Subsurface Scale'].default_value=.0063
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=179;noise.inputs['Detail'].default_value=3
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.00032
 nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 m.diffuse_color=rgba('C59075' if k not in(6,8)else 'E4B795')
 return m
def face_mesh(k,parent,colour):
 # Shape variation preserves eye/iris assembly and offsets individual lower faces.
 nm='GEO-head_animation_realistic';u=datahead[nm].copy()
 u.name='可动头部_c%d'%k
 sk=tex_skin(k)
 x0,y0,pd,ny,ly,cy=LANDMARKS[k]
 sx=[1,.993,1.013,.96,1.02,.93,.943,1.045,.96,1.06,1.033,.97,.982,1.016,.956,1.08,.99][k]
 sz=[1,.97,.955,.97,.984,.935,.929,.98,.977,.962,1,.989,.992,.995,.97,1.061,.956][k]
 jaw=[1,.98,1.04,.991,1.03,.942,.93,1.02,.963,1.1,1.044,.936,1,1,.96,1.05,1.014][k]
 tchin=cy-ly
 vtx=np.array([v.co[:] for v in u.vertices],float)
 x,y,z=vtx.T
 low=np.clip((.302-z)/.11,0,1)**1.5
 ear=np.clip((abs(x)-.063)/.031,0,1)
 xx=x*sx*(1+low*(jaw-1))
 zz=(z-.310)*sz+.079
 yy=(y+.018)*.917+low*.007-(.008 if k in [7,9] else .005)*np.exp(-((z-.241)/.065)**2)*np.exp(-(x/.034)**2)
 xx*=1-.025*np.exp(-((z-.328)/.027)**2)*(k in [6,8])
 zz+=.00035*np.sin(28*x)
 # broad neutral light and hairline of the selected portrait. Ears and back of head get own material.
 su=x0+(x*pd/.0714)*(1+.055*np.clip((abs(x)-.032)/.035,0,1))
 sv=np.interp(z,[.10,.175,.229,.255,.271,.31,.38,.413,.45],[cy+52,cy,ly,ny,ny-.248*(ny-y0),y0,y0-87,y0-138,1])
 sv+=.9*np.sin((x+.001)*32)*np.exp(-((z-.31)/.025)**2)
 su=np.clip(su,x0-86,x0+86)
 sv+=np.sign(.229-z)*3*np.exp(-((z-.229)/.011)**2-(x/.025)**2)
 a=np.clip((-.021-y)/.048,0,1)*np.clip((.072-abs(x))/.016,0,1)*np.clip((z-.126)/.070,0,1)*np.clip((.067+np.clip((z-.225)*2,0,.019)-abs(x))/.013,0,1)
 attr=u.color_attributes.new(name='皮肤边界',type='FLOAT_COLOR',domain='POINT')
 attr.data.foreach_set('color',np.column_stack([a,a,a,np.ones(len(a))]).astype('float32').reshape(-1))
 zz+=np.where(z<.2282,.0049,-.00292)*np.exp(-((z-.227)/.013)**2-(x/.022)**2)*np.clip((-.073-y)*30,0,1)
 zz+=np.sign(z-.309)*.00194*np.exp(-((abs(x)-.0358)/.016)**2-((z-.31)/.012)**2)*np.clip((-.073-y)*40,0,1)
 zz-=(.0066 if k in(6,5)else .0072)*np.exp(-((z-.228)/.014)**2-((abs(x)-.016)/.009)**2)*np.clip((-.08-y)*50,0,1)
 yy+=np.clip((-.12-y)*18,0,1)*np.exp(-((z-.272)/.028)**2-(x/.015)**2)*.006*(k in [5,6,8])
 uv=u.uv_layers.new(name='肖像投影')
 uv.active_render=True;u.uv_layers.active=uv
 for j,l in enumerate(u.loops):
  i=l.vertex_index;uv.data[j].uv=(float(su[i]/416),float(1-sv[i]/416))
 u.materials.clear();u.materials.append(sk);u.materials.append(mat(colour));u.materials.append(mat('201B1B'))
 for f in u.polygons:
  f.use_smooth=True
  cx,py,oz=f.center
  if oz<.054:f.material_index=1
  if (py>-.014 and oz>.214)or (py>-.063 and oz>.344)or oz>.415:f.material_index=2
 # fit the lower base of the head inside the robe and hide flared shoulders of the mesh
 taper=np.clip((z-.089)/.091,0,1)
 xx*=.4+.6*taper
 yy*=.51+.49*taper
 zz=np.where(z<.118,-.098+(z-.118)*.19,zz)
 coords=np.column_stack([xx,yy,zz])
 u.vertices.foreach_set('co',coords.astype(np.float32).reshape(-1));u.update()
 face=add('原创演员%02d · 头部'%k,u,parent)
 face['geometry']='Head (Animation) - Realistic / Dan Ulrich / CC0'
 face['portrait']=str(k)
 face.shape_key_add(name='基础')
 blink=face.shape_key_add(name='闭眼');jawkey=face.shape_key_add(name='发声');grin=face.shape_key_add(name='嘴角');brow=face.shape_key_add(name='眉峰');pain=face.shape_key_add(name='蹙眉')
 for i,(px,py,pz)in enumerate(vtx):
  if py>-.09:continue
  brow.data[i].co.z+=.0066*math.exp(-((abs(px)-.034)/.022)**2-((pz-.335)/.014)**2)
  tnt=math.exp(-((abs(px)-.023)/.017)**2-((pz-.332)/.013)**2)
  pain.data[i].co.z-=.0054*tnt;pain.data[i].co.x-=.0033*tnt*(1 if px>0 else -1)
  q=abs(abs(px)-.0358)
  if q<.022 and abs(pz-.31)<.015:
   blend=math.exp(-((pz-.310)/.0102)**2)*max(0,1-(q/.022)**4)
   blink.data[i].co.z-=(.006 if pz>.3101 else -.0029)*blend
   blink.data[i].co.y-=.0018*blend
  if pz<.231 and pz>.17 and abs(px)<.055:
   jawkey.data[i].co.z-=.009*min(1,(.232-pz)/.006)*math.exp(-(px/.041)**2)
  if abs(pz-.229)<.019:
   grin.data[i].co.z+=.005*math.exp(-((abs(px)-.022)/.013)**2-((pz-.23)/.013)**2)
 grin.slider_min=-1
 blinks[k]=[blink,jawkey,grin,brow,pain];lick[k]=[]
 sub=face.modifiers.new('光顺肌肤','SUBSURF');sub.levels=1;sub.render_levels=1
 for sg in (-1,1):
  ax=.03585*sg*sx
  sy=-.0898
  eye_center=Vector((ax,sy,.079+sg*.00025))
  me=oval('巩膜',parent,eye_center,(.0140,.01328,.01305),'BDA994')
  aim=bone('目光',parent,eye_center);lick[k].append(aim)
  me=oval('虹膜',aim,(-.0003,-.01155,-.0005),(.0068,.00206,.00632),'3D261F')
  me=oval('瞳仁',aim,(-.00036,-.01337,-.0005),(.0035,.00046,.00345),'120D0C')
  oval('眼神光',aim,(-.0026,-.01369,.00145),(.00085,.0004,.00059),'F5D8BD')
 return face
def cable(n,P,pts,r,shade,w=None):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_resolution=1;cu.bevel_depth=r
 spl=cu.splines.new('BEZIER');spl.bezier_points.add(len(pts)-1)
 for j,pt in enumerate(pts):
  p=spl.bezier_points[j];p.co=pt;p.handle_right_type='AUTO';p.handle_left_type='AUTO'
  if w:p.radius=w[j]
 cu.materials.append(mat(shade))
 return add(n,cu,P)
def coiffure(k,P,hair,edge):
 rng=random.Random(827+k)
 oval('后脑发束',P,(0,.045,.108),(.090,.088,.108),hair)
 oval('顶发',P,(0,.013,.181),(.088,.089,.037),hair)
 for a in (-1,1):
  cable('鬓边',P,[(a*.074,-.043,.159),(a*.081,-.047,.093),(a*.079,-.041,.044)],.014,hair,[.57,1,.18])
  for j in range(7):
   xx=.075+rng.uniform(-.004,.004)
   cable('鬓丝',P,[(a*xx,-.047,.145),(a*(xx+.009),-.049,.079),(a*xx,-.042,.027+.017*rng.random())],.0014,'312922' if j%2 else hair,[1,.87,.14])
  for j in range(26):
   t=(j+.4)/27
   xx=.089*(1-.59*t)
   cable('束发纹',P,[(a*.075*(1-t),-.049-.018*sin(t*1.59),.136+.044*t),(a*xx,-.028,.161+.051*t),(a*.067*(1-t),.069,.204+.012*t),(a*.024,.075,.228)],.00235,hair if j%3 else '241D1B',[.055,1,.66,.1])
 if k in (4,6,7):
  for xx in [-.04,-.016,.016,.04]:
   cable('垂发',P,[(xx,.097,.173),(xx*1.3,.116,.073),(xx,.114,-.044),(xx*1.2,.182,-.203)],.031,hair,[1,1.15,.81,.34])
 if k in (1,2,3,4,5,6,7,8,9):
  # temple strands tied from both sides to the rear bun
  for a in (-1,1):
   for j in range(9):
    k1=j/9
    cable('发纹',P,[(a*.082,-.044,.099+.053*k1),(a*.096,-.004,.124+.042*k1),(a*.084,.067,.14+.041*k1),(a*.056,.101,.153+.036*k1),(a*.03,.104,.199)],.0026,'322822' if j%3==1 else hair,[.04,.88,.77,.7,.18])
 if k not in (1,5,9,10,11,12,13) and not(k==8 and globals().get('pl')in ('deal','turn','bed','journey','stop','last','market')):
  oval('髻',P,(0,.062,.238),(.053,.056,.059),hair)
  for j in range(18):
   a=2*pi*j/18
   cable('髻纹',P,[(.032*cos(a),.061+.032*sin(a),.189),(.055*cos(a),.062+.058*sin(a),.239),(.036*cos(a+.64),.063+.042*sin(a+.64),.283),(.002,.058,.299)],.0028,'3D3127' if j%3==1 else hair,[.62,.87,.93,.23])
  rod('发圈',P,(0,.062,.232),(0,.062,.247),.059,edge)
  rod('簪子',P,(-.087,.066,.259),(.083,.066,.24),.0048,'A28851')
 if k in (1,5):
  h='252329' if k==1 else '343A4A'
  loft('布巾',P,(0,0,0),[(.147,.094,.115),(.157,.103,.121),(.187,.112,.128),(.231,.09,.104),(.243,.034,.04)],h,32)
  cable('巾结',P,[(0,.111,.16),(-.024,.125,.061),(.004,.15,-.084)],.021,h)
  if k==5:
   for j in range(12):oval('发辫',P,(-.102,.042-.011*j,.074-.024*j),(.019,.021,.023),hair)
 if k in (1,4,7,9,12):
  oval('颔须',P,(0,-.083,-.052),(.045,.033,.029),hair)
  for j in range(48):
   v=(j-23.5)/24;h=rng.choice([hair,hair,'4D4239' if k==1 else '2E241F'])
   zz=-.053+v*v*.02
   cable('颔须',P,[(v*.052,-.103+.035*abs(v),-.012+.018*abs(v)),(v*.045,-.121+.028*abs(v),zz+.012),(v*.026,-.108-.017*rng.random(),zz-(.048 if k not in [1,7]else .093)*rng.uniform(.65,1.04))],.0039,h,[.21,1,.11])
def hand(k,P,side,h):
 me=datahead['Hand  - Realistic'].copy()
 me.materials.clear();me.materials.append(mat(h));me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
 for point in me.vertices:
  x,y,z=point.co
  if z>.0:point.co.z=.117*z
  if z<-.076:
   q=min(1,(-z-.076)/.12)
   point.co.y-=.052*q*q
   point.co.z+=.019*q*q
   point.co.x*=1-.071*q
 obj=add('指掌',me,P,(0,0,.001));obj.scale=(.83,.84,.81);obj.rotation_euler.z=side*1.18
 if side==-1:
  for v in me.vertices:v.co.x=-v.co.x
  me.flip_normals()
 sub=obj.modifiers.new('手背','SUBSURF');sub.levels=1;sub.render_levels=1
 return obj
