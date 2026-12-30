import bpy,sys,math,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
from collections import Counter
out=Path(sys.argv[-1]).resolve()
root=out.parents[2]
scene=bpy.context.scene
blend=Path(bpy.data.filepath)
def see(coll):
 if coll.name in touched: return True
 if isinstance(coll,bpy.types.Collection):
  show=any(ob.get("part","").startswith('blocking.') for ob in coll.objects)
  for ch in coll.children:show=see(ch) or show
  if show:coll.hide_viewport=False;touched.add(coll.name)
  return show
touched=set()
see(scene.collection)
def layer(l):
 if l.collection.name in touched:
  l.exclude=False;l.hide_viewport=False
  for child in l.children:layer(child)
layer(bpy.context.view_layer.layer_collection)
for ob in scene.objects:
 if ob.get("part","").startswith('blocking.'):ob.hide_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def r(n):return round(n,5)
def seq(z):return [r(v) for v in z]
def bounds(o):
 a=[o.matrix_world@Vector(v) for v in o.bound_box]
 return [seq(min(t) for t in zip(*a)), seq(max(t) for t in zip(*a))]
def meta(o):
 return dict(group=o.get('part'),origin=seq(o.matrix_world.translation),bbox=bounds(o),mats=[s.material.name if s.material else None for s in o.material_slots],hide=o.hide_render)
