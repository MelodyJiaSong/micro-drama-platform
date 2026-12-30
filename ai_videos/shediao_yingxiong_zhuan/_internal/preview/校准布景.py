"""给预览建立同源的布景工作副本。所有插入物使用米。"""
from pathlib import Path
import bpy,math,json,hashlib,sys
from mathutils import Vector
here=Path(__file__).resolve().parent
drama=here.parents[1]
asset=drama/'2_世界观人设'
index={v['key']:v for v in json.loads((asset/'_internal/asset_index.json').read_text('utf8'))}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def color(h):
 rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in rgb)+(1.,)
def material(h):
 m=bpy.data.materials.get('预览'+h)
 if not m:
  m=bpy.data.materials.new('预览'+h);m.diffuse_color=color(h);m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=color(h)
 return m
def finish(n,h):
 o=bpy.context.object;o.name=n;o.data.materials.append(material(h));o['anchor']=n
 return o
def block(n,c,size,h):
 bpy.ops.mesh.primitive_cube_add(size=1,location=c)
 o=finish(n,h);o.dimensions=size
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 mod=o.modifiers.new('棱边','BEVEL');mod.width=min(.013,min(size)*.13);mod.segments=2
 return o
def turned(n,x,y,z,profile,h):
 v=[];polys=[];count=24
 for j,(r,alt) in enumerate(profile):
  for i in range(count):
   a=2*math.pi*i/count;v.append((r*math.cos(a),r*math.sin(a),alt))
   if j:
    b=(j-1)*count+i;e=(j-1)*count+(i+1)%count;polys.append((b,e,e+count,b+count))
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],polys)
 o=bpy.data.objects.new(n,mesh);bpy.context.scene.collection.objects.link(o);o.location=(x,y,z);mesh.materials.append(material(h));o['anchor']=n
 for p in mesh.polygons:p.use_smooth=True
 return o
def dress():
 # 俯视取景右手边是门，西桌后长凳供两位邻居并坐。
 block('门槛',(0,4.82,.055),(1.38,.23,.11),'573624')
 block('门外土路',(0,7,-.02),(4,5,.07),'AB8458')
 block('檐下独凳',(.99,4.14,.411),(.85,.36,.06),'825030')
 for x in (.69,1.29):
  for y in (4.04,4.24):block('独凳脚',(x,y,.195),(.055,.063,.39),'603B24')
 for x in (-.68,.68):block('后门立柱',(x,4.69,1.66),(.122,.17,3.32),'673B27')
 block('后门楣',(0,4.69,2.76),(1.56,.18,.22),'824B2E')
 for x in (-2.59,-1.45):
  turned('黄酒壶',x,1.62,.82,[(0,0),(.063,0),(.091,.055),(.09,.107),(.061,.145),(.026,.185),(.029,.205),(.034,.219),(.024,.22),(.022,.19)],'92603F')
  turned('封口',x,1.62,1.03,[(0,0),(.035,0),(.041,.022),(0,.033)],'85291B')
 for j,(name,h) in enumerate([('蚕豆','AD965C'),('咸花生','A85C3C'),('豆腐干','A17249'),('咸蛋','E9DCC0')]):
  x=-2.48+.32*j;y=1.274
  turned('碟·'+name,x,y,.82,[(0,0),(.071,0),(.128,.034),(.126,.043),(.089,.017),(0,.016)],'88A699')
  for a in range(6 if j==3 else 13):
   b=2.39996*a;r=.067 if j==3 else math.sqrt(a)*.022;u=x+r*math.cos(b);v=y+r*math.sin(b)
   if j==2:block(name,(u,v,.853+.011*(a%2)),(.044,.028,.018),h).rotation_euler.z=b
   else:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=1,location=(u,v,.85))
    obj=finish(name,h);obj.scale=(.031,.021,.019)if j==3 else (.014,.009,.011);obj.rotation_euler.z=b
    if j==3:turned('蛋黄',u,v,.866,[(.013,0),(0,.004)],'E89128')
 turned('第三只酒盏',-2.,1.8,.82,[(0,0),(.038,0),(.067,.062),(.063,.068),(.035,.009),(0,.009)],'90B4A6')
