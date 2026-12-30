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

exec((base/'human.py').read_text('utf8'))
def gpu(s):
 dev=bpy.context.preferences.addons['cycles'].preferences
 dev.compute_device_type='OPTIX';dev.get_devices()
 print([(d.name,d.type) for d in dev.devices])
 for d in dev.devices:d.use=d.type=='OPTIX'
 s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX';s.cycles.samples=12;s.cycles.max_bounces=3
 s.render.resolution_x=1230;s.render.resolution_y=520;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def aim(o,pos):
 o.rotation_euler=(Vector(pos)-o.location).to_track_quat('-Z','Y').to_euler()
def area(x,y,z,pwr,col,size):
 data=bpy.data.lights.new('柔光','AREA');data.energy=pwr;data.shape='DISK';data.size=size;data.color=col
 obj=add('柔光',data,None,(x,y,z));aim(obj,(0,0,.1))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;load_heads();gpu(s);s.world=bpy.data.worlds.new('棚');s.world.color=(.25,.23,.2)
area(-.6,-.88,.87,26,(1,.83,.71),.85)
area(.45,.42,.39,30,(.53,.75,1),.4)
area(1.2,-.92,.34,17,(1,.85,.76),.89)
cam=add('试镜',bpy.data.cameras.new('肖像'),None,(0,-1.92,.12));cam.data.lens=73
aim(cam,(0,-.018,.085));s.camera=cam
args=sys.argv[sys.argv.index('--')+1:]
for i in range(3):
 k=int(args[i]) if len(args)>=3 else [3,6,8][i]
 pr=bone('头像',None,((i-1)*.304,0,0));hair='201C1D' if k!=1 else '554D48'
 face_mesh(k,pr,'C39277' if k not in(5,6,8)else'DDAF92');coiffure(k,pr,hair,'5F3923')
 pr.rotation_euler.z=radians((1-i)*34)
s.render.image_settings.file_format='PNG';s.render.filepath=str(base/'qc'/('faces'+''.join(args)+'.png'))
bpy.ops.render.render(write_still=True)
