import bpy,math,sys,json,hashlib,os
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi,radians
base=Path(__file__).resolve().parent
drama=base.parents[3]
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
  m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=rgba(h);m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=m.diffuse_color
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
for mod in ['human','wardrobe','stage_toolkit','climate','setdress','landscape','fiber','gripper','horse','cast','props','inserts','contact','perform']:exec(compile((base/(mod+'.py')).read_text('utf8'),mod+'.py','exec'))
def setstage(pl):
 if pl in ['inn','home','bed','stop','shed','guo','last','deal']:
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
  for j in range(9):oval('痕迹',None,(.21*sin(j),-.67-.217*j,.001),(.017+.013*abs(sin(j)),.021+.029*abs(sin(j+.3)),.002),'882E29')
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
 global pl,s,props,horses,relevant,active_voices,gloved
 pl=place;props=[];horses={};gloved={}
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
 load_heads()
 setstage(pl);wardrobe_stage(pl);climate(pl);setdress(pl);landscape(pl)
 fixed=[o for o in s.objects if o.type in ('MESH','CURVE')]
 for o in fixed:o.color=(.48,.5,.52,1)
 relevant=[r for r in allshots if r['place']==pl]
 cam=add('EP01 相机',bpy.data.cameras.new('EP01'));s.camera=cam;cam.data.clip_start=.03
 actors={k:person(k) for k in sorted({int(k)for r in relevant for k in r['actors']})}
 for k,fig in actors.items():kit(k,fig)
 manifest=[];f=1
 for r in relevant:
  fr=f;to=f+r['frames']-1;f=to+1;active_voices=[c for c in voice_list if c['sid']==r['sid']]
  s.timeline_markers.new(r['key']+' '+r['title'],frame=fr)
  for k,fig in actors.items():animate(k,fig,r,fr,to)
  e=Vector(r['eye']);t=Vector(r['at']);fac=(t-e).normalized();side=fac.cross(Vector((0,0,1))).normalized()
  for frame,progress in [(fr,0),(to,1)]:
   amp=.039 if r['focal']>51 else .051
   pos=e+(t-e)*amp*progress+side*(.083*progress*(1 if r['n']%2 else -1))
   rot=(t-pos).to_track_quat('-Z','Y').to_euler('XYZ',cam.rotation_euler)
   cam.location=pos;cam.rotation_euler=rot;cam.data.lens=r['focal']
   for name in ('location','rotation_euler'):cam.keyframe_insert(name,frame=frame)
   cam.data.keyframe_insert('lens',frame=frame)
   cam.data.dof.focus_distance=(t-pos).length;cam.data.dof.keyframe_insert('focus_distance',frame=frame)
  manifest.append(dict(key=r['key'],sid=r['sid'],n=r['n'],start=fr,end=to))
 for o,a,b in props:
  for f,q in [(a-1,.00001),(a,1),(b,1),(b+1,.00001)]:key(o,f,sc=q)
 for o in s.objects:
  finish_prop(o)
  if o.type not in ('MESH','CURVE') or o in fixed:continue
  p=o
  while p.parent:p=p.parent
  o.color=(.83,.87,.89,1) if p.name.startswith('演员')else(.57,.605,.623,1)
 stamp_textures()
 if pl=='raid':flame_volume()
 s.render.engine='BLENDER_WORKBENCH';s.render.fps=24;s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=1080
 for tr in bpy.data.actions:
  for lay in tr.layers:
   for st in lay.strips:
    if not hasattr(st,'channelbags'):continue
    for cb in st.channelbags:
     for fc in cb.fcurves:
      for p in fc.keyframe_points:p.interpolation='LINEAR'
 sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_specular_highlight=False;sh.show_shadows=True;sh.shadow_intensity=.32
 sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.3;sh.curvature_valley_factor=1.1
 s.display.render_aa='FXAA';s.display.matcap_ssao_samples=8
 s['cut_revision']='EP01.3c.5';s['notes']='24fps | 角色表演与剪辑版时轴，口形按字时仅作预演。覆盖灯光由 render3.py 给定。'
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 s.frame_start=1;s.frame_end=to;s.frame_set(1)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
 s.render.filepath=str(dest/'film')+'/'
 fp=dest/(pl+'.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(fp),compress=True)
 (dest/'scene.json').write_text(json.dumps(dict(place=pl,source=path.relative_to(drama).as_posix(),origin=digest(path),model=digest(fp),sequence=hashlib.sha256(json.dumps(relevant,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),cuts=manifest,anchors=[o.name for o in fixed]),ensure_ascii=False),encoding='utf8')
 print('BUILD',pl,to,len(s.objects),flush=True)
for pl_ in sys.argv[sys.argv.index('--')+1:]or places:run(pl_)
