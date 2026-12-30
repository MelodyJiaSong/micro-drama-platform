"""抽取可编程渲染所需的世界网格、逐帧变换、透视相机和 多路独立面部形变；不读任何已渲染画面。"""
from pathlib import Path
import bpy,sys,os,time,json,hashlib,numpy as np
base=Path(__file__).resolve().parent
exec(compile((base/'mergeH.py').read_text('utf8'),'mergeH.py','exec'))
def add(n,obj=None,P=None,xyz=(0,0,0)):
 o=bpy.data.objects.new(n,obj);s.collection.objects.link(o);o.parent=P;o.location=xyz
 return o
def get(p):return json.loads(p.read_text('utf8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def array(collection,field,width=1,dtype='f'):
 v=np.empty(len(collection)*width,dtype);collection.foreach_get(field,v);return v.reshape(-1,width)if width!=1 else v
def export(pl):
 global s
 pl,rev=pl.split('@')
 root=base/'portraiture'/pl/rev
 info=get(root/'project.json')
 proof=get(root/'verification.json')
 src=root/info['binding']['name']
 assert proof['model']==info['model']==digest(src) and info['binding']['fps']==24
 assert proof['origin']==digest(root/'project.json')
 folder=base/'sets'/pl
 if pl in get(base/'tailor.json'):folder=folder/'tailor'
 elif pl in get(base/'nuit.json'):folder=folder/'nuit'
 m=get(folder/'spatial/scene.json')
 assert m['model']==info['binding']['parent']
 m['parent']=m['model'];m['model']=info['model']
 target=base/'drawing'/pl/rev/'raster';target.mkdir(parents=True,exist_ok=True)
 before=folder/'cinema/raster/motion.npz'
 assert digest(before)==proof['camera']==info['binding']['camera']
 stamp=target/'source.json'
 assert digest(src)==m['model']
 if stamp.exists():
  assert get(stamp)['model']==m['model']and get(stamp)['exporter']==digest(Path(__file__))and get(stamp)['sha256']==digest(target/'motion.npz')
  print('REUSE',pl,flush=True);return
 print('GEOMETRY',pl,flush=True)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 s=bpy.context.scene;batch_mesh(s);s.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get()
 names=[];objects=[];verts=[];norms=[];markers=[];pal=[];modelIndex=[];lo=0;tri=[];flatcol=[]
 shapes={};expressions=[];people=[];head_tags=[]
 for o in list(s.objects):
  if o.type not in ('MESH','CURVE')or o.hide_render:continue
  p=o
  while p.parent:p=p.parent
  def family():
   if p.name.startswith('演员'):return int(p.name[2:4])
   if p.name.startswith('接触掌_'):return int(p.name.split('_')[1])
   if p.name.startswith('坐骑'):return 24
   if o.name.startswith(('风雪','余烬','火舌')):return 29
   if o.name.startswith(('中岭','远山','近岭','隔岸丛林')):return 32
   return 0
  head=o.type=='MESH' and o.data.shape_keys and ('portrait'in o or 'fitted_cloth'in o or len(o.data.shape_keys.key_blocks)>1)
  if head:mesh=o.data
  else:
   ev=o.evaluated_get(dg);mesh=ev.to_mesh()
  if mesh is None or not mesh.polygons:continue
  idx=len(names);vv=array(mesh.vertices,'co',3);norm=array(mesh.vertices,'normal',3)
  if not np.isfinite(vv).all():raise RuntimeError(o.name)
  if head:
   ks=mesh.shape_keys.key_blocks;k=int(o.get('portrait',0))
   expr=list(ks)[1:];assert (5<=len(expr)<=18 if k else 1<=len(expr)<=100)
   n=len(expressions);expressions.append(expr)
   if k:
    uv=array(mesh.uv_layers['肖像投影'].data,'uv',2)
    at=np.zeros((len(vv),2),'f');at[array(mesh.loops,'vertex_index',1,'i')]=uv
    apply=array(mesh.color_attributes['皮肤边界'].data,'color',4)[:,0]
   shapes['head'+str(n)]=np.stack([array(z.data,'co',3)-vv for z in expr],0)
   if k:shapes['uv'+str(n)]=np.column_stack((at,apply))
   head_tags.append((lo,lo+len(vv),n,k))
  mesh.calc_loop_triangles()
  ids=array(mesh.loop_triangles,'vertices',3,'i')
  if len(mesh.materials)==0:colors=[[.31,.3,.28,0]]
  else:
   colors=[]
   for mm in mesh.materials:
    if not mm:colors.append([.46,.4,.32,0]);continue
    n=mm.name;inten=0
    if n.startswith(('cloth_FFBA48','cloth_FFD991','cloth_FFB13E','cloth_BA280D','cloth_F07616')):inten=1
    if n.startswith(('cloth_3B5A59','水域')):inten=2
    if n.startswith(('面料.iron','面料.stone','面料.earth')):inten=3
    colors.append([*mm.diffuse_color[:3],inten])
  mat=np.asarray(colors,'f');midx=array(mesh.loop_triangles,'material_index',1,'i')
  labels=mat[np.clip(midx,0,len(mat)-1)]
  flatcol.append(labels);tri.append(ids+lo);names.append(o.name);objects.append(o)
  modelIndex.append([lo,len(vv),len(ids),family()]);norms.append(norm);verts.append(vv);lo+=len(vv)
  if not head:ev.to_mesh_clear()
 print('ASSEMBLY',pl,len(names),lo,sum(len(q)for q in tri),len(expressions),flush=True)
 mat=np.empty((s.frame_end,len(objects),3,4),'f')
 cam=np.empty((s.frame_end,4,4),'f');lens=np.empty((s.frame_end,2),'f')
 weights=np.zeros((s.frame_end,len(expressions),max([len(exp)for exp in expressions]+[0])),'f')
 # Detect constant geometry only once. Animated ancestors require sampling even when children have no channels.
 def moving(o):return bool(o.animation_data or o.parent and moving(o.parent))
 moving_objs=[(i,o)for i,o in enumerate(objects)if moving(o)]
 for f in range(s.frame_end):
  s.frame_set(f+1)
  cam[f]=np.asarray(s.camera.matrix_world.inverted(),'f')
  lens[f]=[s.camera.data.lens/s.camera.data.sensor_width,s.camera.data.dof.focus_distance]
  if f==0:
   for i,o in enumerate(objects):mat[:,i]=np.asarray(o.matrix_world,'f')[:3]
  for i,o in moving_objs:mat[f,i]=np.asarray(o.matrix_world,'f')[:3]
  for i,pr in enumerate(expressions):weights[f,i,:len(pr)]=[q.value for q in pr]
  if f%450==449:print('MOTION',pl,f+1,flush=True)
 assert np.isfinite(cam).all()and np.isfinite(mat).all()and np.isfinite(weights).all()
 records=dict(points=np.concatenate(verts),normals=np.concatenate(norms),triangles=np.concatenate(tri),palette=np.concatenate(flatcol),index=np.array(modelIndex,'i'),matrices=mat,view=cam,lens=lens,weights=weights,heads=np.array(head_tags,'i'),**shapes)
 with np.load(before,allow_pickle=False)as f:
  assert f['view'].shape==cam.shape and np.max(np.abs(cam-f['view']))<.0002 and np.max(np.abs(lens-f['lens']))<.0002
 fp=target/'motion.npz'
 np.savez(fp,**records)
 stamp.write_text(json.dumps(dict(place=pl,origin=digest(root/'project.json'),camera=proof['camera'],mount=rev,model=m['model'],parent=m['parent'],sequence=m['sequence'],expressions=[[q.name for q in pr]for pr in expressions],cloth=[i for a,b,i,k in head_tags if not k],frames=s.frame_end,vertices=lo,triangles=records['triangles'].shape[0],objects=names,sha256=digest(fp),exporter=digest(Path(__file__)),optimizer=digest(base/'mergeH.py')),ensure_ascii=False),'utf8')
 print('SAVED',pl,s.frame_end,fp.stat().st_size,flush=True)
for place_ in sys.argv[sys.argv.index('--')+1:]:export(place_)