def shore():
 import random
 rng=random.Random(311)
 ship=next(o for o in bpy.context.scene.objects if o.name.startswith('水上'))
 ship.location=(6.8,6.5,0)
 for j,x in enumerate([-6.0,-4.97,-3.11,3.03,4.67,5.62]):
  y=2.71 if x<0 else 2.86
  height=rng.uniform(2.72,3.89)
  turned('乌柏%02d'%j,x,y,0,[(.143,0),(.066,height*.62),(.04,height)],'584234')
  vv=[];ff=[];ids=[]
  for branch in range(8):
   ang=branch*2.4
   base1=Vector((x,y,height*(.46+branch*.052)))
   tip=base1+Vector((math.cos(ang),math.sin(ang),rng.uniform(.53,.93)))
   b1=block('分枝%02d'%j,(base1+tip)/2,(.059,.057,(tip-base1).length),'64402B')
   b1.rotation_euler=(tip-base1).to_track_quat('Z','Y').to_euler()
   for i in range(145):
    u=tip+Vector((rng.gauss(0,.32),rng.gauss(0,.29),rng.gauss(0,.21)))
    az=rng.uniform(0,6.28);size=rng.uniform(.051,.18);a=Vector((math.cos(az),math.sin(az),rng.uniform(-1,1)))*size;b=Vector((-math.sin(az),math.cos(az),.41))*size*.66
    off=len(vv);vv.extend([u-a,u+b,u+a,u-b]);ff.append((off,off+1,off+2,off+3));ids.append(rng.randrange(5))
  mm=bpy.data.meshes.new('乌柏红叶');mm.from_pydata(vv,[],ff)
  for col in ['B94A24','C46A38','86321F','9E3824','D38834']:mm.materials.append(material(col))
  for pp,idx in zip(mm.polygons,ids):pp.material_index=idx
  bpy.context.scene.collection.objects.link(bpy.data.objects.new('乌柏红叶',mm))
def newcam(n,e,t,l):
 cd=bpy.data.cameras.new(n);cd.lens=l;cd.clip_start=.025
 o=bpy.data.objects.new(n,cd);bpy.context.scene.collection.objects.link(o)
 o.location=e;o.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler()
 return o
for k in ('bg1','bg2'):
 dest=here/k;dest.mkdir(parents=True,exist_ok=True)
 src=drama/index[k]['path']/'planning'/(k+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;s.render.fps=24
 s['asset_origin']=src.relative_to(drama).as_posix();s['source_sha256']=digest(src)
 if k=='bg2':dress()
 else:shore()
 for o in s.objects:
  if o.type=='MESH':o['anchor']=o.name
 s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=3;s.cycles.use_denoising=True;s.cycles.device='CPU'
 s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 if k=='bg2':
  s.camera=newcam('校准 · 西桌及门凳',(.38,-2.41,1.91),(-1.07,1.51,1.085),25)
 else:s.camera=newcam('校准 · 双松与说书台',(.5,-8.8,2.48),(0,1.1,1.15),23)
 s.render.filepath=str(dest/'空间校准.jpg')
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/(k+'.blend')),compress=True)
 bpy.ops.render.render(write_still=True)
 # 几何版采用同一摄影机和同一网格，灰色无纹理。只改本次渲染内存。
 grey=material('B4B4B4')
 bpy.context.view_layer.material_override=grey
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.72,.72,1.)
 s.cycles.samples=2
 s.render.filepath=str(dest/'空间校准_几何.jpg')
 bpy.ops.render.render(write_still=True)
 (dest/'核验.json').write_text(json.dumps(dict(asset=s['asset_origin'],original=digest(src),working=digest(dest/(k+'.blend')),camera=s.camera.name,eye=list(s.camera.location),rotation=list(s.camera.rotation_euler),lens=s.camera.data.lens,meshes=[ob.name for ob in s.objects if ob.type=='MESH'],samples={f.name:digest(f)for f in dest.glob('空间校准*.jpg')}),ensure_ascii=False,indent=2),encoding='utf8')
 print(k,len(s.objects),flush=True)