files=[str(Path(bpy.path.abspath(f))) for f in bpy.utils.blend_paths(absolute=True,packed=False) if f]
sha=hashlib.file_digest(blend.open('rb'),'sha256').hexdigest()
for name in (['wedding02'] if 'wedding' in blend.stem else ['vow02','pill03']):
 folder=out.parent.parent/name
 kit=json.loads((root/'kits/v2'/({'wedding02':'shuiyue_wedding_vow','vow02':'shuiyue_vow','pill03':'shuiyue_pill'}[name]+'.json')).read_bytes())
 assert sha==kit['project']['sha256']
 lay=json.loads(Path(kit['layout']['path']).read_bytes())
 pill=name=='pill03'
 p='pill' if pill else 'vow'
 x,y=(-4.48,21.28) if pill else (1.68,26.32)
 a,b,c,d=(-10.8,0.9,19.5,32.6) if pill else (-3.6,3.8,21.4,28.0)
 dirs=['blocking.pill'] if pill else ['blocking.vow','blocking.recline']
 result=dict(worker=name,version=bpy.app.version_string,pid=os.getpid(),project=sha,scene=scene.name,objects=len(scene.objects),units=[scene.unit_settings.system,scene.unit_settings.scale_length],world=scene.world.name if scene.world else '',exposure=scene.view_settings.exposure,color=scene.view_settings.view_transform,external=files,missing=[f for f in files if not Path(f).is_file()],packed=sum(1 for i in bpy.data.images if i.packed_file),links=[l.name for l in bpy.data.libraries])
 groups=Counter()
 mats=set()
 verts=[];polys=[];labels=[]
 anchors={};actors={};lights={}
 for ob in scene.objects:
  group=ob.get('part','')
  if ob.type=='LIGHT':
   pos=ob.matrix_world.translation
   if a<=pos.x<=b and c<=pos.y<=d:lights[ob.name]=[seq(pos),ob.data.type,seq(ob.data.color),r(ob.data.energy)]
   continue
  if ob.type not in ('MESH','CURVE','SURFACE'):continue
  if group.startswith('blocking.'):
   if group in dirs:
    actors[ob.name]=meta(ob)
    actors[ob.name]['local']=seq(ob.location)
    actors[ob.name]['parent']=str(ob.parent)
    if ob.type=='MESH':
     xyz=[ob.matrix_world@v.co for v in ob.data.vertices]
     actors[ob.name]['trueExtent']=[seq(min(t) for t in zip(*xyz)),seq(max(t) for t in zip(*xyz))]
   continue
  if not group.startswith(('vow.','pill.','palace.','clearwell.')):continue
  if group.startswith(p+'.'):
   groups[group]+=1
   mats.update(s.material.name for s in ob.material_slots if s.material)
   if ob.get('anchor') or ob.get('编号') or ob.name.startswith(('悬挑搁板','白玉药瓶','皮枕','壁烛','喜烛','花几','瓶塞','朱烛','簟边','薄红锦衾','竹簟','榻侧','清泉室入侧室')):anchors[ob.name]=meta(ob)
  if pill and ob.name.startswith(('西廊去丹房','过梁下框.001')):anchors[ob.name]=meta(ob)
  if ob.hide_render:continue
  lo,hi=bounds(ob)
  if hi[0]<a or lo[0]>b or hi[1]<c or lo[1]>d or lo[2]>4.5 or hi[2]<-.1:continue
  ev=ob.evaluated_get(dg); me=ev.to_mesh()
  if not me:continue
  n=len(verts); mat=ev.matrix_world
  verts.extend(mat@v.co for v in me.vertices)
  polys.extend(tuple(n+i for i in f.vertices) for f in me.polygons)
  labels.extend([ob.name]*len(me.polygons));ev.to_mesh_clear()
 result.update(groups=groups,anchors=anchors,lights=lights,actors=actors,vertices=len(verts),faces=len(polys))
 tree=BVHTree.FromPolygons(verts,polys)
 def ray(q,u,dist=12):
  hit,normal,f,dd=tree.ray_cast(Vector(q),Vector(u).normalized(),dist)
  return [labels[f],r(dd),seq(hit)] if hit else None
 def floor(X,Y):return ray([X,Y,.09],[0,0,-1],.4)
 result['section']={str(Z):[ray([x,y,Z],[s,0,0],5) for s in (-1,1)] for Z in [.1,.5,1.35,1.82,2.1]}
 result['rise']=[ray([x,y,.1],[0,0,1],5),floor(x,y)]
 result['width']={str(Y):[ray([x,Y,1.2],[s,0,0],15) for s in (-1,1)] for Y in ([23.0,25,27.5,29.5,31.0] if pill else [22.9,23.38,24.23,25.2,26.32])}
 routes=([[-4.48,20.41],[-4.48,26.7],[-5.219,29.84],[-5.219,30.987],[-7.82,30.987],[-1.59,30.987]] if pill else [[1.68,27.09],[1.68,24.9],[1.68,23.38],[-.598,23.38],[-1.36,23.38],[-.6,23.38],[-.6,24.19]])
 path=[]
 for start,end in zip(routes,routes[1:]):
  n=math.ceil(math.dist(start,end)/.045)
  for i in range(n+1):
   X,Y=[s+(t-s)*i/n for s,t in zip(start,end)]
   f=floor(X,Y)
   hits=[]
   for Z in [.13,.31,.57,.8,1.06,1.32,1.56,1.78]:
    for h in range(0,360,15):
     rad=math.radians(h);res=ray([X,Y,Z],[math.cos(rad),math.sin(rad),0],.60)
     if res:hits.append(res)
   path.append([r(X),r(Y),f,min(hits,key=lambda v:v[1]) if hits else None])
 result['path']=dict(route=routes,step=.045,samples=len(path),angles=24,heights=8,clearanceCap=.60,minimum=min((z for z in path if z[3]),key=lambda z:z[3][1],default=None),noFloor=sum(z[2] is None for z in path),elevation=[fn(z[2][2][-1] for z in path if z[2]) for fn in (min,max)],collisions=[z for z in path if z[3] and z[3][1]<.30],trace=path)
 result['turns']={}
 for xx,yy in ([(-5.22,29.34),(-3.96,29.66),(-4.48,22.55),(-5.219,30.987)] if pill else [(1.68,25.2),(-.598,23.38),(1.35,23.58),(-.62,24.16)]):
  hits=[]
  for Z in [.1,.39,.58,.97,1.31,1.54,1.78]:
   for h in range(0,360,5):
    rad=math.radians(h)
    hit=ray([xx,yy,Z],[math.cos(rad),math.sin(rad),0],1.8)
    if hit:hits.append(hit)
  result['turns'][str((xx,yy))]=min(hits,key=lambda a:a[1],default=None)
 result['materials']={}
 for nm in sorted(mats):
  m=bpy.data.materials[nm]
  if not m.node_tree:continue
  nodes=m.node_tree.nodes
  result['materials'][nm]=dict(nodes=dict(Counter(v.type for v in nodes)),bsdf=[{k:['link' if s.is_linked else 'value',r(s.default_value)] for k in ['Roughness','Metallic','IOR'] if (s:=v.inputs.get(k))} for v in nodes if v.type=='BSDF_PRINCIPLED'],normal=[v.inputs['Normal'].is_linked for v in nodes if v.type=='BSDF_PRINCIPLED'])
 result['cameras']={}
 for k in kit['cameras']:
  for view in lay[k]['views'].values():
   cam=scene.objects.get(view['camera'])
   if not cam:result['cameras'][view['camera']]=None;continue
   eye=cam.matrix_world.translation;axis=cam.matrix_world.to_3x3()@Vector((0,0,-1))
   subjects={}
   for key,who in actors.items():
    if '眉心' not in key and '右掌' not in key and '头部' not in key:continue
    pt=Vector(who['origin']);direction=pt-eye;uv=world_to_camera_view(scene,cam,pt);start=eye+direction.normalized()*cam.data.clip_start
    subjects[key]=dict(uv=seq(uv),wall=ray(start,direction,max(0,direction.length-cam.data.clip_start-.04)) if uv.z>0 and cam.data.type=='PERSP' else None)
   result['cameras'][cam.name]=dict(eye=seq(eye),lens=r(cam.data.lens),clip=r(cam.data.clip_start),projection=cam.data.type,declaredError=[r(math.dist(view['eye'],eye)),r(abs(view['lens']-cam.data.lens)) if view['lens'] else None,r(abs(view['near']-cam.data.clip_start))],axis=seq(axis),first=ray(eye,axis),afterClip=ray(eye+axis*cam.data.clip_start,axis),subjects=subjects)
 result['details']={k:(scene.objects.get(k.lstrip('+-')) is not None) for k in kit['details']}
 (folder/'probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
 print('READ_ONLY_PROBE',name,sha,len(result['cameras']),len(verts),len(polys),flush=True)
 del verts,polys,tree,labels
